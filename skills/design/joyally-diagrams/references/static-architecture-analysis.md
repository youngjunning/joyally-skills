# Static architecture analysis

Joyally's static architecture path adds pre-drawing guidance, drawing-time diagnostics, and graph analysis without loading, importing, or bundling the interactive runtime. The static HTML/SVG remains independently runnable and exportable.

Set `DIAGRAMS_SKILL_DIR` to the absolute directory containing the `joyally-diagrams` `SKILL.md`. Use absolute paths for models, diagrams, screenshots, and reports so the commands behave the same from a repository root, an article workspace, or a temporary export directory.

## 1. Pre-drawing guidance

Write a semantic model before layout:

```json
{
  "meta": {
    "question": "What should the reader understand or decide?",
    "direction": "left-to-right",
    "mainPath": ["erp", "hub", "agent"]
  },
  "nodes": [
    { "id": "erp", "label": "ERP", "kind": "system", "evidence": ["spec#erp"] }
  ],
  "relationships": [
    { "id": "create", "from": "erp", "to": "hub", "label": "create task", "kind": "control", "evidence": ["api#task"] }
  ],
  "boundaries": [
    { "id": "joyally", "label": "Joyally", "kind": "ownership", "members": ["hub", "agent"], "evidence": ["spec#owner"] }
  ]
}
```

Run:

```bash
node "$DIAGRAMS_SKILL_DIR/scripts/validate_architecture_diagram.mjs" plan /absolute/path/architecture-model.json
```

The report returns the reader question, semantic lens, roots/sinks/hubs/cycles, authored or inferred main-path candidate, bounded drawing guidance, a per-relationship routing sheet, evidence gaps, and supported fixes. Authored main paths must name existing nodes connected by authored directed relationships. Inferred paths use deterministic SCC condensation plus DAG analysis, so dense diagrams do not trigger unbounded simple-path enumeration; they remain placement candidates, not architecture facts.

## 2. Drawing-time diagnostics

Annotate the independent static source with the existing `data-layout-*` contract. Optional semantic annotations enrich analysis:

- root: `data-reader-question`, `data-reading-direction`, `data-main-path="erp hub agent"`;
- node: `data-node-kind`, `data-boundary`, `data-responsibility`, `data-evidence="source-a | source-b"`;
- relationship: `data-edge-kind`, `data-evidence`;
- boundary: `data-boundary-label`, `data-boundary-kind`, `data-wraps="hub agent"`, `data-evidence`.

Run the existing formal entrypoint:

```bash
node "$DIAGRAMS_SKILL_DIR/scripts/validate_architecture_diagram.mjs" /absolute/path/diagram.html \
  --width 1600 --height 900 --scale 2 \
  --screenshot /absolute/path/diagram.png \
  --analysis-output /absolute/path/diagram.analysis.json
```

The normal geometric errors remain release-blocking. The added `architecture.diagnostics` uses stable codes, subjects, severities, measured evidence from the existing gate, and bounded `supportedFixes`. Fix the connected neighborhood; never let a layout suggestion invent, remove, reverse, or merge semantic relationships.

## 3. Static graph analysis

The same command extracts an independent semantic model from the rendered static artifact and reports:

- Semantic Lens counts for node, relationship, and boundary kinds;
- roots, sinks, high-degree hubs, feedback cycles, and main-path candidate;
- a directed shortest route between two authored nodes;
- authored upstream or downstream reachability;
- per-edge routing intent and label-pocket guidance.

Examples:

```bash
node "$DIAGRAMS_SKILL_DIR/scripts/validate_architecture_diagram.mjs" /absolute/path/diagram.html --from erp --to page
node "$DIAGRAMS_SKILL_DIR/scripts/validate_architecture_diagram.mjs" /absolute/path/diagram.html --from hub --reach downstream
node "$DIAGRAMS_SKILL_DIR/scripts/validate_architecture_diagram.mjs" delta /absolute/path/base-model.json /absolute/path/head-model.json
```

These are static reports, not interactive viewer state. Reachability means closure over authored directed relationships; it is not runtime impact, blast radius, or observed causality. Route analysis never infers an edge from visual proximity. Unknown route or reachability node IDs are errors rather than empty successful answers.

## Acceptance

- No interactive runtime, asset, viewer DOM, iframe, or script is present in the static source or export.
- The semantic model and rendered annotations agree on stable IDs, endpoints, direction, labels, boundaries, and evidence.
- Pre-drawing guidance distinguishes authored facts from inferred placement candidates.
- Every layout diagnostic carries a stable code and an actionable but semantics-preserving repair.
- Route and reachability answers use authored directed relationships only.
- The formal geometry gate, full-size raster review, and destination-size review still pass independently.
