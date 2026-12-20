#!/usr/bin/env node

import { readFile } from "node:fs/promises";
import { realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";

const asString = (value) => typeof value === "string" ? value.trim() : "";
const asList = (value) => Array.isArray(value)
  ? value.map(asString).filter(Boolean)
  : asString(value).split(/[\s,]+/).filter(Boolean);

function stableValue(value) {
  if (Array.isArray(value)) return value.map(stableValue);
  if (!value || typeof value !== "object") return value;
  return Object.fromEntries(Object.keys(value).sort().map((key) => [key, stableValue(value[key])]));
}

function diagnostic(code, message, subject = {}, supportedFixes = [], severity = "error") {
  return { code, severity, message, subject, supportedFixes };
}

function normalizeModel(input = {}) {
  const meta = input.meta && typeof input.meta === "object" ? { ...input.meta } : {};
  const nodes = (Array.isArray(input.nodes) ? input.nodes : []).map((node) => ({
    id: asString(node?.id),
    label: asString(node?.label) || asString(node?.id),
    kind: asString(node?.kind) || "component",
    boundary: asString(node?.boundary) || null,
    responsibility: asString(node?.responsibility) || null,
    evidence: asList(node?.evidence),
  }));
  const relationships = (Array.isArray(input.relationships) ? input.relationships : []).map((edge) => ({
    id: asString(edge?.id),
    from: asString(edge?.from),
    to: asString(edge?.to),
    label: asString(edge?.label),
    kind: asString(edge?.kind) || "relationship",
    flow: asString(edge?.flow) || null,
    evidence: asList(edge?.evidence),
  }));
  const boundaries = (Array.isArray(input.boundaries) ? input.boundaries : []).map((boundary) => ({
    id: asString(boundary?.id),
    label: asString(boundary?.label) || asString(boundary?.id),
    kind: asString(boundary?.kind) || "boundary",
    members: asList(boundary?.members),
    evidence: asList(boundary?.evidence),
  }));
  return { meta, nodes, relationships, boundaries };
}

function countKinds(items) {
  const counts = {};
  for (const item of items) counts[item.kind] = (counts[item.kind] || 0) + 1;
  return Object.fromEntries(Object.entries(counts).sort(([a], [b]) => a.localeCompare(b)));
}

function uniqueDiagnostics(items, kind) {
  const diagnostics = [];
  const counts = new Map();
  for (const item of items) counts.set(item.id, (counts.get(item.id) || 0) + 1);
  for (const [id, count] of counts) {
    if (!id) diagnostics.push(diagnostic(`static/semantic/${kind}-id-empty`, `${kind} requires a stable id.`, { kind }, [`add a non-empty id to every ${kind}`]));
    else if (count > 1) diagnostics.push(diagnostic(`static/semantic/${kind}-id-duplicate`, `${kind} id '${id}' is duplicated.`, { kind, id, count }, [`rename duplicate ${kind} ids while preserving relationship references`]));
  }
  return diagnostics;
}

function buildGraph(model) {
  const nodeById = new Map(model.nodes.filter((node) => node.id).map((node) => [node.id, node]));
  const outgoing = new Map(model.nodes.map((node) => [node.id, []]));
  const incoming = new Map(model.nodes.map((node) => [node.id, []]));
  for (const edge of model.relationships) {
    if (outgoing.has(edge.from) && incoming.has(edge.to)) {
      outgoing.get(edge.from).push(edge);
      incoming.get(edge.to).push(edge);
    }
  }
  return { nodeById, outgoing, incoming };
}

function semanticDiagnostics(model, graph) {
  const diagnostics = [
    ...uniqueDiagnostics(model.nodes, "node"),
    ...uniqueDiagnostics(model.relationships, "relationship"),
    ...uniqueDiagnostics(model.boundaries, "boundary"),
  ];
  if (!model.meta.question) diagnostics.push(diagnostic(
    "static/guidance/reader-question-missing",
    "The architecture does not declare the reader question it must answer.",
    { field: "meta.question" },
    ["set meta.question to the one decision or relationship this figure explains"],
    "warning",
  ));
  for (const node of model.nodes) {
    if (!node.label) diagnostics.push(diagnostic("static/semantic/node-label-missing", `Node '${node.id}' has no reader-facing label.`, { node: node.id }, ["add a canonical noun as node.label"]));
    if (!node.evidence.length) diagnostics.push(diagnostic("static/evidence/node-source-missing", `Node '${node.id}' has no source evidence.`, { node: node.id }, ["attach a repository path, approved document section, or user-provided fact"], "warning"));
    if (node.boundary && !model.boundaries.some((boundary) => boundary.id === node.boundary)) diagnostics.push(diagnostic(
      "static/semantic/node-boundary-missing",
      `Node '${node.id}' references unknown boundary '${node.boundary}'.`,
      { node: node.id, boundary: node.boundary },
      ["add the boundary or remove the unsupported boundary assignment"],
    ));
  }
  for (const edge of model.relationships) {
    if (!graph.nodeById.has(edge.from) || !graph.nodeById.has(edge.to)) diagnostics.push(diagnostic(
      "static/semantic/relationship-endpoint-missing",
      `Relationship '${edge.id}' has an unknown endpoint.`,
      { relationship: edge.id, from: edge.from, to: edge.to },
      ["point from and to at existing node ids"],
    ));
    if (!edge.label) diagnostics.push(diagnostic(
      "static/semantic/relationship-label-missing",
      `Relationship '${edge.id}' does not explain what moves or happens.`,
      { relationship: edge.id },
      ["add a short verb, protocol, data, authority, or result label"],
      "warning",
    ));
    if (!edge.evidence.length) diagnostics.push(diagnostic(
      "static/evidence/relationship-source-missing",
      `Relationship '${edge.id}' has no source evidence.`,
      { relationship: edge.id },
      ["attach evidence for direction, protocol, or carried data"],
      "warning",
    ));
  }
  for (const boundary of model.boundaries) {
    for (const member of boundary.members) if (!graph.nodeById.has(member)) diagnostics.push(diagnostic(
      "static/semantic/boundary-member-missing",
      `Boundary '${boundary.id}' wraps unknown node '${member}'.`,
      { boundary: boundary.id, member },
      ["remove the member or add the missing node"],
    ));
  }
  return diagnostics;
}

function stronglyConnectedComponents(model, graph) {
  let index = 0;
  const stack = [];
  const onStack = new Set();
  const indices = new Map();
  const low = new Map();
  const components = [];
  const visit = (id) => {
    indices.set(id, index);
    low.set(id, index);
    index += 1;
    stack.push(id);
    onStack.add(id);
    for (const edge of graph.outgoing.get(id) || []) {
      if (!indices.has(edge.to)) {
        visit(edge.to);
        low.set(id, Math.min(low.get(id), low.get(edge.to)));
      } else if (onStack.has(edge.to)) low.set(id, Math.min(low.get(id), indices.get(edge.to)));
    }
    if (low.get(id) === indices.get(id)) {
      const component = [];
      let current;
      do {
        current = stack.pop();
        onStack.delete(current);
        component.push(current);
      } while (current !== id);
      component.reverse();
      const selfLoop = component.length === 1 && (graph.outgoing.get(component[0]) || []).some((edge) => edge.to === component[0]);
      components.push({ nodes: component, cyclic: component.length > 1 || selfLoop });
    }
  };
  for (const node of model.nodes) if (node.id && !indices.has(node.id)) visit(node.id);
  const componentByNode = new Map();
  components.forEach((component, componentIndex) => component.nodes.forEach((node) => componentByNode.set(node, componentIndex)));
  return { components, componentByNode };
}

function shortestPath(graph, from, to) {
  if (!graph.nodeById.has(from) || !graph.nodeById.has(to)) return null;
  const queue = [from];
  const previous = new Map([[from, null]]);
  const via = new Map();
  while (queue.length) {
    const current = queue.shift();
    if (current === to) break;
    for (const edge of graph.outgoing.get(current) || []) {
      if (previous.has(edge.to)) continue;
      previous.set(edge.to, current);
      via.set(edge.to, edge.id);
      queue.push(edge.to);
    }
  }
  if (!previous.has(to)) return null;
  const nodes = [];
  const relationships = [];
  for (let current = to; current; current = previous.get(current)) {
    nodes.push(current);
    if (via.has(current)) relationships.push(via.get(current));
  }
  return { nodes: nodes.reverse(), relationships: relationships.reverse() };
}

function reachability(graph, origin, direction) {
  if (!graph.nodeById.has(origin)) return null;
  const queue = [origin];
  const seen = new Set([origin]);
  const relationships = [];
  while (queue.length) {
    const current = queue.shift();
    const edges = direction === "upstream" ? graph.incoming.get(current) || [] : graph.outgoing.get(current) || [];
    for (const edge of edges) {
      const next = direction === "upstream" ? edge.from : edge.to;
      relationships.push(edge.id);
      if (!seen.has(next)) {
        seen.add(next);
        queue.push(next);
      }
    }
  }
  return { origin, direction, nodes: [...seen], relationships: [...new Set(relationships)] };
}

function pathWithinComponent(graph, members, from, to) {
  if (from === to) return [from];
  const allowed = new Set(members);
  const queue = [from];
  const previous = new Map([[from, null]]);
  while (queue.length) {
    const current = queue.shift();
    for (const edge of graph.outgoing.get(current) || []) {
      if (!allowed.has(edge.to) || previous.has(edge.to)) continue;
      previous.set(edge.to, current);
      queue.push(edge.to);
    }
  }
  if (!previous.has(to)) return [];
  const result = [];
  for (let current = to; current; current = previous.get(current)) result.push(current);
  return result.reverse();
}

function condensedMainPath(model, graph, scc) {
  if (!scc.components.length) return [];
  const outgoing = new Map(scc.components.map((_, index) => [index, new Map()]));
  const indegree = new Map(scc.components.map((_, index) => [index, 0]));
  for (const edge of model.relationships) {
    const from = scc.componentByNode.get(edge.from);
    const to = scc.componentByNode.get(edge.to);
    if (from === undefined || to === undefined || from === to) continue;
    const existing = outgoing.get(from).get(to);
    if (!existing || edge.id.localeCompare(existing.id) < 0) outgoing.get(from).set(to, edge);
  }
  for (const targets of outgoing.values()) for (const target of targets.keys()) indegree.set(target, indegree.get(target) + 1);
  const queue = [...indegree.entries()].filter(([, degree]) => degree === 0).map(([index]) => index).sort((a, b) => a - b);
  const order = [];
  while (queue.length) {
    const current = queue.shift();
    order.push(current);
    for (const target of outgoing.get(current).keys()) {
      indegree.set(target, indegree.get(target) - 1);
      if (indegree.get(target) === 0) {
        queue.push(target);
        queue.sort((a, b) => a - b);
      }
    }
  }
  const distance = new Map(order.map((component) => [component, 1]));
  const previous = new Map();
  for (const component of order) {
    for (const [target, edge] of outgoing.get(component)) {
      const candidate = distance.get(component) + 1;
      if (candidate > distance.get(target)) {
        distance.set(target, candidate);
        previous.set(target, { component, edge });
      }
    }
  }
  const end = order.reduce((best, component) => distance.get(component) > distance.get(best) ? component : best, order[0]);
  const transitions = [];
  for (let current = end; previous.has(current); current = previous.get(current).component) transitions.push(previous.get(current));
  transitions.reverse();
  if (!transitions.length) return [scc.components[end].nodes[0]].filter(Boolean);
  const nodes = [transitions[0].edge.from];
  let current = transitions[0].edge.from;
  for (const transition of transitions) {
    if (current !== transition.edge.from) {
      const component = scc.componentByNode.get(current);
      nodes.push(...pathWithinComponent(graph, scc.components[component].nodes, current, transition.edge.from).slice(1));
    }
    nodes.push(transition.edge.to);
    current = transition.edge.to;
  }
  return nodes;
}

function inferredMainPath(model, graph, scc) {
  const explicit = asList(model.meta.mainPath);
  if (explicit.length) return { nodes: explicit, source: "authored" };
  return { nodes: condensedMainPath(model, graph, scc), source: "inferred-candidate" };
}

function mainPathDiagnostics(mainPath, graph) {
  if (mainPath.source !== "authored") return [];
  const diagnostics = [];
  for (const node of mainPath.nodes) if (!graph.nodeById.has(node)) diagnostics.push(diagnostic(
    "static/semantic/main-path-node-missing",
    `Authored main path references unknown node '${node}'.`,
    { node },
    ["replace it with an existing node id or add the missing component with evidence"],
  ));
  for (let index = 1; index < mainPath.nodes.length; index += 1) {
    const from = mainPath.nodes[index - 1], to = mainPath.nodes[index];
    if (graph.nodeById.has(from) && graph.nodeById.has(to) && !(graph.outgoing.get(from) || []).some((edge) => edge.to === to)) diagnostics.push(diagnostic(
      "static/semantic/main-path-relationship-missing",
      `Authored main path has no directed relationship from '${from}' to '${to}'.`,
      { from, to },
      ["add the evidenced relationship or correct the authored main-path order"],
    ));
  }
  return diagnostics;
}

function drawingGuidance(model, graph, graphAnalysis) {
  const direction = asString(model.meta.direction) || "left-to-right";
  const guidance = [
    { code: "static/guidance/main-path", message: `Place the ${graphAnalysis.mainPath.nodes.length || 0}-node main-path candidate in ${direction} reading order; keep adjacent authored relationships visually adjacent.`, appliesTo: graphAnalysis.mainPath.nodes },
    { code: "static/guidance/branches", message: "Place a branch beside the node that owns or triggers it; do not route it through another responsibility.", appliesTo: graphAnalysis.hubs },
    { code: "static/guidance/boundaries", message: "Keep each ownership/trust/runtime boundary compact, and cross its border only for a real authored relationship.", appliesTo: model.boundaries.map((boundary) => boundary.id) },
  ];
  if (graphAnalysis.cycles.length) guidance.push({ code: "static/guidance/feedback-rail", message: "Reserve a dedicated outer rail for every feedback cycle; keep its direction and return target explicit.", appliesTo: graphAnalysis.cycles.flat() });
  if (model.relationships.some((edge) => edge.label.length > 12)) guidance.push({ code: "static/guidance/label-pockets", message: "Reserve offset label pockets for long relationship copy instead of squeezing it onto a short shaft.", appliesTo: model.relationships.filter((edge) => edge.label.length > 12).map((edge) => edge.id) });
  return guidance;
}

function routingSheet(model, graphAnalysis, scc) {
  const mainPairs = new Set(graphAnalysis.mainPath.nodes.slice(1).map((node, index) => `${graphAnalysis.mainPath.nodes[index]}\u0000${node}`));
  const horizontal = (asString(model.meta.direction) || "left-to-right") !== "top-to-bottom";
  return model.relationships.map((edge) => {
    const main = mainPairs.has(`${edge.from}\u0000${edge.to}`);
    const component = scc.componentByNode.get(edge.from);
    const feedback = component !== undefined && component === scc.componentByNode.get(edge.to) && scc.components[component].cyclic && !main;
    return {
      id: edge.id,
      from: edge.from,
      to: edge.to,
      sourcePort: horizontal ? "right" : "bottom",
      targetPort: horizontal ? "left" : "top",
      channel: feedback ? "outer-feedback" : main ? "main" : "branch",
      labelPocket: edge.label.length > 12 ? "offset" : "inline-if-space-allows",
    };
  });
}

const LAYOUT_FIXES = {
  "node-overlap": ["move the connected node group; preserve relationship direction and evidence"],
  "node-gap": ["increase the semantic gutter instead of shrinking type or padding"],
  "edge-edge-crossings": ["reorder connected nodes or move a feedback path to a dedicated outer rail"],
  "edge-node-crossing": ["move the branch owner or choose a clear orthogonal channel"],
  "text-node-clearance": ["widen the card or shorten copy; do not clip or reduce semantic type"],
  "label-node-clearance": ["move the label into a reserved routing pocket"],
  "connector-label-clearance": ["separate the connector channel and label pocket"],
  "edge-too-short": ["increase the connector gutter so shaft, label, and arrowhead remain readable"],
  "canvas-clearance": ["increase outer margin or canvas size; do not hide overflow"],
  "edge-direction": ["correct the rendered route so it follows the authored source-to-target direction"],
};

export function layoutDiagnostics(errors = []) {
  return errors.map((error) => diagnostic(
    `static/layout/${error.type || "unknown"}`,
    `Static layout check reported ${error.type || "an unknown issue"}.`,
    Object.fromEntries(Object.entries(error).filter(([key]) => key !== "type")),
    LAYOUT_FIXES[error.type] || ["inspect the measured subject and repair the connected neighborhood without changing semantics"],
  ));
}

export function analyzeStaticArchitecture(input, options = {}) {
  const model = normalizeModel(input);
  const graph = buildGraph(model);
  const roots = model.nodes.filter((node) => node.id && (graph.incoming.get(node.id) || []).length === 0).map((node) => node.id);
  const sinks = model.nodes.filter((node) => node.id && (graph.outgoing.get(node.id) || []).length === 0).map((node) => node.id);
  const hubs = model.nodes.filter((node) => ((graph.incoming.get(node.id) || []).length + (graph.outgoing.get(node.id) || []).length) >= 3).map((node) => node.id);
  const scc = stronglyConnectedComponents(model, graph);
  const cycles = scc.components.filter((component) => component.cyclic).map((component) => component.nodes);
  const mainPath = inferredMainPath(model, graph, scc);
  const graphAnalysis = { roots, sinks, hubs, cycles, mainPath };
  const semantic = [...semanticDiagnostics(model, graph), ...mainPathDiagnostics(mainPath, graph)];
  const layout = layoutDiagnostics(options.layoutErrors || []);
  const from = asString(options.from);
  const to = asString(options.to);
  const reachDirection = asString(options.reach);
  const route = from && to ? shortestPath(graph, from, to) : null;
  const reach = from && ["upstream", "downstream"].includes(reachDirection) ? reachability(graph, from, reachDirection) : null;
  for (const [role, node] of [["from", from], ["to", to]]) if (node && !graph.nodeById.has(node)) semantic.push(diagnostic(
    "static/analysis/query-node-missing",
    `Analysis ${role} node '${node}' does not exist.`,
    { role, node },
    ["use a stable node id from the authored model"],
  ));
  if (reachDirection && !["upstream", "downstream"].includes(reachDirection)) semantic.push(diagnostic(
    "static/analysis/reach-direction-invalid",
    `Reachability direction '${reachDirection}' is unsupported.`,
    { direction: reachDirection },
    ["use upstream or downstream"],
  ));
  if (from && to && !route) semantic.push(diagnostic("static/analysis/route-unreachable", `No authored directed route exists from '${from}' to '${to}'.`, { from, to }, ["verify direction and missing relationships; do not infer a route from visual proximity"], "warning"));
  return {
    contract: "joyally-static-architecture-analysis-v1",
    stage: options.stage || "pre-drawing",
    ok: [...semantic, ...layout].every((item) => item.severity !== "error"),
    question: asString(model.meta.question) || null,
    semanticLens: {
      nodeKinds: countKinds(model.nodes),
      relationshipKinds: countKinds(model.relationships),
      boundaryKinds: countKinds(model.boundaries),
    },
    graph: graphAnalysis,
    route,
    reachability: reach,
    drawingGuidance: drawingGuidance(model, graph, graphAnalysis),
    routingSheet: routingSheet(model, graphAnalysis, scc),
    diagnostics: [...semantic, ...layout],
    model,
  };
}

export function compareStaticArchitectures(baseInput, headInput) {
  const base = normalizeModel(baseInput);
  const head = normalizeModel(headInput);
  const compare = (before, after) => {
    const baseMap = new Map(before.map((item) => [item.id, item]));
    const headMap = new Map(after.map((item) => [item.id, item]));
    return {
      added: [...headMap.keys()].filter((id) => !baseMap.has(id)),
      removed: [...baseMap.keys()].filter((id) => !headMap.has(id)),
      changed: [...headMap.keys()].filter((id) => baseMap.has(id) && JSON.stringify(stableValue(baseMap.get(id))) !== JSON.stringify(stableValue(headMap.get(id)))),
    };
  };
  return {
    contract: "joyally-static-architecture-delta-v1",
    nodes: compare(base.nodes, head.nodes),
    relationships: compare(base.relationships, head.relationships),
    boundaries: compare(base.boundaries, head.boundaries),
  };
}

async function readJson(file) {
  return JSON.parse(await readFile(file, "utf8"));
}

function requireOptionValue(args, option) {
  const value = args.shift();
  if (!value || value.startsWith("--")) throw new Error(`${option} requires a value.`);
  return value;
}

async function main(argv) {
  const [command, ...args] = argv;
  if (command === "plan" || command === "inspect") {
    const file = args.shift();
    if (!file) throw new Error(`Usage: static_architecture_analysis.mjs ${command} <model.json> [--from node --to node] [--reach upstream|downstream]`);
    const options = {};
    while (args.length) {
      const option = args.shift();
      if (option === "--from") options.from = requireOptionValue(args, option);
      else if (option === "--to") options.to = requireOptionValue(args, option);
      else if (option === "--reach") options.reach = requireOptionValue(args, option);
      else throw new Error(`Unexpected argument: ${option}`);
    }
    return analyzeStaticArchitecture(await readJson(file), { ...options, stage: command === "plan" ? "pre-drawing" : "authored-model" });
  }
  if (command === "delta") {
    const [base, head] = args;
    if (!base || !head || args.length !== 2) throw new Error("Usage: static_architecture_analysis.mjs delta <base.json> <head.json>");
    return compareStaticArchitectures(await readJson(base), await readJson(head));
  }
  throw new Error("Usage: static_architecture_analysis.mjs plan|inspect|delta ...");
}

if (process.argv[1] && realpathSync(fileURLToPath(import.meta.url)) === realpathSync(process.argv[1])) {
  main(process.argv.slice(2)).then((result) => {
    console.log(JSON.stringify(result, null, 2));
    if (Object.hasOwn(result, "ok") && !result.ok) process.exitCode = 1;
  }).catch((error) => {
    console.error(error.stack || error.message);
    process.exitCode = 2;
  });
}
