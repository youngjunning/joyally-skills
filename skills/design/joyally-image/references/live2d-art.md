# Identity-preserving Live2D artwork

This branch produces layered art for the approved character. `joyally-avatar` owns Cubism binding, runtime export and voiced performance. A PSD, a saved editor project and a working presenter are separate deliverables.

## Lock appearance before separating layers

1. Identify the approved source and its review state. Record source hash, canvas, crop rectangle if any, and intended neutral expression in the project. A user-rejected rebuild stays rejected; use the last approved source rather than promoting the latest candidate to the baseline.
2. Keep one coordinate system for face, eyes, fringe, accessories and clothing. Use exact crop/mask operations for existing pixels. Store trimmed-layer offsets relative to the shared canvas. Independently resizing each feature and assembling by eye changes the character even when every layer looks plausible alone.
3. Recompose the neutral pose at the source scale. Compare eye centers and spacing, cheek/chin silhouette, fringe overlap, mouth placement and collar against the approved art. A pixel comparison can verify unchanged regions when exact preservation is intended; it cannot certify appeal or the quality of newly painted regions.
4. If the neutral composite drifts, repair the responsible layer before binding. Keep reference approval, new-art review and deformation review separate. Returning to the original face repairs the baseline; it does not automatically approve newly generated expressions.

## Paint only what the action needs

Use the image-edit route for missing eyelids, mouth interiors and regions exposed by the planned movement. Attach the approved image, specify the editable region and preserve the surrounding identity. When the provider returns a whole-frame variation, use only the reviewed local material and explicitly map its coordinates back to the original canvas; do not silently replace the base portrait. Inspect seams at native size and at the final presenter size.

Separate the eyes, mouth parts and other required moving surfaces according to the requested actions. Keep enough overlap for deformation. A full portrait plus a few expression patches is a limited front-facing prototype, not complete head-turn artwork. Preserve that limitation in the handoff; movement that exposes unpainted areas requires more artwork.

For a patch prototype, check occlusion: the original eye or mouth must not remain visible underneath the replacement. Two open/closed patches crossfading can create double lips and ghost eyes at intermediate values. Such a switch may be a prototype, but smooth speaking requires clean intermediate forms verified by the avatar workflow.

## Prove PSD compatibility early

Prefer a maintained layered-image exporter available in the environment. If custom PSD packaging is necessary, first import a minimal base-plus-expression file in the actual target Editor and save/reopen its editable project. Only then expand the layer set. A PNG preview or a successful Pillow/PSD-library read does not establish Cubism import compatibility.

Verify shared canvas, layer offsets, alpha, visibility and drawing order, channel/compression metadata, and the merged neutral composite. Recheck pixel/color differences after packaging; a color-space conversion in the packaging library can change otherwise untouched art.

**Observed compatibility case, not a PSD-wide rule:** a custom RGB/RLE PSD with an empty Image Resources block failed in Cubism Editor 5.3.05 FREE with `error signature @ 0x00000026`. Adding a standard `8BIM` ResolutionInfo resource (ID 1005) enabled import in that setup. Use this as a diagnostic candidate only when the file structure and error match; verify by importing and saving in the target version. It is not evidence that every PSD needs this workaround or that the resulting model is bound.

## Handoff and repair examples

Return the approved source reference, shared-canvas/offset information, layered file, neutral recomposite, local expression previews, actual import result and supported motion limits. Keep private references and case logs in the project, not in this shared Skill.

- Individually generated eyes and fringe look attractive but change the face when combined: restore approved coordinates and repair only the drifting parts; do not proceed to rigging.
- The neutral composite exactly matches the source, but closed-eye patches are new: neutral preservation passes; expression review remains open.
- A four-layer PSD imports and saves: artwork import passes; eye/mouth binding, runtime export and voiced performance remain with `joyally-avatar`.
