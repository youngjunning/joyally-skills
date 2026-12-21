# Dynamic diagrams

Use this route when the diagram itself must remain clickable, zoomable, editable, focusable, presentable, or explorable. `joyally-diagrams` owns the complete diagram package and its bundled runtime. Do not expose the upstream implementation name in ordinary replies, artifacts, captions, metadata, or reader-facing documentation; retain it only in licenses, provenance, compatibility internals, or explicit implementation debugging.

## Contract

1. Lock the reader question, evidence, node and boundary names, relationships, direction, ordering, states, uncertainty, and required interactions before styling.
2. Resolve this Skill's own generic entrypoint, `scripts/joyally-diagram.mjs`, relative to the active `joyally-diagrams` directory. Do not discover the runtime through `joyally-design` or `joyally-image`, and do not hardcode a user or repository path into the artifact.
3. Select the matching typed JSON IR: architecture, workflow, sequence, dataflow, lifecycle, ERD, tree, class, timeline, waterfall, or explainer. Preserve that IR beside the delivered artifact as the editable semantic source.
4. Validate the IR, deliver a self-contained HTML viewer, then create a readable static preview from the same source. The interactive HTML and static preview form one package; do not maintain separate semantics.
5. Inspect the final viewer at desktop and narrow widths. Verify keyboard access, focus and path exploration, zoom, long labels, printing, and Reduced Motion. Re-run browser geometry gates after any coordinate, font, label, edge, or CSS change.

## Acceptance

- Typed validation passes and every visible label, edge, boundary, state, and source marker matches the locked evidence.
- The interactive HTML is self-contained or follows the destination's explicit embed contract.
- The paired static artifact opens, exports, prints, and remains understandable without viewer JavaScript, CSS, assets, iframe, or runtime.
- On an editable destination page, the static diagram appears in reading flow and the interactive viewer opens in a tested accessible modal/lightbox rather than running inline.
- The editable IR, dynamic HTML, independent static source and export, browser evidence, upload result, and publication status are reported separately.
- A zero-error schema result is not visual proof. Missing browser measurement, inaccessible interaction, unreadable print output, or untested narrow layout remains explicit.

If the bundled runtime is missing, treat the dynamic branch as incomplete and still deliver the independently rendered static artifact. Mark every unsupported interaction as unfinished. Never relabel the static artifact as dynamic, and never replace a verified diagram with a plausible generated picture.

## Generic command

Use the Joyally Diagrams entrypoint for validation and delivery:

```bash
node <joyally-diagrams-dir>/scripts/joyally-diagram.mjs validate architecture input.json --quality showcase --json
node <joyally-diagrams-dir>/scripts/joyally-diagram.mjs deliver architecture input.json output.html --quality showcase --json
```

`scripts/joyally-archify.mjs` remains a filename-only compatibility alias inside Joyally Diagrams. New documentation, examples, CI and callers use only `joyally-diagram.mjs`.

## Migration from earlier owners

The runtime no longer belongs to Joyally Design. Update callers as follows:

| Deprecated call | Canonical call |
| --- | --- |
| Removed Joyally Design diagram commands | `node <joyally-diagrams>/scripts/joyally-diagram.mjs <args>` |
| `node <joyally-charts>/scripts/joyally-diagram.mjs <args>` | `node <joyally-diagrams>/scripts/joyally-diagram.mjs <args>` |

Joyally Charts retains deprecated forwarders for `joyally-diagram.mjs` and `joyally-archify.mjs`. Each forwards directly to a sibling `joyally-diagrams` install. A standalone Joyally Diagrams installation includes its own runtime.
