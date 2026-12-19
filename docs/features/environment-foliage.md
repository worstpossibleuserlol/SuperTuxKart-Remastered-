# Environment foliage

**Branch:** `graphics/environment-foliage`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Add more convincing trees, grass, shrubs, rocks and subtle environmental motion.

## Scope

Create environment asset tiers, distance-based vegetation LOD, batching/instancing where supported and restrained wind motion.

## Acceptance criteria

- [ ] Near, middle and distant foliage use different detail levels.
- [ ] Density can be lowered without blocking the track or distracting popping.
- [ ] Memory and frame-time costs are measured on the target phone.

## Mobile guardrail

Avoid full-scene high-detail foliage and unbounded particle counts.

## First implementation pass

Start with one representative track, kart or material. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
