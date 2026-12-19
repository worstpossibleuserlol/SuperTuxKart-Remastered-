# Soft shadow system

**Branch:** `graphics/soft-shadows`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Improve shadow quality while keeping clear mobile performance tiers.

## Scope

Profile the actual Android shadow path; tune cascade distance, filtering, contact shading and per-preset quality controls.

## Acceptance criteria

- [ ] Shadow settings expose low and high quality paths.
- [ ] Low quality remains legible and avoids major spikes.
- [ ] GPU time, memory and frame pacing are recorded per setting.

## Mobile guardrail

Do not enable PCSS or extra cascades without verifying support and cost on Mali.

## First implementation pass

Start with one representative track, kart or material. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
