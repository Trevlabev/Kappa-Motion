# Kappa Motion Studio — working prototype
GreenKappa Labs • 2026-12-09 • canonical software repository; public deployment unverified

## Start here
Open `index.html` in desktop Chrome or Edge. No installation, dependencies, API key, account, or network requests are needed. On devices that do not execute local HTML (including some iOS file viewers), serve the directory with a local/static HTTP server or host it on a private approved static website. From this directory on a computer with Python: `python -m http.server 8000` and visit `http://localhost:8000`. The server is optional on desktop. Keep original asset files and save your editable project frequently; there is no persistent autosave in this release.

1. Play the default deck scene. Scrub the timeline to see the motions.
2. Use New for a blank scene or choose a ready-made scene on the left. Existing projects can be restored with Undo.
3. Import PNG/JPEG/WebP/SVG/GLB. Select objects via checkboxes or names. Imported images appear as textured spatial planes. Select images and choose Make 3D card to create a rounded, thick card with the same image on both faces, fitted without stretching. Arrange selected objects in a row, stack, circle, or grid.
4. Choose a motion. It is applied at the current playback position. Click its timeline block to edit duration, start, intensity/direction, stagger, axis and easing. Combine behaviors by adding multiple motions. Drag selected objects to move them; drag the background to orbit the camera; scroll to zoom. Object placement controls are in Assets.
5. Quick Director supports motion keywords and `then`/`while`, plus camera orbit/push in/pull back. Example: `Fan then flip while orbiting the camera`. Select objects first. This is a deterministic, local parser, not an LLM. Complex instructions are not understood reliably; unrecognized words are ignored.
6. Save project downloads a self-contained `.kappamotion` JSON file including imported assets. Open loads a saved file. Use Export to save the current PNG, record a video, or render an animated GIF. Select MP4 or WebM (Auto prefers MP4 where supported), long-edge size and frame rate. Keep the browser tab visible during video recording. Video is flattened against the scene background; GIF supports binary transparency and infinite looping or play once. If a download does not start automatically, click the resulting download link.
7. On small screens use the Stage, Assets and Motion navigation buttons. Touch layout is verified in browser emulation, not on physical iOS hardware.

## Repository contents
- `index.html`: complete dependency-free editor.
- `tests/smoke_test.py`: browser acceptance test using generated, non-proprietary assets.
- `QA.md`: verification and known limitations.
- `docs/PUBLISHING.md`: one-way website publication process.
- `scripts/sync_website.py`: release snapshot copier (dry-run by default).

## Scope and boundaries
This is the interactive foundation, not the full product roadmap. It has 24 composable motion presets, six primitive object types, four example recipes, camera motion, project serialization and video/still export. It uses perspective-projected 3D mesh geometry with a WebGL depth-buffer renderer when available; an automatic Canvas 2D software projection/painter-sort fallback is used otherwise. Fallback can exhibit texture seams, imperfect depth sorting or intersections; arbitrary collision constraints are not implemented. Actual card shuffling is stylized choreography, not a physics simulation. Hinge and twist are rigid transforms; dissolve is an opacity fade; no topology morphing or mesh rigging yet. Loop repeats playback, but does not guarantee seamless motion. Distinct front/back card artwork, direct PSD layer import, editable vector paths, audio synchronization, physics and AI interpretation remain future features. GLB support is a static uncompressed triangle subset (node transforms, embedded base-color textures/factors). Imported GLB model acts as one selectable object; no individual mesh editing, skeletal animation, Draco, external textures, PBR material parity, or full glTF conformance. SVG is rasterized as a textured plane; no stroke or path editing. Video export uses native MediaRecorder and a dedicated capture surface; exact video cadence/duration can still vary by renderer performance and browser. GIF uses fixed timeline sampling with a 256-color palette, 10/15/20 fps, 320/480/720 px long edge, an 80 MiB output limit and a 120 million pixel-frame render budget. GIF transparency is binary; colors and gradients are quantized. Neither video nor GIF adds audio. The prototype has no automatic recovery, cloud account, storage, or access integration. Source assets are never modified.

## Continuity
Existing Kappa Motion — Studio Production Library, including INKLITH Motion Engine v0.3 and GKL Motion Studio v0.2, was located in Google Drive. The rebuild documentation describes a Python/OpenCV/NumPy/FFmpeg and trimesh-based production workflow. This interactive editor is additive, not a migration or replacement. No source archive or prior animation was modified; no original proprietary assets were embedded in the default recipes. Existing Drive source folder: https://drive.google.com/drive/folders/1_jmLo-dMnBxAcvZjG71I8cpP54tNhTVo .

## Canonical repository and publication
All future editor development belongs in this repository (`main`). The website path `Trevlabev/GreenKappa-Labs:tools/kappa-motion/index.html` is a downstream release snapshot, initially identical to the canonical editor (baseline Git blob `1cccb756aaf4b0faafaf7677bd01c98645434955`). Release snapshots are synchronized after acceptance checks. Do not develop the mirror independently. The original Drive production archives remain private and unchanged. See `docs/PUBLISHING.md` for publishing and rollback. Package-only examples, screenshots and private fixture packs remain in their original release archives.

