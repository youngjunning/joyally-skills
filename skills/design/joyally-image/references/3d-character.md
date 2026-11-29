# Real 3D character production

Use for an editable, movable character or digital presenter. A rendered portrait, a talking-photo video, a skinned mesh, a facial rig and a finished speaking performance are different deliverables. Name the requested one and report only the artifacts actually produced.

For mesh construction, topology, UV/baking, shaders and export, follow [3D modeling](3d-modeling.md). This reference adds character-specific identity and facial-binding requirements.

## Asset contract and runtime

Record character age, visual medium, silhouette, face/hair/outfit identity, target camera distance, target runtime and format, speaking language, required expressions, source ownership and allowed derivative use. Age and visual direction come from the user; do not substitute a mature photorealistic person for a young anime presenter. Keep a rejected design rejected across later stages.

Before spending on references, inspect available modeling tools, provider credentials (presence only), model files and the rendering runtime. A Skill is guidance, not an installed model generator. Choose one viable route and state the missing execution dependency if none is available. Complete useful design and inspection work without relabeling a substitute as the requested model.

| Need | Production route | Evidence required |
|---|---|---|
| Anime-style speaking avatar | VRoid source or licensed editable VRM; Blender + VRM add-on when mesh/shape-key work is needed | Humanoid mapping, skin weights, MToon materials and facial expression binds survive export |
| New mesh from a concept | Available Meshy/Tripo or equivalent 3D provider, then retopology and rigging | Actual GLB/FBX with geometry, materials and body skin; facial rig is a separate gate |
| Existing rigged asset | Audit, work on a copy, preserve license and original source | Before/after model and bindings, deformation comparison and export readback |
| Talking-photo video | Image/video provider only when that output matches the request | Label as image-driven video; it does not supply a reusable 3D rig |

Do not assume an image-service key also authorizes or connects a 3D service. Use current provider documentation for model IDs, cost, supported pose and output formats; do not bake historical prices or model versions into the workflow. New software/service setup follows the current user's authorization and host capabilities. Keep the current provider and tools explicit; a fallback changes the delivered capability unless equivalence was verified.

## Reference and model development

When a user has approved a design, first read [reference-to-model likeness](character-likeness.md). The approved image is an identity constraint, not permission to substitute a vaguely similar stock avatar. Resolve the likeness study before production rigging or speech rendering.

1. Establish the design in a front and three-quarter head view, neutral and smiling, before detailed modeling. These are reference images, not completion of the model task. An existing approved model can be inspected directly instead.
2. For image-to-3D, prepare a separate full-body A-pose or suitable T-pose: complete silhouette, clear arm/torso and leg separation, diffuse even light, plain background, no cropped limbs or carried objects. A cinematic bust portrait is unsuitable as a rig-ready full-body input. Use `joyally-image`'s current image route for references; upstream Meshy image-provider defaults do not override it.
3. Save the raw mesh, textured mesh, rigged candidate and provider task receipts separately. Inspect topology, actual scale, vertex/joint weights, separate eyes/inner mouth where needed, texture references, material color space and alpha.
4. For VRoid/VRM cleanup, preserve original topology while transferring compatible facial shape keys. Vertex-changing operations can break shape-key correspondence; retain the pre-remesh source and verify binds after any rename, merge or export. Optional ARKit tooling must actually be available; never assume the upstream Blender MCP or an external shape-key add-on exists in the current host.
5. Import the delivered model into its target runtime. Rotate through front, three-quarter and profile, then inspect closed mouth, open vowels, blink and smile. Match face and body shading; evaluate silhouette and facial appeal at actual shot size before adding motion.

## Speaking-asset gate

Body auto-rigging and walking animations do not prove a face can speak. Require actual nonempty facial bindings for the target driver: VRM `aa/ih/ou/ee/oh` (or its legacy equivalents), blink, and the expressions needed by the performance. A name without a valid morph target is insufficient. ARKit names are not interchangeable with the five VRM vowels without a mapping.

Run the local structural inspector:

```sh
python3 scripts/audit_character.py /path/to/character.vrm --require-speaking
```

It reads GLB/VRM or glTF JSON without network access and checks declared geometry, skinning and VRM expression references. Exit 0 means this limited structural check passed, 1 means a detected defect or missing required binding, and 2 means the file could not be inspected. It does not decode vertex/weight data, fetch external buffers or certify likeness, visual age, topology quality, pronunciation, license permission or rendered deformation. A mapped channel can still move zero vertices. Run the target renderer and, when available, the Khronos glTF Validator before declaring the asset usable. For non-VRM facial rigs, export the runtime's morph/bone mapping and inspect it separately rather than renaming channels to force this check green.

Hand the model, expression/viseme map, neutral pose, scale, framing, material setup and license manifest to `joyally-avatar` when available for a speaking presenter. It owns speech-driven performance and reusable presenter layers; `joyally-video` remains the full-video owner. Without that Skill, the video workflow still owns the integration. `joyally-voice` supplies final dry speech and timed phonemes/words; audio loudness alone is not a phoneme aligner. Build a representative performance with closures, vowels, pauses, blink, gaze and restrained gestures. Check lip synchronization, silence closure, teeth/eye intersections and identity from more than one angle. For offline video, animation must support deterministic seek or a baked clip; live spring simulation needs a reproducible reset/pre-roll.

## Delivery and evidence

Deliver the source/model, textures, body and facial binding map, neutral and expression renders, short rendered performance when requested, actual task/provider versions and source/license manifest. Mark each stage separately: reference approved, mesh produced, body rig verified, facial rig verified, speech alignment reviewed, performance accepted. An official sample may test a pipeline, but is not the user's original finished character; retain its attribution and identify derivative changes.

## Sources and adaptation

Reviewed 2026-11-29. This workflow is independently written; no upstream scripts or full Skill text are vendored. These sources are evidence of particular capabilities, not a ranking or a proof of this host's output quality.

- [Meshy official `meshy-image-prompt`](https://github.com/meshy-dev/meshy-cookbook/blob/7c4b5118818edd3b104db0516db983d9615487ab/skills/meshy-image-prompt/SKILL.md), MIT: primary source for rig-ready image framing and the image → mesh → body-rig stages; its included live-run records support that limited route, not facial lip-sync.
- [VRoid/VRM Blender cleanup](https://github.com/miramocha/blender-skills-and-rules/blob/01ec4143fd62985fd7c9bef2119d2fdf2f1226e1/skills/vroid-vrm-blender-cleanup/SKILL.md): bone/material/shape-key preservation and topology-order considerations. Community workflow, not independently executed here; its Blender MCP and optional Beyond Expressions requirements are not bundled capabilities.
- [Three.js animation Skill](https://github.com/CloudAI-X/threejs-skills/blob/0e181866f095b5f06d005133876e926515390d95/skills/threejs-animation/SKILL.md): bone, morph-target and animation-clip separation. Implementation must match the project's installed Three.js version.
- [VRoid expression export](https://vroid.pixiv.help/hc/en-us/articles/4408150140825-How-to-use-the-Expression-Editor) and [three-vrm expression manager](https://pixiv.github.io/three-vrm/docs/classes/three-vrm.VRMExpressionManager.html): official expression interfaces.
- [VRoid sample conditions](https://vroid.pixiv.help/hc/en-us/articles/4402394424089-VRoidPreset-A-Z): model rights are separate from application/library licensing; the named presets are not CC0.
