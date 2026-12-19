# Replay and photo mode

**Branch:** `gameplay/replay-photo-mode`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Let players review a completed race and capture clean screenshots.

## Scope

Add lightweight race replay data, camera presets, pause/scrub controls and an optional free camera after the race.

## Acceptance criteria

- [ ] A completed race can be replayed without affecting live race state.
- [ ] Camera controls are usable on a phone and can be exited safely.
- [ ] Replay storage has limits and does not grow without bound.

## Mobile guardrail

Do not keep unbounded per-frame data or make replay recording mandatory.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
