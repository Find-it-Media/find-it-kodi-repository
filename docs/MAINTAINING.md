# Maintaining the Find It Kodi repository

## Third-party integrations

`integration-catalog.json` is the authority for optional third-party add-ons.
Kodi-official add-ons remain in Kodi's platform-aware repository and are never
copied here. `service.tvtunes` and `plugin.video.tidb` are approved mirrors: the
updater reads their upstream indexes, validates each ZIP's add-on ID/version,
preserves immutable version hashes, and republishes the exact upstream bytes.
TheIntroDB's analytics default and source/licence links must be reviewed and
documented with every update.

Before every Find It repository release, run:

```bash
python3 tools/refresh_integrations.py --check-upstream
```

When it reports a new approved version, review upstream changes and then run
`python3 tools/refresh_integrations.py --refresh`. Inspect the resulting
package identity, source/licence metadata, catalogue diff, and checksums before
commit. The weekly workflow is detection-only and never changes published
packages by itself.

The public repository is a release channel, not the development source for the products it carries. Build and validate each product in its own repository first, publish its GitHub release, and only then copy the exact validated ZIP here.

## Add a release

1. Build and test the product in its source repository.
2. Publish that exact ZIP as an immutable GitHub release asset.
3. Download the published asset and run the promotion tool, for example:

   ```bash
   python3 tools/promote_release.py \
     --plugin-zip /path/to/plugin.video.findit-1.2.3.zip \
     --plugin-changelog /path/to/changelog-1.2.3.txt
   ```

   `--skin-zip` and `--skin-changelog` promote the skin in the same run.
4. Run `python3 -m unittest discover -s tests -v`.
5. Review `release-matrix.json`, `addons.xml`, `addons.xml.md5`, and
   `SHA256SUMS` before publishing.

The promotion tool validates package identity and version, copies the exact ZIP
bytes, extracts the package artwork, refreshes the feed, and records the digest
in `release-history.json`. Reusing a recorded version with different bytes is a
hard failure.

The generator deliberately expects one ZIP per add-on directory. This keeps the public feed small and prevents an old build from being indexed by mistake.

## Hosted layout

Kodi reads `addons.xml` and `addons.xml.md5` from the repository root. It then resolves each package at `<addon-id>/<addon-id>-<version>.zip`. The bootstrap add-on points at the raw `main` branch so a merged repository update becomes visible without moving endpoints.

The bootstrap repository ZIP is deterministic: files are ordered, timestamps are fixed, and permissions are normalised. Product ZIPs are copied byte-for-byte from their public GitHub releases.

## Rollback and superseded packages

Never overwrite a published version. To recover from a bad release, fix the
product, increment its version, publish a new immutable asset, and promote that
new version. The feed keeps only the current ZIP to remain small; Git history,
GitHub Releases, and `release-history.json` preserve the superseded package's
identity and digest. Rolling back the repository branch is reserved for a
broken feed itself and must not point Kodi at bytes that disagree with an
already recorded version.
