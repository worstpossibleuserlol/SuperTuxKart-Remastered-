# Cinematic lighting and atmosphere

**Branch:** `graphics/cinematic-lighting`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Give tracks a polished racing-game presentation with natural light and depth.

## Scope

Tune sky response, sunlight, ambient fill, color grading, atmospheric haze and supported time-of-day settings.

## Acceptance criteria

- [ ] A representative track has balanced highlights and shadows across conditions.
- [ ] Kart paint and roads remain legible.
- [ ] A low-cost fallback and frame-time comparison are documented.

## Mobile guardrail

Do not assume ray tracing, hardware global illumination or desktop-only rendering features.

## First implementation pass

Start with one representative track, kart or material. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
