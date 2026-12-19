# Touch controls and HUD

**Branch:** `mobile/touch-controls-and-hud`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Make racing more comfortable across different phone sizes and grip styles.

## Scope

Allow touch control positions, size, opacity and steering sensitivity to be adjusted; add HUD scale options and remappable supported gamepad controls.

## Acceptance criteria

- [ ] Settings persist locally.
- [ ] Controls stay inside safe screen areas and remain readable.
- [ ] Touch and supported external controllers both work after changing settings.

## Mobile guardrail

Provide sensible defaults and accessible sizes; do not hide essential race information.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
