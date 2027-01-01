# Visual routing for reader-facing work

Select the artifact that answers the reader's question. Preserve editable sources and verify semantic relationships independently of visual quality. For coordinated inline artwork see [article illustration planning](article-illustration-plan.md).

## Selection

| Reader need and artifact | Default owner | What stays deterministic |
| --- | --- | --- |
| Interactive, editable, zoomable, or explorable architecture, workflow, sequence, dataflow, or lifecycle diagram | joyally-diagrams | Nodes, containment, ordering, edges, labels, states, and evidence |
| Static architecture, knowledge map, flow, sequence, dataflow, or lifecycle image for an article, slide, or share | joyally-diagrams | Nodes, containment, ordering, edges, labels, states, and evidence |
| Scene-led or identity-led cover, editorial illustration, atmosphere, portrait, texture | joyally-image | Exact titles, figures, identifiers, or captions added outside the raster model when needed |
| Comic article with recurring characters, scene actions, and dialogue | [comic-articles.md](comic-articles.md) owns article integration; joyally-design leads comic design; joyally-image produces pixels | Dialogue, commands, facts, reading order, and any explanatory relationships |
| Statistical charts, scientific plots, numeric comparisons | joyally-charts or reproducible plotting code | Data, scales, axes, units, uncertainty, legends |
| Lookup, specifications, small comparisons | Markdown or document table | Values and column meanings; an image is often unnecessary |
| Current product behavior or an observed failure | Real screenshot or recording | Provenance and any annotations; identify a mockup as illustrative |

## Production boundaries

Use the available specialist for each artifact. `joyally-diagrams` maintains the editable graph, labels and static or interactive exports. Preserve an existing source format when practical. Recover ambiguous relationships before drawing them. An interactive complement needs an inline export where the reader cannot run it. Verify both at reading size. Use accurate coordinates and a legend when location carries meaning.

For data figures, derive marks and labels from verified values. Check transformations, axis limits, denominators, units, missing observations and error bars. Use a table when readers need exact lookups. A photograph or generated illustration cannot supply measurements.

`joyally-design` owns layout and visual direction. `joyally-image` owns raster artwork and image edits. For persistent blog covers apply the [cover brief](article-cover.md). Keep explanations in the body.

For a mixed figure, generate only the visual layer that benefits from generation. Render exact labels, numbers, arrows, UI annotations, and state distinctions separately, then check the composite. Skip the generated background when it adds no explanatory value. Existing vector diagrams should normally be edited in their source format.

## Mixed examples

| Request | Route and acceptance |
| --- | --- |
| “写 AnyUse 架构文章，配封面和架构图” | Writing supplies the cover brief and verifies the text. Design sets direction, Image produces the cover and Diagrams verifies the architecture |
| “把白板草图整理成可缩放的框架图” | Recover the intended topology, mark ambiguous handwriting, then use joyally-diagrams for an editable graph; do not treat handwriting as confirmed evidence |
| “做一张静态 PNG 的请求时序图” | joyally-diagrams produces and exports it; keep participants, ordering, direction, and labels deterministic |
| “知识体系画成河流或山脉，术语必须准确” | Custom deterministic semantic labels over optional joyally-image scenery; use real coordinates and a legend only if they carry meaning |
| “对比三种执行器的成功率和 P95” | Verified measurements in a table or plotting tool; neither a generated chart nor an architecture diagram supplies evidence |
| “保持这张插画的人物，换背景” | Image-edit workflow with the identity reference; preserve identity rather than rebuilding it as diagram nodes |
| “只改现有 SVG 的一个节点名称” | Edit the existing vector source and revalidate references/layout; image generation is unnecessary |

## Handoff check

1. Each figure answers one named reader question and is placed near the claim it explains. Add another figure when it reduces a real reading burden, without a fixed count or a diagram quota.
2. Compare node names, relationships, ordering, states, numbers, and uncertainty with the source independently of visual polish. A generated backdrop cannot establish a system fact.
3. Inspect the final composite or static export at reading size for legibility, clipping, crossings, and missing fonts. A valid source specification is not proof of a readable export.
4. Keep editable source, exported asset, uploaded asset, article rendering, and publication status separate. Use the destination's existing upload and readback contract only when authorized.
5. If a preferred tool is unavailable, preserve the semantic contract with an available deterministic renderer or keep the affected figure explicitly unfinished. Never silently substitute a plausible raster picture for a verified diagram.
