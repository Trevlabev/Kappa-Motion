# Acceptance evidence — 0.1.0
2026-12-09

Environment: headless Chromium at 1440×1000 and 390×844, Playwright Python, software 3D fallback (WebGL disabled by environment policy). HTML was loaded with Playwright set_content because file:// navigation was blocked by the test environment. No external dependency or network load needed. This does not establish native file:// execution on every browser.

Passed: startup and default six-card scene; motion state mathematics and playback; adding motion; undo/redo; Quick Director action parsing; project download and reopen; blank scene; generated GLB 2.0 icosphere + PNG import; PNG-to-card conversion; arrangement; 960×540 PNG export; 1280×720 VP9 WebM browser export; FFmpeg full decode of recorded WebM without errors; mobile tab navigation/no horizontal overflow; no JavaScript page errors in smoke test. Example clip was recorded in the editor and converted to 1280×720 H.264 MP4 with FFmpeg; measured duration 5.966667 s. Screenshots visually inspected at desktop size.

Not verified: hardware WebGL branch, actual Apple Safari/iOS, high-complexity studio GLBs, full SVG/glTF feature parity, exact frame-rate export, external editor imports, accessibility audit beyond responsive layout/focus/labels, real physical constraints and clipping prevention. Software projection is painter-sorted, not a per-pixel depth buffer. Live deployment remains unverified. The tested editor has now been committed to the canonical repository.

Run from package directory: `python tests/smoke_test.py` (requires Playwright Python, Chromium at /usr/bin/chromium, Pillow, trimesh; generates fixtures in /tmp; writes screenshots in package directory). `ffmpeg -v error -i /tmp/kappa-output.webm -f null -` verifies decoding. All app functions themselves are dependency-free.
## Canonical migration re-test — 2026-12-09
The local HTML Git blob is `1cccb756aaf4b0faafaf7677bd01c98645434955`, identical to the website and canonical repository copies. Re-ran `python tests/smoke_test.py` successfully with zero page errors, followed by full FFmpeg decoding of the exported WebM. Separate original studio asset tests (5/5) were previously recorded in the private asset pack; no proprietary assets are committed here.

