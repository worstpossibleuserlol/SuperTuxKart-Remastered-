# Character model and animation

**Branch:** `characters/model-and-animation`  
**Status:** Planned — this brief does not include engine implementation.

## Player value

Improve character presentation while keeping the existing cast recognizable.

## Scope

Refine geometry, faces, fur/feathers, clothing materials, rigs, menu poses and race animations; add distance LODs where practical.

## Acceptance criteria

- [ ] One selected character looks more detailed while retaining its identity and silhouette.
- [ ] Animations work in menus and races without broken rig attachments.
- [ ] Character assets remain within the agreed mobile memory budget.

## Mobile guardrail

Use original or properly licensed models and textures only.

## First implementation pass

Start with one representative feature, track or menu flow. Confirm the upstream integration point and active Android renderer support before changing engine code. Add a reproducible test and record device, graphics preset, frame time and memory use. Do not mark this feature complete until it is implemented and verified on Android.
