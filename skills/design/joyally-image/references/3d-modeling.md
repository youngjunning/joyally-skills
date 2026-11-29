# 3D modeling and asset finishing

Use for actual geometry: props, environment assets, character meshes or model repair. For speaking characters, also use [3D character production](3d-character.md). A requested 3D *illustration* can remain a raster image; an editable or movable object needs a model. Resolve that distinction from the requested use.

## Production choices

Start with the consuming runtime and camera distance. Record units, orientation, pivot, required editable source, exchange format, material pipeline, deformation needs and device budget. Set polygon, texture and draw-call budgets from the actual consumer; a close-up face and a distant prop have different needs. Use a representative runtime measurement rather than a universal polygon limit.

| Asset/problem | Prefer | Check before committing detail |
|---|---|---|
| Precisely dimensioned or repeated hard-surface asset | Blender or available parametric tooling; explicit dimensions, bevels and reusable parts | Silhouette, scale, pivots, normals and shading under plain light |
| Organic sculpt or complex concept | Sculpting or available image-to-3D provider, followed by editable mesh cleanup | All-side volume, fused limbs, invented back surfaces and baked lighting |
| Anime presenter | VRoid or an editable licensed anime base, then targeted Blender work | Face appeal and expressions at final framing; base license and source availability |
| Existing model repair | Duplicate source and modify the failing stage | Before/after silhouettes, topology correspondence, UV and rig preservation |

An installed modeling application, callable CLI/MCP, or connected 3D service is an execution dependency. Discover actual versions and supported commands, then run a small import/export probe. Installing a Skill or finding an API document does not satisfy that dependency. Reference-image generation remains useful but is a separate artifact. For a provider job, record the request without secrets, input hashes, job ID, status and downloaded outputs; resume an existing job before spending on a duplicate.

Use the [bundled Blender workshop](../runtime/blender/README.md) and `scripts/blender_tools.py` directly; its sculpt, retopology, UV, material, hair and rig tools are part of Joyally Image. Identify whether the operation needs a live editor (brushes, paint, viewport context) or can run headless (data operations, renders, audits). Use the actual bridge schema; MCP tool names differ. For a CLI batch, set `--python-exit-code 1` and verify the expected output, because process success alone can hide Python/operator failure. Keep scripts scoped to named task objects and save stage copies. Inspect the installed API before using upstream 5.2-specific calls. [Professional Skill sources](3d-sources.md) records the modules and adaptation boundaries.

## Build in dependency order

1. **Blockout:** establish proportions, silhouette and separate functional parts under neutral light. Inspect front, side and three-quarter views. For a character, resolve head/body relationship, jaw/cheek volume, eyes and hair silhouette now. Save a checkpoint before details. A rejected silhouette returns here; shaders and accessories cannot repair it.
2. **Topology:** preserve silhouette while producing deformation-friendly loops around eyes, mouth and joints. Check duplicate/internal faces, inverted normals, tiny disconnected islands, self-intersections and fused parts. Closed solids need appropriate manifold topology; intentionally open hair cards, cloth or eyelids have different requirements. Retopologize where deformation or runtime cost needs it; quads everywhere are not the goal.
3. **UV and bake:** place seams away from the camera-facing focal area, control texel density and gutter padding, and check with a UV grid. Preserve deliberate mirrored UVs; record them when asymmetric paint is required. Bake high-to-low details with a tested cage/ray distance and inspect seams, thin parts and normal-map orientation. Topology-changing cleanup precedes final facial keys unless a verified transfer workflow preserves correspondence.
4. **Materials:** separate base color from lighting. Use the target shader convention: PBR for the appropriate surface, MToon/toon for an approved anime direction. Check sRGB color textures versus linear data maps, normal convention, alpha mode/order and double-sided surfaces. Eyes, lashes, hair and skin need deliberate treatment; more specular and bloom do not automatically improve appeal.
5. **Rig when required:** establish scale and transforms before binding; map bones and verify influence weights through shoulder, elbow, hip, knee and head rotations. Evaluate facial keys independently and together. Preserve a rest-pose source; use corrective shapes when deformation needs them. An auto-rig is a candidate, not a completed performance asset.
6. **Export and read back:** export to a new file, reopen it in the consuming runtime and compare against the source. Verify materials, textures, scale, bounds, skin, morph channels and animation names; package external resources locally. GLB, FBX and VRM are not interchangeable without import checks. Use the provider's original and an editable source alongside the final export when available.

At each stage, inspect a silhouette, neutral-shaded surface and wireframe from the same views. Name the weakest visible problem, repair that stage and render again before adding detail. Numbers and visual judgment are separate gates; a lower surface-error metric cannot approve a visibly lumpy face.

### Deforming characters: professional finishing

- **Face structure:** establish skull, jaw, cheeks, eye sockets and eyelids as connected volumes. Keep a neutral basis; test smiles and speech early enough to reveal proportion errors. Retain intended stylization across neighboring features, rather than inflating a single feature. Use fine surface work only after the primary volumes read correctly in profile and three-quarter views.
- **Retopology plan:** mark eye/mouth loops, expression bounds, joint bends and quiet areas for poles before building the cage. Build feature islands with compatible boundary counts, then join them. Inspect closed loops and the subdivided surface, not only the snapped base cage. Auto-remesh can supply background/static geometry or a starting surface; a speaking face needs deformation-aware cleanup.
- **Hair:** choose mesh clumps/cards for a portable anime avatar or curves for a compatible renderer. Establish parting, hairline, major clump flow and silhouette before density and flyaways. Verify scalp coverage and face/shoulder clearance in poses. Strand or curve systems need conversion/baking and runtime checks when the export cannot carry them.
- **Rig source:** retain a metarig or equivalent editable construction source separately from generated controls. Correct joint placement/roll first, weights second, deformation correctives last. Measure unweighted vertices and unintended cross-body influences; auto-weight operators can report completion while binding failed. Test garments with the body, especially hanging skirts/coats; nearest-surface transfer alone may not suit them.
- **Portable deformation:** evaluate the exported result. Blender-only constraints, corrective modifiers or volume preservation need baking or an equivalent target mechanism. A nice `.blend` viewport does not demonstrate a correct VRM/GLB.
- **UV/bake review:** derive density from framing, choose pixel padding for the target texture/mip chain, and test a small bake first. Inspect wrong-part hits, misses and inverted patches before increasing resolution. Preserve intentional mirrored UVs for albedo, but give different baked illumination unique texels where needed.

## Visual acceptance

Produce a compact contact sheet from the **actual model**: front, three-quarter, profile and back under consistent neutral light, plus the intended shot lighting. For a face, include neutral, closed-mouth smile, open-mouth speech and blink. Inspect at final viewing size and close up; one flattering front render is insufficient.

Fix the lowest failing layer first: silhouette/proportions → topology/deformation → materials → lighting/framing. For cute anime characters, use the user-approved reference to judge cheeks/jaw, eye spacing, eyelid shape, iris visibility, brow/mouth expression and hair volume together. Do not reduce the direction to giant eyes, a tiny mouth or extra ornaments. Character-specific age and costume remain in the project brief, not in this reusable Skill.

The inspector in `scripts/audit_character.py` is a **structural preflight** for glTF/GLB/VRM. It does not open Blender, generate a mesh, certify surface quality or replace the Khronos validator. After it, inspect deformations and performance in the actual runtime. Record visual review as pending until those renders have been examined.

## Provenance

The seven professional modules and nine tools are bundled with their MIT license and fixed-source manifest; see [3D Skill provenance](3d-sources.md). Format references: [Blender modeling manual](https://docs.blender.org/manual/en/latest/modeling/index.html), [Blender shape keys](https://docs.blender.org/manual/en/latest/animation/shape_keys/index.html), [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator). Check the installed version before executing version-sensitive operations; this Skill bundles no Blender application, model weights or paid add-ons.
