# Track scenery expansion

**Branch:** `tracks/scenery-expansion`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Make tracks feel more complete with carefully placed environmental details.

## Scope

Add original roadside props, buildings, bridges, signs, landscape elements and set dressing to a selected proof track.

## Acceptance criteria

- [ ] The proof track receives a coherent scenery pass from start to finish.
- [ ] New objects do not obstruct the racing line, hide hazards or unintentionally change collisions.
- [ ] Distant scenery uses LOD/culling and is profiled.

## Mobile guardrail

Preserve track readability and gameplay boundaries.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
