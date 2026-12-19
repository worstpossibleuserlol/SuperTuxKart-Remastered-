# Feature catalog

This catalog describes the planned feature work for SuperTuxKart Remastered. The visual reference is premium racing-game presentation with sleek materials, believable lighting, detailed environments and weather. The implementation must remain a native Android build that preserves SuperTuxKart's recognizable kart-racing gameplay.

> **Status: planned.** These briefs define scope and acceptance checks; they do not claim that the game features are implemented.

## Visual and environment work

### 1. PBR material pipeline

**Branch:** `graphics/pbr-material-pipeline`

**Purpose:** Establish a consistent base-color, normal, roughness, metallic and ambient-occlusion asset workflow with validated mobile fallbacks.

**Acceptance:** A sample kart and track surface render correctly with supported maps; missing maps fall back safely; mipmaps and Android texture compression are verified.

### 2. Vehicle materials and finishes

**Branch:** `graphics/vehicle-materials`

**Purpose:** Upgrade paint, clear-coat response, glass, rubber, wheel metal and trim while preserving the original kart silhouettes.

**Acceptance:** One kart shows distinct paint, glass, rubber and metal under multiple lighting conditions without broken transparency or unacceptable overdraw.

### 3. Track surface detail

**Branch:** `graphics/track-surface-detail`

**Purpose:** Improve asphalt, concrete, dirt, gravel, road markings, edge wear and surface decals without changing track collision.

**Acceptance:** A selected track gains richer road materials and markings; racing lines, collision and route readability remain unchanged.

### 4. Environment foliage

**Branch:** `graphics/environment-foliage`

**Purpose:** Add detailed but scalable trees, grass, shrubs, rocks and subtle wind motion with distance-based detail levels.

**Acceptance:** Near, middle and distant vegetation use appropriate LODs; foliage density can be reduced on mobile without visual popping that distracts from racing.

### 5. Cinematic lighting and atmosphere

**Branch:** `graphics/cinematic-lighting`

**Purpose:** Improve sky response, sunlight, ambient fill, color grading and atmospheric depth without relying on ray tracing or desktop-only effects.

**Acceptance:** A representative track has balanced highlights and shadows at different times/conditions; visibility and color readability remain good.

### 6. Soft shadow system

**Branch:** `graphics/soft-shadows`

**Purpose:** Profile the Android shadow path, then tune cascade distance, filtering and contact shading through scalable quality settings.

**Acceptance:** Shadow quality levels are selectable; the lowest tier remains playable; measured frame time and memory are recorded for each tier.

### 7. Water rendering

**Branch:** `graphics/water-rendering`

**Purpose:** Improve water normals, wave motion, shoreline treatment and reflection fallbacks for rivers, lakes and coastal tracks.

**Acceptance:** Water responds coherently to light and camera movement; low settings use a cheaper fallback; reflections do not require unsupported hardware.

### 8. Rain and wet surfaces

**Branch:** `weather/rain-and-wet-surfaces`

**Purpose:** Expand rainfall, surface darkening, puddle response, splashes and wet-road reflections with clear visual transitions.

**Acceptance:** Rain is readable without obscuring the track; wet materials appear only under wet conditions; weather can be disabled or reduced.

### 9. Fog, snow and storms

**Branch:** `weather/fog-snow-storms`

**Purpose:** Add configurable fog, mist, drizzle, storm ambience, lightning flashes and snow on suitable tracks.

**Acceptance:** Weather is track-appropriate, visibility remains fair, effects have quality controls and transitions do not cause frame-time spikes.

### 10. Sky and conditional rainbows

**Branch:** `weather/sky-and-rainbow-effects`

**Purpose:** Improve cloud/sky presentation and add rainbows only when the sun, rain and camera conditions make them plausible.

**Acceptance:** A rainbow appears only under a valid post-rain lighting setup, fades naturally and can be disabled with other weather effects.

## Vehicles, characters and tracks

### 11. Kart model overhaul

**Branch:** `vehicles/kart-model-overhaul`

**Purpose:** Upgrade kart bodywork, wheels, tires, headlights, cockpit details and material response while retaining original identities and physics.

**Acceptance:** The first selected kart has a complete visual upgrade; collision, handling, animation attachment points and gameplay behavior are unchanged.

### 12. Character model and animation

**Branch:** `characters/model-and-animation`

**Purpose:** Improve character geometry, faces, fur/feathers, clothing materials, rigs and animation polish while keeping recognizable designs.

**Acceptance:** The selected character animates correctly in menus and races; silhouette and identity remain recognizable; LODs avoid excess mobile cost.

### 13. Track scenery expansion

**Branch:** `tracks/scenery-expansion`

**Purpose:** Add original roadside props, buildings, bridges, signs, set dressing and environmental details to make tracks feel more lived-in.

**Acceptance:** A selected track receives a coherent scenery pass; new props do not block the racing line, hide hazards or alter collision unintentionally.

## Gameplay and mobile usability

### 14. Time-trial ghost laps

**Branch:** `gameplay/time-trial-ghosts`

**Purpose:** Record a player's best lap and replay a lightweight translucent ghost with split times and personal-best comparisons.

**Acceptance:** Ghosts can be saved per track/configuration, replay deterministically enough for fair comparison and cleared from settings.

### 15. Replay and photo mode

**Branch:** `gameplay/replay-photo-mode`

**Purpose:** Provide a post-race replay with camera presets, free-camera controls, pause/scrub and clean screenshot framing.

**Acceptance:** A completed race can be replayed without affecting live gameplay; camera mode is optional and bounded to avoid memory growth.

### 16. Custom race events

**Branch:** `gameplay/custom-race-events`

**Purpose:** Let players configure laps, AI count/difficulty, grid size, track direction where supported, time of day and available weather.

**Acceptance:** Race setup validates combinations, persists sensible defaults and starts a race with the selected options.

### 17. Touch controls and HUD

**Branch:** `mobile/touch-controls-and-hud`

**Purpose:** Add adjustable touch-button positions, scale, opacity and steering sensitivity, plus external controller mapping and accessible HUD sizing.

**Acceptance:** Settings persist locally; controls remain inside safe screen areas; touch and controller input both work; defaults stay usable.

### 18. LOD, streaming and dynamic resolution

**Branch:** `performance/lod-streaming-dynamic-resolution`

**Purpose:** Use distance-based mesh LOD, texture mipmaps, track-scoped asset loading, scalable effects and a measured dynamic-resolution controller.

**Acceptance:** A full race does not load every high-resolution asset at once; memory and frame pacing are recorded; visual quality scales before controls become unresponsive.

## Shared quality rules

- Preserve original game identities, core handling and collision unless a separate change is approved.
- Use original or properly licensed content. Do not copy Forza assets, branding, car liveries or track layouts.
- Make expensive effects scalable and provide a low-cost fallback.
- Use mipmaps, scene-based asset loading and LOD; a large APK does not justify loading all assets into GPU memory.
- Measure sustained performance, memory and heat on physical Android devices. Targets are not results.
- Keep feature status honest: planned, in progress, implemented, or verified on device.


## Driving simulation

### 19. Realistic driving mode

**Branch:** `physics/realistic-driving-mode`

**Purpose:** Add an optional Bullet-based realistic driving profile while preserving the original Arcade mode. The approved release scope is 42 playable karts and 8 curated tracks, with selectable Normal (dry), Wet (already wet without active rainfall) and Rainy (active rain with accumulating wetness) conditions.

**Acceptance:** All 42 kart entries resolve to validated physics profiles; all 8 tracks launch under all three conditions; per-wheel grip responds to actual surface material and wetness; Arcade remains the default and retains its original handling. See the [approved design](https://github.com/worstpossibleuserlol/SuperTuxKart-Remastered-/blob/physics/realistic-driving-mode/docs/superpowers/specs/2026-12-19-realistic-driving-mode-design.md) and [implementation plan](https://github.com/worstpossibleuserlol/SuperTuxKart-Remastered-/blob/physics/realistic-driving-mode/docs/superpowers/plans/2026-12-19-realistic-driving-mode.md).
