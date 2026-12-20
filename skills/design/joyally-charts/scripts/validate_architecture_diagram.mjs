#!/usr/bin/env node

import { realpathSync } from "node:fs";
import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { validateDiagramFromArgv } from "./validate_diagram_layout.mjs";
import { analyzeStaticArchitecture, compareStaticArchitectures } from "./static_architecture_analysis.mjs";

const FORMAL_ARCHITECTURE_PRESET = [
  "--strict",
  "--min-gap", "48",
  "--edge-clearance", "12",
  "--marker-clearance", "12",
  "--arrow-join-tolerance", "2",
  "--arrow-tangent-tolerance", "8",
  "--marker-shaft-tolerance", "0.25",
  "--label-clearance", "8",
  "--label-gap", "8",
  "--connector-label-clearance", "16",
  "--accent-border-clearance", "12",
  "--accent-text-clearance", "8",
  "--boundary-clearance", "24",
  "--divider-node-clearance", "16",
  "--text-node-clearance", "18",
  "--canvas-clearance", "24",
  "--min-font-size", "16",
  "--max-edge-crossings", "0",
  "--min-edge-length", "48",
  "--max-marker-size", "16",
];

export async function validateArchitectureDiagramFromArgv(argv) {
  if (argv.length === 0) {
    throw new Error("Usage: validate_architecture_diagram.mjs <diagram.html-or-svg> [layout overrides] [--from node --to node] [--reach upstream|downstream] [--analysis-output report.json] | plan <model.json> | delta <base.json> <head.json>");
  }
  if (argv[0] === "plan") {
    if (argv.length !== 2) throw new Error("Usage: validate_architecture_diagram.mjs plan <model.json>");
    return analyzeStaticArchitecture(JSON.parse(await readFile(argv[1], "utf8")), { stage: "pre-drawing" });
  }
  if (argv[0] === "delta") {
    if (argv.length !== 3) throw new Error("Usage: validate_architecture_diagram.mjs delta <base.json> <head.json>");
    return compareStaticArchitectures(JSON.parse(await readFile(argv[1], "utf8")), JSON.parse(await readFile(argv[2], "utf8")));
  }
  const [input, ...overrides] = argv;
  const layoutArgs = [];
  const analysis = {};
  const requireOptionValue = (option, index) => {
    const value = overrides[index + 1];
    if (!value || value.startsWith("--")) throw new Error(`${option} requires a value.`);
    return value;
  };
  for (let index = 0; index < overrides.length; index += 1) {
    const arg = overrides[index];
    if (arg === "--from") analysis.from = requireOptionValue(arg, index++);
    else if (arg === "--to") analysis.to = requireOptionValue(arg, index++);
    else if (arg === "--reach") analysis.reach = requireOptionValue(arg, index++);
    else if (arg === "--analysis-output") analysis.output = requireOptionValue(arg, index++);
    else layoutArgs.push(arg);
  }
  if ((analysis.from && !analysis.to && !analysis.reach) || (analysis.to && !analysis.from)) throw new Error("Use --from with --to for a route, or --from with --reach upstream|downstream.");
  if (analysis.reach && !["upstream", "downstream"].includes(analysis.reach)) throw new Error("--reach must be upstream or downstream.");
  const report = await validateDiagramFromArgv([input, ...FORMAL_ARCHITECTURE_PRESET, ...layoutArgs]);
  const architecture = analyzeStaticArchitecture(report.semanticModel, {
    stage: "rendered-static",
    from: analysis.from,
    to: analysis.to,
    reach: analysis.reach,
    layoutErrors: report.errors,
  });
  const result = {
    ...report,
    layoutOk: report.ok,
    ok: report.ok && architecture.ok,
    architecture,
  };
  if (analysis.output) await writeFile(analysis.output, `${JSON.stringify(architecture, null, 2)}\n`, "utf8");
  return result;
}

if (process.argv[1] && realpathSync(fileURLToPath(import.meta.url)) === realpathSync(process.argv[1])) {
  validateArchitectureDiagramFromArgv(process.argv.slice(2)).then((report) => {
    console.log(JSON.stringify(report, null, 2));
    if (!report.ok) process.exitCode = 1;
  }).catch((error) => {
    console.error(error.stack || error.message);
    process.exitCode = 2;
  });
}
