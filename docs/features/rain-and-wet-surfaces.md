# Rain and wet surfaces

**Branch:** `weather/rain-and-wet-surfaces`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Make rain visibly affect the scene and road materials.

## Scope

Improve rainfall, surface darkening, puddles, splashes, tire spray and wet-road specular response with smooth weather transitions.

## Acceptance criteria

- [ ] Rain is visible but does not obscure hazards.
- [ ] Roads become reflective only while wet and recover when dry.
- [ ] Particle count, transparency overdraw and frame-time impact are measured.

## Mobile guardrail

Keep rain intensity adjustable and preserve gameplay visibility.

## First implementation pass

Start with one representative track, kart or material. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
