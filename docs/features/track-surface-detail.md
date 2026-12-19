# Track surface detail

**Branch:** `graphics/track-surface-detail`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Make the racing surface feel richer without changing the route or physics.

## Scope

Improve asphalt, concrete, dirt, gravel and road-marking materials; add restrained edge wear, patches and decals where they do not obscure hazards.

## Acceptance criteria

- [ ] One track has a consistent detailed road-material pass.
- [ ] Markings stay readable at race speed on phone screens.
- [ ] Collision, track limits and route geometry remain unchanged.

## Mobile guardrail

Visual surface work must not alter kart handling or collision meshes.

## First implementation pass

Start with one representative track, kart or material. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
