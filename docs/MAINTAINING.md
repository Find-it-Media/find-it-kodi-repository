# Maintaining the Find It Kodi repository

The public repository is a release channel, not the development source for the products it carries. Build and validate each product in its own repository first, publish its GitHub release, and only then copy the exact validated ZIP here.

## Add a release

1. Remove the previous ZIP from the matching add-on directory.
2. Copy in the newly released, versioned ZIP.
3. Copy any asset paths referenced by that package's `addon.xml` into the same directory.
4. Add `changelog-<version>.txt`.
5. Run `python3 tools/build_repository.py`.
6. Run `python3 -m unittest discover -s tests -v`.
7. Review the generated `addons.xml`, `addons.xml.md5`, and `SHA256SUMS` before publishing.

The generator deliberately expects one ZIP per add-on directory. This keeps the public feed small and prevents an old build from being indexed by mistake.

## Hosted layout

Kodi reads `addons.xml` and `addons.xml.md5` from the repository root. It then resolves each package at `<addon-id>/<addon-id>-<version>.zip`. The bootstrap add-on points at the raw `main` branch so a merged repository update becomes visible without moving endpoints.

The bootstrap repository ZIP is deterministic: files are ordered, timestamps are fixed, and permissions are normalised. Product ZIPs are copied byte-for-byte from their public GitHub releases.
