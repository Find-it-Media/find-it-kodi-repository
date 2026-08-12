<p align="center">
  <img src="repository.findit/icon.png" width="128" alt="Find It logo">
</p>

<h1 align="center">Find It for Kodi</h1>

<p align="center"><strong>One small install. The video add-on, cinematic skin, and future updates arrive directly inside Kodi.</strong></p>

<p align="center">
  <a href="https://github.com/Find-it-Media/find-it-kodi-repository/raw/refs/heads/main/repository.findit/repository.findit-1.0.1.zip"><strong>Download the Find It Repository</strong></a>
  ·
  <a href="https://github.com/Find-it-Media/find-it-kodi-video-plugin">Video add-on</a>
  ·
  <a href="https://github.com/Find-it-Media/find-it-kodi-skin">Skin</a>
</p>

![Find It home experience](docs/screenshots/home.png)

## Install in Kodi

1. Download [`repository.findit-1.0.1.zip`](https://github.com/Find-it-Media/find-it-kodi-repository/raw/refs/heads/main/repository.findit/repository.findit-1.0.1.zip). Do not extract it.
2. In Kodi, open **Settings → System → Add-ons** and enable **Unknown sources**.
3. Open **Add-ons → Install from zip file** and select the downloaded ZIP.
4. Choose **Install from repository → Find It Repository**.
5. Install **Find It** from **Video add-ons** and, optionally, the matching skin from **Look and feel → Skin**.

That is the only bootstrap download you need. Kodi will check this repository for compatible new versions afterward.

## Included today

| Component | Channel | What it adds |
| --- | --- | --- |
| [Find It video add-on](https://github.com/Find-it-Media/find-it-kodi-video-plugin) | Stable `1.2.2` | Multi-manifest discovery, search, direct authorised playback, Trakt progress, and library export |
| [Find It skin](https://github.com/Find-it-Media/find-it-kodi-skin) | Preview `0.2.1` | A black, cinematic, remote-first interface with artwork walls and dedicated media views |
| Find It Repository | Stable `1.0.1` | Update discovery and installation inside Kodi |

## Trust and transparency

- The repository index, packages, checksums, and build tool are visible in this repository.
- `SHA256SUMS` records the exact package digest for manual verification.
- GitHub Actions verifies that every indexed package matches its add-on ID and version.
- The repository is served over HTTPS. Kodi's repository protocol uses `addons.xml.md5` to detect index changes.

Find It does not provide media. Configure only manifests and streams that you are authorised to access. It is independent community software and is not affiliated with Kodi, Netflix, Stremio, or Trakt.

## For maintainers

```bash
python3 tools/build_repository.py
python3 -m unittest discover -s tests -v
```

The generator creates a deterministic bootstrap ZIP, the Kodi index, its checksum, and package SHA-256 manifest. Release procedure and repository layout are documented in [`docs/MAINTAINING.md`](docs/MAINTAINING.md).

## Licence

Repository tooling and metadata are MIT licensed. Distributed add-ons retain their own licences and attribution.
