# v0.2.3

- `check_repo.py` version guard now also covers the README
  verification-status headings (English and Chinese), so the
  documented version cannot drift from `marketplace.json`.
- Release automation: pushing `docs/RELEASE_NOTES_vX.Y.Z.md` to
  `main` now creates the tag and Release automatically
  (`.github/workflows/auto-release.yml`), failing closed when the
  notes version does not match `marketplace.json`.

Verified locally before release: CI replica fully green
(factory-screen DOM 63/63, cold-chain 12/12, iotdashboard mock
24/24) plus negative tests confirming the guard rejects version
drift. Cold-chain rule remains 2-6°C.
