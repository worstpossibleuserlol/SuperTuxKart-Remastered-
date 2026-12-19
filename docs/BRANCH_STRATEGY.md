# Branch strategy

This repository uses a stable integration flow plus focused feature branches. The branch list is intentionally specific: each branch owns one change area rather than becoming a vague bucket for unrelated work.

## Core branches

| Branch | Responsibility |
|---|---|
| `main` | Stable integration, reproducible Android baseline and release-ready documentation |
| `develop` | Shared integration branch for completed feature work before release validation |
| `build/android-ci` | Android SDK/NDK, build scripts, packaging and CI |
| `graphics/mobile-renderer` | Renderer integration and cross-feature graphics coordination |
| `content/karts-tracks` | Integration of kart, character, track and environment assets |
| `qa/device-profiling` | Device compatibility, profiling, stability and regression testing |
| `docs/project-documentation` | README, guides, roadmap, feature catalog and repository maintenance |

## 19 focused feature branches

| Branch | Responsibility |
|---|---|
| `graphics/pbr-material-pipeline` | PBR material pipeline |
| `graphics/vehicle-materials` | Vehicle materials and finishes |
| `graphics/track-surface-detail` | Track surface detail |
| `graphics/environment-foliage` | Environment foliage |
| `graphics/cinematic-lighting` | Cinematic lighting and atmosphere |
| `graphics/soft-shadows` | Soft shadow system |
| `graphics/water-rendering` | Water rendering |
| `weather/rain-and-wet-surfaces` | Rain and wet surfaces |
| `weather/fog-snow-storms` | Fog, snow and storms |
| `weather/sky-and-rainbow-effects` | Sky and conditional rainbows |
| `vehicles/kart-model-overhaul` | Kart model overhaul |
| `characters/model-and-animation` | Character model and animation |
| `tracks/scenery-expansion` | Track scenery expansion |
| `gameplay/time-trial-ghosts` | Time-trial ghost laps |
| `gameplay/replay-photo-mode` | Replay and photo mode |
| `gameplay/custom-race-events` | Custom race events |
| `mobile/touch-controls-and-hud` | Touch controls and HUD |
| `performance/lod-streaming-dynamic-resolution` | LOD, streaming and dynamic resolution |
| `physics/realistic-driving-mode` | Optional Bullet-based realistic handling, 42 kart profiles, 8 tracks and Normal/Wet/Rainy conditions |

## Working rules

1. Start from the latest `develop` for feature work; use `main` only for release-critical fixes.
2. Keep a branch focused on its named feature. Split unrelated work instead of expanding scope.
3. Each feature branch must have a brief, acceptance criteria, and a test plan before engine changes begin.
4. Keep visual work behind scalable settings or safe fallbacks where it affects mobile performance.
5. Preserve original kart handling, collision, track boundaries and character identity unless a separate approved change says otherwise.
6. Merge finished feature work into `develop` with a pull request. Run the Android build and relevant checks before promoting to `main`.
7. Do not mark a feature complete from documentation alone. Require implementation evidence and device verification.

## Pull request checklist

A pull request should state:
- Player-facing behavior and files/assets changed.
- Android renderer path and device settings affected.
- GPU memory, CPU cost, APK/storage impact and sustained frame-time impact where relevant.
- Tests run, including device, track, weather and graphics preset.
- Asset source, license and attribution details.
- Known limitations and fallback behavior.

## Current status

All branches are workstreams, not proof of implementation. The 19 focused branches are initialized with a feature brief under `docs/features/`; they do not yet contain the corresponding game-engine implementation. The repository's Android workflow downloads the pinned upstream source during CI, while this repository contains the integration/build layer and project documentation.
