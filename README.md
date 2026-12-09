# Kappa Motion Studio 0.1.0 — working prototype
GreenKappa Labs • 2026-12-09 • canonical software repository; public deployment unverified

## Start here
Open `index.html` in desktop Chrome or Edge. No installation, dependencies, API key, account, or network requests are needed. On devices that do not execute local HTML (including some iOS file viewers), serve the directory with a local/static HTTP server or host it on a private approved static website. From this directory on a computer with Python: `python -m http.server 8000` and visit `http://localhost:8000`. The server is optional on desktop. Keep original asset files and save your editable project frequently; there is no persistent autosave in this release.

1. Play the default deck scene. Scrub the timeline to see the motions.
2. Use New for a blank scene or choose a ready-made scene on the left. Existing projects can be restored with Undo.
3. Import PNG/JPEG/WebP/SVG/GLB. Select objects via checkboxes or names. Imported images appear as textured spatial planes. Select images and choose Make 3D card to create a rounded, thick card with the same image on both faces, fitted without stretching. Arrange selected objects in a row, stack, circle, or grid.
4. Choose a motion. It is applied at the current playback position. Click its timeline block to edit duration, start, intensity/direction, stagger, axis and easing. Combine behaviors by adding multiple motions. Drag selected objects to move them; drag the background to orbit the camera; scroll to zoom. Object placement controls are in Assets.
5. Quick Director supports motion keywords and `then`/`while`, plus camera orbit/push in/pull back. Example: `Fan then flip while orbiting the camera`. Select objects first. This is a deterministic, local parser, not an LLM. Complex instructions are not understood reliably; unrecognized words are ignored.
6. Save project downloads a self-contained `.kappamotion` JSON file including imported assets. Open loads a saved file. Use Export to save the current PNG or record a browser-native video (normally WebM; MP4 only if the browser supports it). Keep the browser tab visible during recording. Transparent stills are supported; transparent video is not certified.
7. On small screens use the Stage, Assets and Motion navigation buttons. Touch layout is verified in browser emulation, not on physical iOS hardware.

## Repository contents
- `index.html`: complete dependency-free editor.
- `tests/smoke_test.py`: browser acceptance test using generated, non-proprietary assets.
- `QA.md`: verification and known limitations.
- `docs/PUBLISHING.md`: one-way website publication process.
- `scripts/sync_website.py`: release snapshot copier (dry-run by default).

## Scope and boundaries
This is the interactive foundation, not the full product roadmap. It has 24 composable motion presets, six primitive object types, four example recipes, camera motion, project serialization and video/still export. It uses perspective-projected 3D mesh geometry with a WebGL depth-buffer renderer when available; an automatic Canvas 2D software projection/painter-sort fallback is used otherwise. Fallback can exhibit texture seams, imperfect depth sorting or intersections; arbitrary collision constraints are not implemented. Actual card shuffling is stylized choreography, not a physics simulation. Hinge and twist are rigid transforms; dissolve is an opacity fade; no topology morphing or mesh rigging yet. Loop repeats playback, but does not guarantee seamless motion. Distinct front/back card artwork, direct PSD layer import, editable vector paths, audio synchronization, physics and AI interpretation remain future features. GLB support is a static uncompressed triangle subset (node transforms, embedded base-color textures/factors). Imported GLB model acts as one selectable object; no individual mesh editing, skeletal animation, Draco, external textures, PBR material parity, or full glTF conformance. SVG is rasterized as a textured plane; no stroke or path editing. Export uses real-time MediaRecorder, so exact frame cadence/duration can vary. The prototype has no automatic recovery, cloud account, storage, or access integration. Source assets are never modified.

## Continuity
Existing Kappa Motion — Studio Production Library, including INKLITH Motion Engine v0.3 and GKL Motion Studio v0.2, was located in Google Drive. The rebuild documentation describes a Python/OpenCV/NumPy/FFmpeg and trimesh-based production workflow. This interactive editor is additive, not a migration or replacement. No source archive or prior animation was modified; no original proprietary assets were embedded in the default recipes. Existing Drive source folder: https://drive.google.com/drive/folders/1_jmLo-dMnBxAcvZjG71I8cpP54tNhTVo .

## Canonical repository and publication
All future editor development belongs in this repository (`main`). The website path `Trevlabev/GreenKappa-Labs:tools/kappa-motion/index.html` is a downstream release snapshot, initially identical to the canonical editor (Git blob `1cccb756aaf4b0faafaf7677bd01c98645434955`). Do not develop the mirror independently. The original Drive production archives remain private and unchanged. See `docs/PUBLISHING.md` for publishing and rollback. Package-only examples, screenshots and private fixture packs remain in their original release archives.



## v0.2 candidate
See [release notes and QA](docs/V0.2-RELEASE.md). Import an original INKLITH ZIP, select a component group, and choose Group pivot for shared motion or choose an individual layer. For GLB models, select the unsplit object and choose Split GLB meshes. Recover is local browser recovery, not cloud storage. The stable website snapshot remains v0.1 until acceptance checks are complete.
