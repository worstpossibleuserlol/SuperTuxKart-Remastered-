# Time-trial ghost laps

**Branch:** `gameplay/time-trial-ghosts`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Give players a useful way to compare a new lap with their own best performance.

## Scope

Store a personal-best lap, show split times and play a translucent ghost using compact local data keyed by track and race configuration.

## Acceptance criteria

- [ ] A best lap can be saved and replayed as a ghost on the same track/configuration.
- [ ] Split times identify where the player gained or lost time.
- [ ] Records can be cleared and survive normal app restarts.

## Mobile guardrail

Keep data local by default; avoid collecting or uploading player data.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
