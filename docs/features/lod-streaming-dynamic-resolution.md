# LOD, streaming and dynamic resolution

**Branch:** `performance/lod-streaming-dynamic-resolution`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Keep detailed visuals practical on mobile hardware through scalable rendering and asset loading.

## Scope

Use distance-based mesh LOD, texture mipmaps, track-scoped asset loading, quality tiers and dynamic resolution only if the renderer exposes reliable timing and render-scale controls.

## Acceptance criteria

- [ ] A race does not require every high-resolution asset to remain resident at once.
- [ ] Performance settings can reduce effects and resolution before controls become unresponsive.
- [ ] Frame time, RAM/GPU memory, temperature and visual transitions are documented on device.

## Mobile guardrail

Do not promise a fixed FPS before sustained physical-device profiling.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
