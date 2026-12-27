# Matari Audio KONTRA Core

Zero-DRM, open-source, real-time audio sampler engine and plugin framework
licensed under the **Apache License 2.0**.

## Highlights

- **Open Sampler Formats:** Native `.kontra` (v2), SFZ (`.sfz`), DecentSampler
  (`.dspreset`), SoundFont 2 (`.sf2`), and Hydrogen drumkits (`.xml`).
- **Real-Time Audio Engine:** Allocation-free audio thread, disk streaming
  (`kontra-stream`), SIMD DSP effects (`kontra-dsp-*`), polyphonic voice
  scheduler (`kontra-engine`), and sandboxed Lua scripting (`kontra-lua`).
- **Plugin Targets:** CLAP, VST3, AU (macOS), and standalone desktop host
  powered by [MOOSE](https://github.com/Matari-Audio/moose) and
  [MORF 2](https://github.com/Matari-Audio/MORF).
- **Pluggable Extension Architecture:** External crates can extend KONTRA Core
  without modifying the engine through explicit trait registries:
  - `FormatRegistry` — register additional instrument format loaders
  - `SampleCodecRegistry` — register custom audio/sample decoders
  - `LibraryDiscoveryProvider` — register external library discovery sources
  - `FaceRendererRegistry` — register custom instrument UI face renderers

## Workspace Layout

- `crates/base/` — parameter laws (`law`), proc-macros (`macros`), sample-accurate time (`time`)
- `crates/model/` — IR, events, parameters, host/UI protocol, UI model
- `crates/dsp/` — core math, delay, drive, dynamics, filter, reverb, spatial, effect registry
- `crates/engine/` — voice, stream, effects, racks, behaviour, ledger, plan, prepare, VM, trace
- `crates/format/` — `common`, `native` (`.kontra` v2), `sfz`, `decentsampler`, `sf2`, `hydrogen`
- `crates/script/lua/` — real-time-safe Lua scripting runtime
- `crates/app/` — `host`, `face`, `library`, `align`, `ui-model`/`ui-pictures`/`ui-view`/`ui`
- `plugin/` — `kontra-plugin` (CLAP, VST3, AU, standalone)
- `vendor/` — patched MPL-2.0 Symphonia RIFF & FLAC crates

## Building & Testing

```sh
# Type-check the full open-core workspace
cargo check --workspace

# Run zero-DRM core mode integration tests (.kontra v2, SFZ, DecentSampler, audio)
cargo test -p kontra-host --test core_mode

# Build the release plugin (CLAP + VST3 + Matari Audio open-source edition)
cargo build -p kontra-plugin --release

# Verify license & MPL covered-source bundler self-test
python3 tools/licenses.py --self-test
```

## Licensing & Attribution

- First-party code is licensed under [Apache-2.0](LICENSE) (see also [NOTICE](NOTICE)).
- Third-party framework, font, and MPL-2.0 covered-source obligations are
  documented in [THIRD_PARTY.md](THIRD_PARTY.md).
