# Reference-to-model likeness

Use when converting an approved character drawing into an actual 3D asset, or repairing a model the user says does not resemble the design. Keep the approved reference unchanged. A technically valid mesh can still be the wrong character.

## Select a viable construction method

Before modifying a stock model, render its neutral head and silhouette beside the reference. Check jaw and cheek structure, eye placement and eyelids, forehead, nose/mouth placement, hair parting and overall volume. Reusing topology is reasonable when it can be reshaped; retaining a different character's face and relying on recoloring, accessories or clothing to establish identity is not.

For a close-up hero character, generic ellipsoids, flat eye decals, repeated hair ribbons and lofted clothing are blockout tools. They do not constitute a finished anime character. A new procedural blockout that is visibly crude is not an improvement merely because it no longer uses a sample.

Choose a method that can resolve the actual missing forms:

- Compatible editable base: reshape landmarks and volumes, then replace the incompatible groom and garment construction. Inspect what remains identifiable from the source character.
- Reference-driven sculpt/modeling: establish connected facial volumes, eye sockets and lids, separate eyes and mouth interior, then deformation loops. Brushes or an available modeling bridge must actually be usable; running arbitrary Python does not establish sculpting capability.
- Available image-to-3D service/model: verify current access, suitable input, output geometry and terms before submitting. Treat generated mesh as an unrigged candidate; retopology, eye/mouth separation and facial bindings remain separate work.

If none can reproduce the design with the available execution tools, report that capability gap and the concrete missing input/access. Do not compensate by promising that another prompt, more modifiers or a newly installed Skill will fix the likeness.

## Extract identity before building details

Record the approved asset and a short, project-specific list of observable traits. Do not embed a particular character's age or wardrobe in this shared Skill.

| Region | Compare |
| --- | --- |
| Head | Width/height, cheek fullness, jaw taper, chin length, head-to-shoulder relationship |
| Eyes | Centers and spacing, upper/lower lid contours, iris exposure, pupil direction, lash weight |
| Expression | Brow angle, nose prominence, mouth height/width, neutral resting expression |
| Hair | Parting, forehead exposure, fringe flow, side silhouette, crown volume, tip lengths |
| Clothing | Collar height, shoulder construction, layers, folds, thickness and recognizable details |
| Rendering | Intended anime/toon versus PBR treatment; skin/hair value relationships and line weight |

When measurements help, normalize landmarks by visible head width or eye-line height; record the view and uncertainty. Perspective illustrations are not orthographic engineering drawings. Do not invent a universal similarity percentage or certify appeal from landmark error alone.

## Compare like with like

1. Produce a front and three-quarter head/shoulder study from the actual mesh; use profile/back to reveal depth, scalp gaps and hidden intersections. Match head size and eye line to the reference for comparison, without stretching either image to disguise proportion errors.
2. Inspect both neutral-lit geometry and the intended stylized material treatment. A flattering light or frontal camera must not hide faceted cheeks, protruding eyes, flat hair cards, a missing skull volume or garment intersections.
3. Name the strongest visible mismatch and its owning layer. Fix shape before shader, and shader before lighting. Do not spend time on zippers or emblems while face, eyes or hair silhouette fail.
4. State an agent judgment with specific observations and distinguish it from user acceptance. If the project requires short-sample approval, present this study at that checkpoint; do not invent a new approval requirement for unrelated asset work.

Opening a reference once is not a comparison. Keep the reference and current model views available together during review. Never use the reference itself as the model's preview, nor present a textured plane or talking-photo result as editable 3D.

## Repair the failed layer

- **Face:** apparent cuteness is a relationship between proportions and expression. Oversizing disconnected eyes or shortening a random axis does not reconstruct an approved face. Inspect sockets, eyelid thickness, cheek transitions and nose/chin profile together.
- **Hair:** plan crown, part, fringe and side/back flow before individual clumps. Vary width and tip length deliberately; establish continuous scalp coverage and thin, curved strands. Do not repeatedly crop long pigtails and call the remaining topology a bob when its attachment and silhouette still show pigtails.
- **Clothes:** fit nested surfaces to the body and pose; sleeves and shoulders must connect plausibly. Removing skin hidden inside a closed garment is valid cleanup after the fit is correct. Inflating a shell until it covers intersections is not garment construction.
- **Materials:** preserve or deliberately replace the anime shader. A PBR fallback can erase painted features or turn a character into a grey plastic doll. Verify alpha, normals and color space before diagnosing the underlying shape; export custom shader graphs only through an actually tested bake or compatible runtime.

After a focused correction, rerender the same views and compare. If the same structural mismatch remains, change the construction method or report the capability gap instead of adding detail indefinitely. Do not silently reset the baseline to the latest unsuccessful render.

## Preserve review state across stages

Keep separate states for reference approval, model likeness, topology/deformation, export readback and spoken performance. Passing one cannot imply another.

A user-rejected model stays rejected. Freeze its source, preview and reason for diagnosis; start a new candidate version for a rebuild. Generators and reruns must not overwrite the rejection with `pending` or `ready`. Avatar/video consumers must decline rejected assets. An agent-rejected study also stays outside the production timeline.

Useful handoff facts: approved reference, actual model views, observed matches/mismatches, status and limitations, editable source, source-model provenance if any, and the next unresolved production stage. Avoid a long checklist in the user-facing reply; show the decisive comparison and result.

## Decision examples

- A stock model has the requested hair color but a different face and twin-tail roots: reject it as an identity match before rigging; retain it only as a clearly labeled pipeline probe.
- A new mesh loads, rotates and has named vowel keys, but its eyes protrude and hair is a set of thick identical strips: likeness fails; do not render a speaking demo to imply completion.
- The source model looks correct but GLB loses custom eye/hair shading: keep the source approved, mark export unresolved and repair material compatibility.
- A head study resembles the design but has no facial topology or bindings: report a successful likeness study only; finish and verify the speaking rig before handing it to the avatar workflow.
