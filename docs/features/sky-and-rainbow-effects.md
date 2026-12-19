# Sky and conditional rainbows

**Branch:** `weather/sky-and-rainbow-effects`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Improve sky and cloud presentation and add believable post-rain rainbows.

## Scope

Build a scalable cloud/sky treatment and a rainbow effect that depends on rain state, sun direction and viewing angle.

## Acceptance criteria

- [ ] A rainbow appears only under valid post-rain lighting conditions.
- [ ] It fades naturally when weather or camera conditions change.
- [ ] Sky and rainbow effects can be reduced or disabled on mobile.

## Mobile guardrail

A rainbow must not appear as an unconditional decorative overlay.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
