#!/usr/bin/env node

import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { analyzeStaticArchitecture, compareStaticArchitectures, layoutDiagnostics } from "./static_architecture_analysis.mjs";
import { validateArchitectureDiagramFromArgv } from "./validate_architecture_diagram.mjs";

const model = {
  meta: { question: "How does a task reach the ERP and return?", direction: "left-to-right", mainPath: ["erp", "hub", "agent", "page"] },
  nodes: [
    { id: "erp", label: "ERP", kind: "system", evidence: ["spec#erp"] },
    { id: "hub", label: "Hub", kind: "service", evidence: ["api#task"] },
    { id: "agent", label: "Agent", kind: "runtime", evidence: ["runtime#agent"] },
    { id: "page", label: "Business page", kind: "external", evidence: ["spec#page"] },
    { id: "evidence", label: "Result evidence", kind: "store", evidence: ["spec#result"] },
  ],
  relationships: [
    { id: "create", from: "erp", to: "hub", label: "create task", kind: "control", evidence: ["api#task"] },
    { id: "dispatch", from: "hub", to: "agent", label: "dispatch", kind: "control", evidence: ["runtime#dispatch"] },
    { id: "execute", from: "agent", to: "page", label: "operate", kind: "control", evidence: ["runtime#execute"] },
    { id: "capture", from: "page", to: "evidence", label: "capture result", kind: "data", evidence: ["spec#result"] },
    { id: "return", from: "evidence", to: "hub", label: "return result", kind: "data", evidence: ["api#result"] },
  ],
  boundaries: [{ id: "joyally", label: "Joyally", kind: "ownership", members: ["hub", "agent", "evidence"], evidence: ["spec#owner"] }],
};

const analysis = analyzeStaticArchitecture(model, { from: "erp", to: "page", reach: "downstream" });
assert.equal(analysis.contract, "joyally-static-architecture-analysis-v1");
assert.equal(analysis.ok, true);
assert.deepEqual(analysis.route.nodes, ["erp", "hub", "agent", "page"]);
assert.ok(analysis.reachability.nodes.includes("evidence"));
assert.equal(analysis.semanticLens.relationshipKinds.control, 3);
assert.equal(analysis.routingSheet.find((edge) => edge.id === "return").channel, "outer-feedback");
assert.equal(analysis.diagnostics.length, 0);

const invalid = analyzeStaticArchitecture({
  meta: {},
  nodes: [{ id: "a", label: "A" }],
  relationships: [{ id: "broken", from: "a", to: "missing" }],
});
assert.equal(invalid.ok, false);
assert.ok(invalid.diagnostics.some((item) => item.code === "static/semantic/relationship-endpoint-missing"));
assert.ok(invalid.diagnostics.some((item) => item.code === "static/guidance/reader-question-missing"));

const unknownQuery = analyzeStaticArchitecture(model, { from: "missing", to: "page" });
assert.equal(unknownQuery.ok, false);
assert.ok(unknownQuery.diagnostics.some((item) => item.code === "static/analysis/query-node-missing"));

const invalidMainPath = analyzeStaticArchitecture({
  meta: { question: "What is the main path?", mainPath: ["a", "missing", "b"] },
  nodes: [{ id: "a", evidence: ["spec#a"] }, { id: "b", evidence: ["spec#b"] }],
  relationships: [],
});
assert.equal(invalidMainPath.ok, false);
assert.ok(invalidMainPath.diagnostics.some((item) => item.code === "static/semantic/main-path-node-missing"));

const disconnectedMainPath = analyzeStaticArchitecture({
  meta: { question: "What is the main path?", mainPath: ["a", "b"] },
  nodes: [{ id: "a", evidence: ["spec#a"] }, { id: "b", evidence: ["spec#b"] }],
  relationships: [],
});
assert.equal(disconnectedMainPath.ok, false);
assert.ok(disconnectedMainPath.diagnostics.some((item) => item.code === "static/semantic/main-path-relationship-missing"));

const separateCycles = analyzeStaticArchitecture({
  meta: { question: "How do two feedback loops connect?", mainPath: ["a", "b"] },
  nodes: ["a", "b", "c", "d"].map((id) => ({ id, evidence: [`spec#${id}`] })),
  relationships: [
    { id: "ab", from: "a", to: "b", label: "ab", evidence: ["spec#ab"] },
    { id: "ba", from: "b", to: "a", label: "ba", evidence: ["spec#ba"] },
    { id: "cd", from: "c", to: "d", label: "cd", evidence: ["spec#cd"] },
    { id: "dc", from: "d", to: "c", label: "dc", evidence: ["spec#dc"] },
    { id: "ac", from: "a", to: "c", label: "ac", evidence: ["spec#ac"] },
  ],
});
assert.equal(separateCycles.routingSheet.find((edge) => edge.id === "ac").channel, "branch");
assert.equal(separateCycles.routingSheet.find((edge) => edge.id === "ba").channel, "outer-feedback");

const denseNodes = Array.from({ length: 30 }, (_, index) => ({ id: `n${index}`, evidence: [`spec#n${index}`] }));
const denseRelationships = denseNodes.flatMap((node, index) => denseNodes.slice(index + 1).map((target) => ({
  id: `${node.id}-${target.id}`,
  from: node.id,
  to: target.id,
  label: "next",
  evidence: ["spec#dense"],
})));
const dense = analyzeStaticArchitecture({ meta: { question: "What is the inferred path?" }, nodes: denseNodes, relationships: denseRelationships });
assert.equal(dense.ok, true);
assert.equal(dense.graph.mainPath.nodes.length, 30);

const layout = layoutDiagnostics([{ type: "edge-edge-crossings", pairs: [["a-b", "c-d"]] }]);
assert.equal(layout[0].code, "static/layout/edge-edge-crossings");
assert.ok(layout[0].supportedFixes[0].includes("outer rail"));

const delta = compareStaticArchitectures(model, {
  ...model,
  nodes: [...model.nodes, { id: "audit", label: "Audit", kind: "store", evidence: ["spec#audit"] }],
  relationships: model.relationships.map((edge) => edge.id === "dispatch" ? { ...edge, label: "dispatch task" } : edge),
});
assert.deepEqual(delta.nodes.added, ["audit"]);
assert.deepEqual(delta.relationships.changed, ["dispatch"]);

const work = await mkdtemp(path.join(tmpdir(), "static-architecture-analysis-"));
try {
  const diagram = path.join(work, "diagram.html");
  const analysisFile = path.join(work, "analysis.json");
  await writeFile(diagram, `<!doctype html>
<html data-layout-kind="architecture" data-reader-question="How does A reach B?" data-reading-direction="left-to-right" data-main-path="a b">
<head><style>*{box-sizing:border-box}html,body{margin:0;width:800px;height:450px;overflow:hidden}.node{position:absolute;width:160px;height:90px;border:1px solid}.label{position:absolute;width:100px;height:24px}svg{position:absolute;inset:0}</style></head>
<body>
  <div class="node" style="left:40px;top:100px" data-layout-node="a" data-node-kind="system" data-responsibility="starts" data-evidence="spec#a"><div style="position:absolute;left:20px;top:25px;width:100px;height:40px;font-size:16px" data-layout-text="a-copy" data-node-ref="a">System A</div></div>
  <div class="node" style="left:500px;top:100px" data-layout-node="b" data-node-kind="service" data-responsibility="finishes" data-evidence="spec#b"><div style="position:absolute;left:20px;top:25px;width:100px;height:40px;font-size:16px" data-layout-text="b-copy" data-node-ref="b">Service B</div></div>
  <div class="label" style="left:300px;top:60px;font-size:16px" data-layout-label="a-b-label" data-edge-ref="a-b">sends task</div>
  <svg viewBox="0 0 800 450"><path style="stroke:#468b84;stroke-width:4;stroke-linecap:butt;fill:none" data-layout-edge="a-b" data-from="a" data-to="b" data-flow="right" data-edge-kind="control" data-evidence="api#task" d="M212 145H476"/><path data-arrow-for="a-b" d="M476 137L486 145L476 153Z" fill="#468b84"/></svg>
</body></html>`, "utf8");
  const rendered = await validateArchitectureDiagramFromArgv([diagram, "--width", "800", "--height", "450", "--from", "a", "--to", "b", "--reach", "downstream", "--analysis-output", analysisFile]);
  assert.equal(rendered.layoutOk, true, JSON.stringify(rendered.errors));
  assert.equal(rendered.ok, true, JSON.stringify(rendered.architecture.diagnostics));
  assert.deepEqual(rendered.architecture.route.nodes, ["a", "b"]);
  assert.deepEqual(rendered.architecture.reachability.nodes, ["a", "b"]);
  assert.equal(rendered.semanticModel.nodes[0].responsibility, "starts");
  const written = JSON.parse(await readFile(analysisFile, "utf8"));
  assert.equal(written.contract, "joyally-static-architecture-analysis-v1");

  const invalidModelFile = path.join(work, "invalid-model.json");
  await writeFile(invalidModelFile, JSON.stringify({ meta: { question: "Query" }, nodes: [{ id: "a", evidence: ["spec#a"] }], relationships: [] }), "utf8");
  const cli = new URL("./static_architecture_analysis.mjs", import.meta.url).pathname;
  const validatorCli = new URL("./validate_architecture_diagram.mjs", import.meta.url).pathname;
  const runExitCode = (args) => new Promise((resolve, reject) => {
    const child = spawn(process.execPath, args, { stdio: "ignore" });
    child.once("error", reject);
    child.once("exit", resolve);
  });
  const exitCode = await runExitCode([cli, "inspect", invalidModelFile, "--from", "missing", "--reach", "downstream"]);
  assert.equal(exitCode, 1);
  assert.equal(await runExitCode([cli, "inspect", invalidModelFile, "--from"]), 2);
  assert.equal(await runExitCode([validatorCli, diagram, "--analysis-output"]), 2);
} finally {
  await rm(work, { recursive: true, force: true });
}

console.log("PASS static architecture analysis");
