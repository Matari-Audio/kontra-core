# Third-Party Licenses and Attributions

First-party code in Matari Audio KONTRA Core is licensed under the Apache
License, Version 2.0 (see `LICENSE` and `NOTICE`). Third-party dependencies
retain their original licenses.

## Audio & UI Frameworks

- **MOOSE** (`https://github.com/Matari-Audio/moose`):
  Licensed under `LicenseRef-TruceLicense-1.0` (including §§2.2–2.3 notice and
  attribution obligations). The complete license and notice files are bundled
  unchanged under `licenses/MOOSE/`.
- **MORF 2** (`https://github.com/Matari-Audio/MORF`, branch `v2`):
  License and copyright notice are bundled under `licenses/MORF/LICENSE`.

## Typography

- **Noto Sans** (`assets/NotoSans.ttf`):
  Licensed under the SIL Open Font License 1.1 (`assets/OFL.txt`).

## MPL-2.0 Covered Source (Symphonia)

KONTRA Core uses Symphonia audio decoding crates licensed under the Mozilla
Public License 2.0 (MPL-2.0, §§3.1–3.2):

- `vendor/symphonia-format-riff` — Symphonia 0.5.5 RIFF/WAV crate with local
  fixes documented in `vendor/symphonia-format-riff/PATCHES.md` and full
  license text in `vendor/symphonia-format-riff/LICENSE-MPL-2.0`.
- `vendor/symphonia-bundle-flac` — Symphonia 0.5.5 FLAC crate with local
  decoder boundary fixes documented in
  `vendor/symphonia-bundle-flac/PATCHES.md` and full license text in
  `vendor/symphonia-bundle-flac/LICENSE-MPL-2.0`.
- Other Symphonia crates (such as `symphonia-core`, `symphonia-codec-pcm`,
  `symphonia-bundle-mp3`, `symphonia-bundle-ogg`, and `symphonia-metadata`)
  are used unmodified from crates.io.

Binary distributions must include the notice bundle and MPL-2.0 covered-source
archives. Regenerate them from a locked checkout with:

```sh
cargo install --locked --version 0.9.2 --features cli cargo-about
python3 tools/licenses.py --self-test
python3 tools/licenses.py --output license-bundle
```
