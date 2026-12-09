# Publishing and ownership

Canonical software source: https://github.com/Trevlabev/Kappa-Motion (main).
Public entry point: https://greenkappalabs.art/tools/kappa-motion/ (deployment unverified).
Website repository: https://github.com/Trevlabev/GreenKappa-Labs.

The website serves a downstream HTML snapshot, not a second development branch.
Develop and test in Kappa-Motion, then copy only a verified committed release
to the website via a release PR. Do not modify the website snapshot directly.
The existing curated Cloudflare Pages build already includes tools/**/*.html.

## Release procedure

1. Run the browser smoke test and FFmpeg decode in the canonical checkout.
2. Commit the accepted editor on main; record the full commit SHA.
3. From the canonical checkout, with a clean website checkout on a release branch:
   `python scripts/sync_website.py ../GreenKappa-Labs --ref COMMIT_SHA`
4. Inspect reported source/destination blob hashes; repeat with `--apply`.
5. In the website checkout, review the diff, commit the snapshot, open a PR,
   and merge only after checks pass. No token, auto-push, or cross-repo secret is needed.
6. Confirm the website build and deployment separately; fetch the actual public
   HTML, compare it to the intended release (allow for documented edge transforms),
   then exercise startup, playback and mobile behavior.

## Rollback

Revert the website snapshot commit (or synchronize a previously tested canonical
commit) through the same PR and deployment process. Keep the canonical history.
No domain, DNS, provider, existing navigation, or private asset changes are necessary.

## Initial baseline

- Editor blob: 1cccb756aaf4b0faafaf7677bd01c98645434955
- Canonical initial commit: dff252df1e5ad7bbb575fd0c6136eb5de121c62e
- Website release commit: acb6c0b0dd3fea33d68f58a9dde50219473cf3b4
- No live deployment certification; Cloudflare account is not connected.
- No automatic cross-repo publishing is configured.
- Original art, source archives and private test projects remain in Drive/private release packages.
