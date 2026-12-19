# Fog, snow and storms

**Branch:** `weather/fog-snow-storms`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Broaden track-appropriate weather choices beyond clear and rainy conditions.

## Scope

Add configurable mist/fog, drizzle, storm ambience, lightning flashes and snow effects on suitable tracks.

## Acceptance criteria

- [ ] Weather is selectable only where appropriate.
- [ ] Fog and precipitation preserve fair visibility.
- [ ] Transitions and effects have scalable settings and no large frame-time spikes.

## Mobile guardrail

Do not apply snow or dense fog indiscriminately to every track.

## First implementation pass

Start with one representative track, kart or material. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
