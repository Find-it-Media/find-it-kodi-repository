<p align="center">
  <img src="repository.findit/icon.png" width="128" alt="Find It logo">
</p>

<h1 align="center">Find It for Kodi</h1>

<p align="center"><strong>One small install. Find It, its cinematic skin, playback tools, and future updates arrive directly inside Kodi.</strong></p>

<p align="center">
  <a href="https://github.com/Find-it-Media/find-it-kodi-repository/raw/refs/heads/main/repository.findit/repository.findit-1.1.1.zip"><strong>Download the Find It Repository</strong></a>
  ·
  <a href="https://github.com/Find-it-Media/find-it-kodi-video-plugin">Video add-on</a>
  ·
  <a href="https://github.com/Find-it-Media/find-it-kodi-skin">Skin</a>
</p>

![Find It home experience](docs/screenshots/home.png)

## Install in Kodi

1. Download [`repository.findit-1.1.1.zip`](https://github.com/Find-it-Media/find-it-kodi-repository/raw/refs/heads/main/repository.findit/repository.findit-1.1.1.zip). Do not extract it.
2. In Kodi, open **Settings → System → Add-ons** and enable **Unknown sources**.
3. Open **Add-ons → Install from zip file** and select the downloaded ZIP.
4. Choose **Install from repository → Find It Repository**.
5. Install **Find It** from **Video add-ons** and, optionally, the matching skin from **Look and feel → Skin**.

That is the only bootstrap download you need. Kodi will check this repository for compatible new versions afterward.

## Included today

| Component | Channel | What it adds |
| --- | --- | --- |
| [Find It video add-on](https://github.com/Find-it-Media/find-it-kodi-video-plugin) | Stable `1.3.1` | Multi-manifest discovery, direct authorised playback, library export, enrichment, and a curated integrations hub |
| [Find It skin](https://github.com/Find-it-Media/find-it-kodi-skin) | Preview `0.3.1` | A black, cinematic interface with artwork walls, accessibility modes, media views, and first-class Live TV |
| Find It Repository | Stable `1.1.1` | Kodi 21 update discovery, integrity metadata, and upstream integration auditing |
| [TVTunes](https://github.com/latts9923/service.tvtunes) | Upstream `2.1.5` | Optional theme audio and video while browsing a compatible local Kodi library |
| [TheIntroDB](https://github.com/TheIntroDB/kodi-addon) | Upstream `1.8.0` | Optional skip controls for intros, recaps, credits, and previews during compatible playback |

## Recommended integrations

Find It now exposes an **Integrations** screen and the skin has a dedicated
**Live TV** destination. The recommended set is deliberately small:

- **IPTV Simple Client** (`pvr.iptvsimple`) comes from Kodi's official,
  platform-specific repository and adds M3U/XMLTV Live TV. Find It never
  replaces or repackages its native binaries.
- **Trakt** (`script.trakt`) comes from Kodi's official repository and is the
  recommended scrobbler. Find It's local resume data remains available for its
  Continue Watching shelves; the old built-in Trakt client is retained only as
  an opt-in compatibility path.
- **TVTunes** (`service.tvtunes`) is mirrored byte-for-byte from Latts' Omega
  repository because it is not in Kodi's official feed. Its package, original
  GPL-2.0 licence, provider identity, artwork, and source link are unchanged.
- **TheIntroDB** (`plugin.video.tidb`) is mirrored byte-for-byte from its own
  Kodi repository. It requires TMDb or IMDb IDs from the playing item. Its
  upstream settings enable anonymous usage reporting by default; users can
  disable that option before playback lookups if they prefer.

The versioned [`integration-catalog.json`](integration-catalog.json) records
origin and tested Kodi/version data. A weekly audit detects upstream changes;
maintainers can verify or refresh the catalogue with:

```bash
python3 tools/refresh_integrations.py --check-upstream
python3 tools/refresh_integrations.py --refresh
```

## Trust and transparency

- The repository index, packages, integration provenance, checksums, and build tool are visible in this repository.
- `SHA256SUMS` records the exact package digest for manual verification.
- GitHub Actions verifies that every indexed package matches its add-on ID and version.
- The repository is served over HTTPS. Kodi's repository protocol uses `addons.xml.md5` to detect index changes.

Find It does not provide media. Configure only manifests and streams that you are authorised to access. It is independent community software and is not affiliated with Kodi, Netflix, Stremio, or Trakt.

The supported release target is Kodi 21 (Omega). The repository declares that
minimum explicitly so Kodi does not offer the suite on an untested runtime.

## For maintainers

```bash
python3 tools/build_repository.py
python3 -m unittest discover -s tests -v
```

The generator creates a deterministic bootstrap ZIP, the Kodi index, its checksum, and package SHA-256 manifest. Release procedure and repository layout are documented in [`docs/MAINTAINING.md`](docs/MAINTAINING.md).

## Licence

Repository tooling and metadata are MIT licensed. Distributed add-ons retain their own licences and attribution.
