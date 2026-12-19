# Vehicle materials and finishes

**Branch:** `graphics/vehicle-materials`  
**Status:** Planned — no engine implementation is included in this brief.

## Player value

Make kart paint, glass, rubber, metal and trim respond convincingly to lighting.

## Scope

Create reusable vehicle material presets for painted bodywork, glass, tire rubber, wheel metal and dark trim. Add clear-coat-like highlights only where supported.

## Acceptance criteria

- [ ] One upgraded kart has visibly distinct paint, glass, rubber and metal materials.
- [ ] Materials remain readable in sunny, cloudy and wet scenes.
- [ ] Transparency and highlights do not create severe overdraw or visual artifacts.

## Mobile and project guardrails

Keep each kart's recognizable design and avoid copying real-world brand liveries.

## First implementation pass

Start with one representative track, kart, character or menu flow as appropriate. Confirm the upstream source integration point and current Android renderer support before changing engine code. Add a reproducible test and record the device, graphics preset, frame time and memory use. Do not mark this feature complete until its acceptance criteria are met and Android behavior is verified.
