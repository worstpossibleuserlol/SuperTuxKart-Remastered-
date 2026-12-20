<p align="center">
  <img src=".github/assets/remastered-banner.svg" alt="SuperTuxKart Remastered" width="100%">
</p>

<p align="center">
  <strong>an Android-focused rebuild and visual overhaul of SuperTuxKart</strong><br>
  native source build · arm64 · mobile-first rendering · original gameplay
</p>

<p align="center">
  <a href="https://github.com/worstpossibleuserlol/SuperTuxKart-Remastered-/actions/workflows/android-apk.yml"><img src="https://github.com/worstpossibleuserlol/SuperTuxKart-Remastered-/actions/workflows/android-apk.yml/badge.svg?branch=main" alt="Android APK build"></a>
  <img src="https://img.shields.io/badge/platform-Android-3DDC84?logo=android&logoColor=white" alt="Android">
  <img src="https://img.shields.io/badge/architecture-arm64--v8a-blue" alt="ARM64">
  <img src="https://img.shields.io/badge/stage-foundation-orange" alt="Project stage">
</p>

---

## what is this?

**SuperTuxKart Remastered** is a community rebuild project based on the open-source [SuperTuxKart](https://github.com/supertuxkart/stk-code) game. The aim is to preserve the kart-racing gameplay people already know while rebuilding its Android experience around higher-quality visuals and careful mobile optimization.

This repository is the project integration and build layer. It fetches pinned upstream source, official mobile assets and Android dependencies during CI; the full upstream game source and large asset archives are not duplicated in this repository.

> **Honest status:** the repository is at the foundation stage. The first automated APK is a clean Android baseline with a separate app identity. The planned remastered models, textures, track art, lighting and weather are not implemented yet. A successful APK build is not the same as a completed graphics overhaul.

## project goals

| Area | Planned work |
|---|---|
| Karts | redesigned bodywork, paint, glass, tires, wheels and details |
| Characters | improved models, materials, facial detail and animation while preserving identities |
| Tracks | richer road surfaces, markings, terrain, vegetation, buildings and scenery |
| Materials | PBR-style base color, roughness, metallic and normal-map workflows |
| Lighting | better sunlight, atmosphere, ambient light and carefully tuned shadows |
| Weather | sunny, cloudy, fog, drizzle, rain, storms and track-appropriate snow |
| Water | improved surface response, reflections, waves and shorelines |
| Content | original additional karts and other properly licensed additions |
| Performance | LOD, sensible texture sizes, scene-based asset streaming, dynamic resolution and device profiling |
| Gameplay | time-trial ghosts, custom race events, replay/photo mode and better mobile controls |

The visual target is a sleek, high-detail racing presentation inspired by premium racing games: convincing vehicle paint and glass, detailed road materials, rich scenery, natural sunlight, soft shadows, reflective wet surfaces and atmospheric weather. The kart-racing identity and original character designs stay recognizable. This is a visual direction, not a promise of console-level photorealism: the Android renderer must remain compatible with the Mali GPU, and desktop-only features such as NVIDIA DLSS are not assumed to be available.

## gameplay and mobile features

The Android build now includes Sprint, Standard and Endurance quick-race presets, an optional speed/FPS/race-time telemetry HUD, and a direct shortcut to the existing touch-control editor. The existing ghost-replay race and live time-difference display remain available for time trials. The graphics pipeline packages up to 2048 px source textures and selects a memory-tiered runtime texture limit; the Infinix Note Edge tier can use up to 2048 px textures with the existing PBR, lighting, shadow and reflection path. These improvements are build-integrated but still require physical-device validation for frame pacing, heat and stability.

## planned gameplay features

Beyond the graphics work, the feature plan includes personal-best ghost laps, custom race settings, lightweight race replays with a free camera, a photo mode, and movable/resizable touch controls with controller support. These are planned additions, not features already present in the current baseline. The full scope and acceptance checks are in [the feature catalog](docs/FEATURE_CATALOG.md).

## Android target

The first device used for compatibility work is:

- **Device:** Infinix Note Edge
- **SoC:** MediaTek Dimensity 7100
- **GPU:** Mali-G610 MC2
- **Memory:** 8 GB RAM
- **Build ABI:** `arm64-v8a`

The performance goal is smooth 60 FPS where the device and scene allow it, with a stable 30 FPS fallback target. These are goals, not measured results. Performance claims will only be added after on-device tests.

## build status

The **Android APK** workflow builds an optimized ARM64 Android package from the pinned SuperTuxKart 1.5 source and matching official mobile assets, including the mobile race-tools and higher-resolution graphics integration. It uses a separate package ID, `org.supertuxkart.remastered`, so it does not replace the regular SuperTuxKart installation.

- Push a build-related change to a configured branch to run CI.
- Or open **Actions → Android APK → Run workflow**.
- Download the APK from the completed run's **Artifacts** section.

CI creates a temporary signing key for test builds. Those APKs are installable, but each run has a different signature and cannot update an APK signed by a previous run. A real public release needs a separately managed, persistent signing key; never commit that key or its passwords.

See [the Android build guide](docs/BUILDING_ANDROID.md).

## milestones

1. **Android foundation** — reproducible ARM64 build, unique package ID and first device smoke test.
2. **Renderer and asset proof** — profile one kart and one track; prove the upgraded asset pipeline and frame-time budget.
3. **Visual overhaul** — upgrade the remaining karts, characters, tracks, materials, lighting and scenery.
4. **Weather and effects** — expand weather presentation, water, reflections and atmospheric effects.
5. **Content expansion** — add original karts and approved content.
6. **Release validation** — test installation, controls, stability, memory, heat and sustained frame pacing.

The project will not claim a feature is finished until it is implemented and tested.

## repository map

```text
.
├── .github/
│   ├── assets/                 # original repository banner
│   ├── ISSUE_TEMPLATE/         # structured issue forms
│   └── workflows/              # Android CI
├── docs/
│   ├── BRANCH_STRATEGY.md
│   ├── BUILDING_ANDROID.md
│   ├── FEATURE_CATALOG.md
│   ├── ROADMAP.md
│   └── features/
│       └── README.md           # links to the 18 branch-specific briefs
├── scripts/
│   └── build-android.sh        # reproducible upstream Android build
├── CONTRIBUTING.md
├── NOTICE.md
└── README.md
```

## branch strategy

The repository keeps 7 foundation branches and adds **18 focused feature branches**. The new branches cover rendering, weather, karts, characters, track scenery, gameplay tools, mobile controls and performance. Each feature branch contains its own brief with scope and acceptance criteria.

- `main` — stable project integration and documented build state.
- `develop` — shared integration branch for completed feature work.
- `build/android-ci` — Android build and packaging.
- `graphics/mobile-renderer` — renderer integration and graphics coordination.
- `content/karts-tracks` — integration of kart, character and track assets.
- `qa/device-profiling` — device testing, performance and regression work.
- `docs/project-documentation` — project documentation and repository maintenance.

See [all 25 branch responsibilities](docs/BRANCH_STRATEGY.md), the [feature catalog](docs/FEATURE_CATALOG.md), and the [feature brief index](docs/features/README.md).

## important links

- [Upstream SuperTuxKart source](https://github.com/supertuxkart/stk-code)
- [Upstream Android build instructions](https://github.com/supertuxkart/stk-code/blob/1.5/android/ANDROID.md)
- [Android build guide](docs/BUILDING_ANDROID.md)
- [Roadmap](docs/ROADMAP.md)
- [Contributing](CONTRIBUTING.md)
- [Attribution and licensing notes](NOTICE.md)

## credits and project status

SuperTuxKart Remastered is an independent community project and is **not an official SuperTuxKart release**. SuperTuxKart's upstream developers and contributors retain credit for their work. Code, game data, artwork, audio and other assets can have different license terms; see [NOTICE.md](NOTICE.md) before redistributing a build.

**Current deliverable:** Android build automation and project structure.  
**Not delivered yet:** remastered graphics, new karts, a completed visual demo, device benchmarks or a tested release APK.
