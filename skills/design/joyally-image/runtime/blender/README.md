# Joyally Image integrated Blender workshop

These seven production modules, nine Python tools and their procedures are **inside joyally-image**. No sibling Skill, Scenario MCP, `npx skills add` or external Skill dispatcher is required. The `scenario-blender-*` subdirectory names preserve source-relative Python imports and provenance; they are internal package paths, not separate installed Skills. `workflow.md` files are internal manuals, without Skill registration metadata.

## Execute from this installation

1. Run `python3 <joyally-image>/scripts/blender_tools.py`. It checks bundled hashes and reports whether a Blender executable is present. `runtime: missing` means modeling cannot run yet, even if `status: pass` says the files are intact.
2. In the available Blender runtime, run the import probe:
   ```sh
   blender --background --factory-startup --python-exit-code 1 --python /path/to/joyally-image/scripts/blender_tools.py -- --probe
   ```
   This checks imports only. It does not enable add-ons, alter a scene or certify modeling quality. Use an executable path when Blender is not on PATH. For a GUI bridge, use its actual Python execution tool and the loader below; invent no Scenario-specific MCP tools.
3. Read the relevant internal `workflow.md`, then `references/procedures.md` and the critique before executing that stage. Work in a saved copy, call scoped functions on named task objects, inspect actual outputs and preserve stage checkpoints. The expert module has API/reliability references instead of procedures.

Inside Blender:

```python
import sys
sys.path.insert(0, '/path/to/joyally-image/scripts')
from blender_tools import load
audit, review, gui = load('expert')
retopo = load('retopology')
# Inspect the task-owned object and choose the operation after reading its procedures.
report = retopo.topology_report(task_object)
```

Do not load Blender libraries into an ordinary Python environment by installing an arbitrary `bpy` wheel. Use the available compatible Blender application or bridge. The upstream was developed against Blender 5.2.1; probe and adapt version-sensitive APIs on the installed version. `numpy`, `bmesh`, `mathutils` and `bpy_extras` are Blender-side dependencies. Rigify is needed for the Rigify branch, `openvdb` for the relevant sculpting branch, and Blender Essentials assets for some hair/brush functions; discover each only when its branch is used. They are not supplied by this package. There are manual-rig and mesh/card alternatives where the requested result permits them.

## Included production modules

| Stage | Internal manual | Executable tools |
|---|---|---|
| Execution, geometry QA and review sheets | [Expert](scenario-blender-expert/workflow.md) | `bx_audit`, `bx_review`, `bx_gui` |
| Character volumes and sculpting | [Sculpting](scenario-blender-sculpting/workflow.md) | `bx_sculpt` |
| Deformation topology | [Retopology](scenario-blender-retopology/workflow.md) | `bx_retopo` |
| UV, density, packing and bake | [UV/baking](scenario-blender-uv-baking/workflow.md) | `bx_uvbake` |
| Materials, painting and look development | [Texturing/shading](scenario-blender-texturing-shading/workflow.md) | `bx_materials` |
| Hair guides, clumps and cards | [Hair](scenario-blender-hair/workflow.md) | `bx_hair` |
| Body/face controls, weights and deformation review | [Rigging](scenario-blender-rigging/workflow.md) | `bx_rig` |

A stage name selects an internal module; Joyally Image retains ownership of the whole asset. Model creation, iteration and acceptance follow [3D modeling](../../references/3d-modeling.md) and [character production](../../references/3d-character.md). Video direction and lip-sync performance consume the finished asset through `joyally-video`; they are not additional dependencies for modeling.

## Adaptation and limits

- Upstream `SKILL.md` entrypoints were converted to internal `workflow.md` manuals, with external Skill-install instructions and the Scenario-specific execution router removed. Python tools and detailed references retain upstream code and attribution. Source and packaged hashes are in [UPSTREAM.json](UPSTREAM.json); MIT permission is in [LICENSE](LICENSE).
- In upstream examples, `<skills>` means **this `runtime/blender` directory**; `<skill>` means the corresponding internal module directory. Prefer the loader so callers need not construct these paths.
- Specialist names outside the seven packaged modules are historical upstream references, not dispatch instructions or bundled capabilities. Use the current host's available tooling for such operations and report absent dependencies. No hidden download or provider fallback occurs.
- Source thresholds, proportions and material constants are examples, not global art requirements. Preserve the user's age/style and the consuming runtime's budget. The Joyally source review records disagreements with blanket upstream rules.
- Some helper operations reset materials, replace a generated rig, save a copy or temporarily change scene lighting; read their implementation/procedure before use on an existing scene. `cycle_check` starts a child Blender process; its empty list alone does not prove the child completed successfully. Verify process/runtime evidence as well.
- Bundle integrity, static syntax and import tests are not aesthetic or deformation acceptance. Evaluate actual model renders, expression poses and target-runtime exports before delivery. Local Blender execution has not yet been validated for this integration.
