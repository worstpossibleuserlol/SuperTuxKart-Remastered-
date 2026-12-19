# Water rendering

**Branch:** `graphics/water-rendering`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Improve rivers, lakes and coastal water with waves, shoreline detail and reflections.

## Scope

Add scalable water normal motion, surface response, shoreline treatment and reflection fallbacks based on device capabilities.

## Acceptance criteria

- [ ] Water reacts coherently to light and camera movement.
- [ ] Low settings use a cheaper fallback with no missing-water artifacts.
- [ ] Effects are profiled on scenes with large visible water areas.

## Mobile guardrail

Avoid mandatory screen-space reflections or full-resolution reflection buffers on mobile.

## First implementation pass

Start with one representative track, kart or material. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
