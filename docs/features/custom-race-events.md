# Custom race events

**Branch:** `gameplay/custom-race-events`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Let players create races that match the way they want to play.

## Scope

Offer validated settings for laps, AI count/difficulty, grid size, time of day and available weather; add track direction only where supported.

## Acceptance criteria

- [ ] Players can configure and launch a valid custom race.
- [ ] Invalid combinations are rejected with a clear message.
- [ ] Selections persist locally and do not alter default race rules.

## Mobile guardrail

Do not expose settings that the selected track or game mode cannot support.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
