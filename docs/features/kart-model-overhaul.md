# Kart model overhaul

**Branch:** `vehicles/kart-model-overhaul`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Upgrade the visual quality of the original kart roster while preserving how each kart drives.

## Scope

Improve body panels, wheels, tires, lights, cockpit details, paint and model LODs; define a one-kart proof before scaling to the roster.

## Acceptance criteria

- [ ] The first selected kart has a complete visual upgrade in a playable track.
- [ ] Collision, handling, physics parameters and animation attachment points are unchanged.
- [ ] Model LODs and texture memory are validated.

## Mobile guardrail

Do not silently rebalance karts as part of an art-only branch.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
