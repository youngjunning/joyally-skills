# Professional 3D Skill integration

Reviewed 2026-11-29. These are source-maintained Skills, inspected for concrete workflows and evidence. “Professional” here describes production coverage, not certification or a guarantee of this host's output quality. Integration means adapting selected methods into Joyally's asset contract, production sequence and checks. It does not install every upstream Skill, execute its tests, or import its default visual style.

## Blender production foundation

Source: [Scenario Blender Skills](https://github.com/scenario-labs/skills/tree/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender), fixed commit `3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b`, MIT. Inspected the seven Skill entrypoints below and the root license. The upstream provides domain toolkits, expert references and test records; those records are upstream evidence, not tests run by Joyally. Its Blender 5.2 assumptions and Scenario-specific MCP calls require host adaptation.

| Upstream Skill | Integrated behavior | Joyally destination |
|---|---|---|
| [scenario-blender-expert](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-expert/SKILL.md) | Small stage operations, live/headless distinction, silhouette/surface/wire review, fix before advancing | `3d-modeling.md`: execution and stage gates |
| [scenario-blender-sculpting](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-sculpting/SKILL.md) | Primary volumes before surface detail, low-resolution proportion checks, neutral base and expression tests | Face structure and visual acceptance |
| [scenario-blender-retopology](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-retopology/SKILL.md) | Planned deformation loops, feature islands, pole placement and subdivided-surface review | Topology and character finishing |
| [scenario-blender-uv-baking](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-uv-baking/SKILL.md) | Camera-driven texel density, pixel padding, measured bake projection and small-bake review | UV/bake stages |
| [scenario-blender-texturing-shading](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-texturing-shading/SKILL.md) | Editable material layers, color/data map separation and lighting-controlled evaluation | Material and look-development stage |
| [scenario-blender-hair](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-hair/SKILL.md) | Flow/parting/silhouette before density; pose checks and portable cards/mesh choice | Hair finishing |
| [scenario-blender-rigging](https://github.com/scenario-labs/skills/blob/3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b/skills/dcc/blender/scenario-blender-rigging/SKILL.md) | Editable rig source, measured weight failures, garment tests, placement→weights→correctives diagnosis | Body rig and export checks |

Keep thresholds conditional on the actual asset and runtime. Do not import sample face counts, head proportions, bake distances, universal material values or an upstream character's aesthetics as global requirements. Do not adopt blanket claims that normal maps and displacement can never coexist: avoid double-counting the same relief, but choose channels by frequency and target renderer. Likewise, engine comparisons do not make one engine universally authoritative.

When an upstream helper is needed, first read that pinned module's procedures, code, dependencies and license, then verify it against the installed Blender version on a disposable task asset. The `bx_*` modules are **not bundled** here; do not call them as installed functions or silently install their MCP/paid providers. Current Joyally executable support is `scripts/audit_character.py` for declared glTF/VRM structure.

## Generation and avatar-specific sources

[3D character production](3d-character.md#sources-and-adaptation) pins three additional Skills: Meshy's official image-to-riggable-mesh preparation, community VRoid/VRM cleanup, and Three.js animation. They cover input preparation, preserving facial data, and consuming rig/morph channels. They do not establish a tested end-to-end avatar generator in this host. Body rigging remains distinct from facial binding and phoneme-aligned performance.

## License notice for adapted Scenario methods

MIT License

Copyright (c) 2026 Scenario Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
