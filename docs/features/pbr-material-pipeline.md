# PBR material pipeline

**Branch:** `graphics/pbr-material-pipeline`  
**Status:** Planned — no engine implementation is included in this brief.

## Player value

Create one consistent mobile-ready material and texture import workflow for track and kart assets.

## Scope

Define base-color, normal, roughness, metallic and ambient-occlusion handling; validate texture dimensions, mipmaps and supported Android compression; provide neutral fallbacks for missing or unsupported maps.

## Acceptance criteria

- [ ] A sample kart and track material render with the supported maps on the Android renderer.
- [ ] Missing optional maps use stable fallbacks instead of a broken material.
- [ ] Mipmaps, compression and texture-memory use are checked on device.

## Mobile and project guardrails

Do not enable shader features until the active Android GLES path is verified.

## First implementation pass

Start with one representative track, kart, character or menu flow as appropriate. Confirm the upstream source integration point and current Android renderer support before changing engine code. Add a reproducible test and record the device, graphics preset, frame time and memory use. Do not mark this feature complete until its acceptance criteria are met and Android behavior is verified.
