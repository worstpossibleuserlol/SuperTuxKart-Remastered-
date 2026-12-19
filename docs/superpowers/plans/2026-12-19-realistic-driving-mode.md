# Realistic Driving Mode Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an optional Bullet-based Realistic driving mode with selectable Normal/Wet/Rainy conditions, supporting exactly 42 playable karts and 8 curated tracks while preserving the existing Arcade mode.

**Architecture:** The repository remains an integration layer that pins and downloads SuperTuxKart 1.5 during CI. Apply a versioned patch series to the verified upstream checkout, copy in project-owned XML profile data, and validate the profile manifests before compiling. The game adds race-scoped driving/condition settings, per-wheel surface identity and a selectable physics path; Arcade remains the default and bypasses the new tire/engine/brake model.

**Tech Stack:** C++17, Bullet vehicle simulation, SuperTuxKart 1.5, Irrlicht GUI screen, XML profile data, Python 3 standard library for content validation, Bash and GitHub Actions, Android SDK/NDK ARM64 build.

**Spec:** `docs/superpowers/specs/2026-12-19-realistic-driving-mode-design.md`

## Global Constraints

- Upstream source is pinned to SuperTuxKart 1.5 commit `1fb491f507216c5d181ccd85f29ff08eca003827`.
- Android ABI remains `arm64-v8a`; package ID remains `org.supertuxkart.remastered`.
- Arcade is the default and its handling, power-ups, steering, skid behavior and race rules must remain unchanged.
- Realistic mode is local-race only in this implementation; do not enable it for online/network races.
- Realistic mode must support exactly 42 selectable kart entries and 8 curated track IDs.
- Every selected track supports Normal (dry), Wet (already wet without active rain) and Rainy (active rain with accumulating wetness).
- Kart and track IDs must be read from the pinned asset package and recorded; never invent upstream IDs.
- Use original or properly licensed additional kart assets only if the audited upstream roster is short of 42.
- Per-wheel unknown/non-triangle contacts use neutral fallback grip; never produce zero grip or dereference an invalid triangle index.
- Use existing physics time steps; do not apply frame-rate-dependent forces or extra whole-track raycasts per rendered frame.
- Weather/condition state resets when a new race starts and stays deterministic for the same selected settings and race timeline.
- Expensive physics or weather feedback must be bounded for Android and profiled on physical hardware.

## Review Focus

- **Unset/old user configuration:** missing new values must resolve to Arcade + Normal without breaking older user config files. Pin this with a default/config-load test in Task 2.
- **Non-track wheel contacts:** a wheel can hit another kart, a movable object, or an object with no triangle index. It must use neutral fallback material safely. Pin this with raycaster/physics tests in Task 3.
- **Mixed wheel surfaces:** a kart may have wheels on asphalt and grass simultaneously. Surface grip must be resolved per wheel, not from one kart-wide material. Pin this with a mixed-contact test in Task 3.
- **Condition transitions:** Wet and Rainy must be distinct; Rainy accumulates wetness but must not cause an abrupt one-frame grip switch. Pin this with deterministic condition tests in Task 4.
- **Incomplete content manifests:** 41/43 karts, 7/9 tracks, duplicate IDs, missing physics values or missing condition definitions must fail validation before compilation. Pin this with validator tests in Task 1.
- **Arcade regression:** toggling the new settings must not alter Arcade force, grip, steering, skid or boost behavior. Pin this with a baseline comparison in Task 5.
- **Large roster/performance:** loading 42 profiles must not create per-frame XML work or unbounded allocations. Cache profiles and record memory/frame-time in Task 6.

---

## File Structure

The wrapper repository adds/updates:

The exact contents of `patches/realistic-driving-mode/series`, in application order, are:

```text
0001-race-mode-and-condition-settings.patch
0002-per-wheel-surface-contact.patch
0003-condition-weather-integration.patch
0004-realistic-tire-and-drivetrain.patch
```


- Create: `patches/realistic-driving-mode/series` — deterministic ordered patch list.
- Create: `patches/realistic-driving-mode/0001-race-mode-and-condition-settings.patch` — upstream config, RaceManager and race setup UI changes.
- Create: `patches/realistic-driving-mode/0002-per-wheel-surface-contact.patch` — raycast material handoff and per-wheel material state.
- Create: `patches/realistic-driving-mode/0003-condition-weather-integration.patch` — Normal/Wet/Rainy race state and weather integration.
- Create: `patches/realistic-driving-mode/0004-realistic-tire-and-drivetrain.patch` — selectable tire, engine, brake and assist behavior.
- Create: `assets/realistic/kart_profiles.xml` — 42 validated kart profiles.
- Create: `assets/realistic/track_profiles.xml` — 8 curated track entries and supported condition tags.
- Create: `assets/realistic/surface_profiles.xml` — material-to-surface classification and grip parameters.
- Create: `scripts/apply-upstream-patches.sh` — verifies and applies the ordered patch series, then copies project-owned profile data into the upstream `data/realistic/` directory.
- Create: `scripts/validate-realistic-content.py` — validates counts, IDs, references, required properties and condition coverage.
- Create: `tests/test_validate_realistic_content.py
- Create: `tests/__init__.py` only if the repository's test runner requires package import` — validator tests using Python's standard `unittest`.
- Modify: `scripts/build-android.sh` — apply patches and validate manifests after the upstream commit check and before asset generation/compilation.
- Modify: `.github/workflows/android-apk.yml` — run validation and include `physics/**` in Android build branch filters.

The upstream patch series changes these pinned source files:

- `src/config/user_config.hpp`
- `src/race/race_manager.hpp` and `src/race/race_manager.cpp`
- `src/states_screens/race_setup_screen.cpp`
- `src/states_screens/tracks_and_gp_screen.cpp` — restrict Realistic mode to the curated eight tracks without changing Arcade's full list.
- `data/gui/screens/race_setup.stkgui`
- `src/physics/btKartRaycast.hpp` and `src/physics/btKartRaycast.cpp`
- `src/physics/btKart.hpp` and `src/physics/btKart.cpp`
- `src/physics/realistic_surface_profile.hpp` and `src/physics/realistic_surface_profile.cpp`
- `src/physics/realistic_condition_state.hpp` and `src/physics/realistic_condition_state.cpp`
- `src/karts/kart.hpp` and `src/karts/kart.cpp`
- `src/karts/realistic_kart_profile.hpp` and `src/karts/realistic_kart_profile.cpp`
- `src/karts/realistic_kart_profile.hpp` and `src/karts/realistic_kart_profile.cpp`
- `src/physics/realistic_surface_profile.hpp` and `src/physics/realistic_surface_profile.cpp`
- `src/physics/realistic_condition_state.hpp` and `src/physics/realistic_condition_state.cpp`
- `src/graphics/weather.hpp` and `src/graphics/weather.cpp` where the existing weather manager is extended.

Upstream `sources.cmake` uses `file(GLOB_RECURSE ... "src/*.cpp")`, so any additional C++ implementation files under `src/` are included by the existing source discovery. New patch hunks must be generated and checked against the pinned 1.5 commit, not against a moving branch.

---

### Task 1: Build overlay, patch application and profile validator

**Files:**
- Create: `patches/realistic-driving-mode/series`
- Create: `patches/realistic-driving-mode/series` — ordered patch manifest; Tasks 2-5 add the listed patch files
- Create: `scripts/apply-upstream-patches.sh`
- Create: `scripts/validate-realistic-content.py`
- Create: `tests/test_validate_realistic_content.py`
- Create: `tests/test_apply_upstream_patches.sh`
- Create: `assets/realistic/README.md` — manifest schema and asset provenance rules.
- Modify: `scripts/build-android.sh`
- Modify: `.github/workflows/android-apk.yml`

**Interfaces:**
- `scripts/apply-upstream-patches.sh <upstream-root> <overlay-root> [asset-root]` verifies the exact upstream commit and clean Git tree, checks/applies listed patches sequentially, copies `assets/realistic/*.xml` into `<upstream-root>/data/realistic/`, and copies approved `assets/karts/<kart-id>/` additions into `<asset-root>/karts/<kart-id>/` (the third argument; defaults to `<upstream-root>/data`). Existing kart directories and symlinks are refused.
- `scripts/validate-realistic-content.py --data-dir <path> --asset-root <path>` validates exactly 42 unique kart IDs, exactly 8 unique track IDs, references to existing assets, required physics attributes, supported surface profiles, and Normal/Wet/Rainy coverage for every track.
- Validator exit code 0 means valid; any missing/duplicate/invalid entry exits non-zero and prints the offending ID/field.
- `scripts/build-android.sh` calls patch application and validation after verifying the upstream commit and before `generate_assets.sh` or native compilation.

- [x] **Step 1: Write failing validator tests** for 41/43 kart entries, 7/9 track entries, duplicate IDs, missing kart references, missing required physical values and missing Wet/Rainy condition definitions.
- [x] **Step 2: Run validator tests and confirm failure** because the validator/data fixtures do not exist.
- [x] **Step 3: Implement the XML validator** with Python `xml.etree.ElementTree`, explicit schema checks and stable error output.
- [x] **Step 4: Run validator tests** with `python3 -m unittest discover -s tests -p 'test_*.py' -v`; expected: all tests pass.
- [x] **Step 5: Write a failing overlay integration test** using a temporary Git repository to cover pinned-revision enforcement, ordered patch application, XML copying, add-on asset copying and dirty-tree refusal.
- [x] **Step 6: Implement patch-series application** with revision verification, clean-tree enforcement, ordered `git apply --check` followed by sequential apply, safe XML/add-on asset copying and no silent partial application.
- [x] **Step 7: Wire patch application and manifest validation into the Android build** before asset generation; use `--allow-missing` only during this intermediate phase so the untouched upstream baseline still builds before the 42-kart/8-track manifests are added.
- [x] **Step 8: Add CI validation** for Python tests, the overlay integration test and Bash syntax; include the `physics/**` branch family and `tests/**` path filter.
- [x] **Step 9: Run shell checks** with `bash -n scripts/apply-upstream-patches.sh scripts/build-android.sh` and `python3 -m unittest discover -s tests -p 'test_*.py' -v` plus `bash tests/test_apply_upstream_patches.sh`.
- [x] **Step 10: Record the verified Task 1 results** on the feature branch; do not merge to `main` until all tasks and final review are complete.


**Task 1 verification evidence (2026-12-19):** Python suite: 17 tests, 0 failures. Overlay integration test: 3 PASS checks (patch application/copy, dirty-tree refusal, pinned-revision refusal). Bash syntax check: `bash -n scripts/build-android.sh scripts/apply-upstream-patches.sh` completed in the GitHub Actions test step. GitHub Actions run [#21](https://github.com/worstpossibleuserlol/SuperTuxKart-Remastered-/actions/runs/50458380247) reported the test step successful and continued into the APK build.

### Task 2: Race-scoped driving mode and condition selector

**Files:**
- Create: `patches/realistic-driving-mode/0001-race-mode-and-condition-settings.patch`
- Create: `patches/realistic-driving-mode/include/realistic_mode.hpp`
- Create: `tests/realistic_mode_config_test.cpp`
- Modify upstream: `src/config/user_config.hpp`
- Modify upstream: `src/race/race_manager.hpp`, `src/race/race_manager.cpp`
- Modify upstream: `src/states_screens/race_setup_screen.cpp`
- Modify upstream: `src/states_screens/tracks_and_gp_screen.cpp`
- Modify upstream: `data/gui/screens/race_setup.stkgui`
- Patch file: `patches/realistic-driving-mode/0001-race-mode-and-condition-settings.patch`

**Interfaces:**
- Driving mode values: `ARCADE=0`, `REALISTIC=1`; default `ARCADE`.
- Condition values: `NORMAL=0`, `WET=1`, `RAINY=2`; default `NORMAL`.
- RaceManager exposes read-only accessors for the driving mode and condition captured when a local race starts; changing the menu preference during an active race must not mutate that race.
- Race setup shows both selectors and saves the user's next-race preference. Arcade remains selected for old/unset config.

- [ ] **Step 1: Write and run the standalone C++ contract test** for Arcade/Realistic values, Normal/Wet/Rainy values, invalid stored integers and network/unsupported-mode fallback. Confirm it fails before the helper header exists.
- [ ] **Step 2: Implement the dependency-free mode/condition helper** and rerun the C++ contract test; expected output: `Realistic mode config contract: PASS`.
- [ ] **Step 8: Implement config parameters and RaceManager snapshotting** without modifying the existing game-mode enum.
- [ ] **Step 3: Add compact race setup selectors** using the existing GUI widget patterns, with localized labels and stable widget IDs `drivingmode` and `trackcondition`; verify both selectors fit phone aspect ratios.
- [ ] **Step 4: Add an explicit follow-up hook for the Realistic track filter; do not hard-code provisional IDs.** The actual eight IDs are selected in Task 6 from the audited 1.5 archive, then integrated into `TracksAndGPScreen::buildTrackList()` there. Arcade continues to show the full upstream list.
- [ ] **Step 5: Wire selection callbacks** so choices persist and are copied into the next local race; keep unsupported network modes forced to Arcade/Normal.
- [ ] **Step 6: Verify GUI/config behavior** by building the Android app, opening race setup, changing each selector, backing out/re-entering, starting a race and confirming the selected values are retained.
- [ ] **Step 7: Commit Task 2** with the race setup and config patch only.

### Task 3: Per-wheel surface identity

**Files:**
- Modify upstream: `src/physics/btKartRaycast.hpp`, `src/physics/btKartRaycast.cpp`
- Modify upstream: `src/physics/btKart.hpp`, `src/physics/btKart.cpp`
- Modify upstream: `src/physics/triangle_mesh.hpp` only if a safe bounds-checked lookup helper is needed
- Create upstream: `src/physics/realistic_surface_profile.hpp` and `src/physics/realistic_surface_profile.cpp`
- Patch file: `patches/realistic-driving-mode/0002-per-wheel-surface-contact.patch`

**Interfaces:**
- `RealisticSurfaceProfile::classify(const Material*)` returns a supported surface category or neutral fallback.
- `RealisticSurfaceProfile` also exposes a pure lookup from a surface enum to a bounded dry-grip multiplier, so its mapping math can be tested without booting the game engine.
- The STK-specific `btKartRaycaster` exposes the most recent hit material for the immediately completed wheel raycast; it obtains that material from the hit `RigidBodyTriangleMesh` and `TriangleMesh::getMaterial(triangleIndex)`.
- `btKart::rayCast(index)` stores a `const Material*` for that wheel; the stored pointer is valid only for the loaded track lifetime.
- A missing triangle index, non-track collision object, null material or invalid lookup produces a null/neutral material.
- Surface classification reads the existing material identifier/name through existing material metadata and the new surface profile table.

- [ ] **Step 1: Write failing C++ tests** for valid surface-class lookup, unknown surface fallback, bounded multiplier values, missing triangle index, non-track collision, null material and out-of-range index in `tests/realistic_driving_logic_test.cpp`.
- [ ] **Step 2: Compile/run the C++ test harness** with `c++ -std=c++17 -Isrc tests/realistic_driving_logic_test.cpp src/physics/realistic_surface_profile.cpp -o /tmp/realistic-driving-logic-test && /tmp/realistic-driving-logic-test`; confirm the new cases fail before implementation.
- [ ] **Step 3: Extend btKartRaycaster** to resolve the material from the same raycast result while preserving its current return contract and normal smoothing.
- [ ] **Step 4: Store and clear per-wheel materials** in btKart during wheel creation, reset, missed contact and track changes.
- [ ] **Step 5: Add the surface profile lookup** for asphalt/concrete, dirt, gravel and grass, with neutral fallback for unclassified materials.
- [ ] **Step 6: Run native compilation and physics smoke tests** for mixed asphalt/grass wheel contact and an object/other-kart contact.
- [ ] **Step 7: Commit Task 3** with the per-wheel surface patch.

### Task 4: Normal/Wet/Rainy conditions and grip state

**Files:**
- Modify upstream: `src/graphics/weather.hpp`, `src/graphics/weather.cpp`
- Create upstream: `src/physics/realistic_condition_state.hpp` and `src/physics/realistic_condition_state.cpp`
- Create overlay data: `assets/realistic/surface_profiles.xml`
- Create overlay data: weather/condition parameters in `assets/realistic/track_profiles.xml`
- Patch file: `patches/realistic-driving-mode/0003-condition-weather-integration.patch`

**Interfaces:**
- `RealisticConditionState` snapshots the race's selected condition, exposes active-rain and wetness values, and resets between races; its state/math API remains independent of Irrlicht and Bullet so it can be unit-tested.
- Normal uses wetness 0 and no forced rain.
- Wet uses a fixed wet-road starting value and no active rainfall requirement.
- Rainy enables active rain and advances a bounded wetness value using the fixed simulation time step.
- A condition snapshot is captured when the race starts; it is reset for the next race and does not carry water accumulation between races.
- Effective per-wheel grip = base surface grip × condition wetness modifier × tire profile modifier, clamped to documented safe bounds.

- [ ] **Step 1: Add deterministic condition-state tests** in `tests/realistic_driving_logic_test.cpp` for Normal, Wet, Rainy accumulation, reset, lower/upper wetness bounds and invalid condition fallback.
- [ ] **Step 2: Compile/run the C++ test harness** with `c++ -std=c++17 -Isrc tests/realistic_driving_logic_test.cpp src/physics/realistic_surface_profile.cpp src/physics/realistic_condition_state.cpp -o /tmp/realistic-driving-logic-test && /tmp/realistic-driving-logic-test`; confirm new cases fail before implementation.
- [ ] **Step 3: Implement the condition state** with fixed-step bounded wetness accumulation and a separate active-rain flag.
- [ ] **Step 4: Connect condition state to the existing weather manager** so the Rainy selection controls precipitation visuals/audio and Wet remains wet without active rainfall.
- [ ] **Step 5: Apply wetness grip modifiers only in Realistic mode**; Arcade retains original physics values.
- [ ] **Step 6: Verify the three presets** on one test track, including a new race after a Rainy race to confirm a dry Normal reset.
- [ ] **Step 7: Commit Task 4** with the condition/weather patch and surface data.

### Task 5: Realistic tires, chassis, engine, brakes and assists

**Files:**
- Modify upstream: `src/physics/btKart.hpp`, `src/physics/btKart.cpp`
- Modify upstream: `src/karts/kart.hpp`, `src/karts/kart.cpp`
- Create upstream: `src/karts/realistic_kart_profile.hpp` and `src/karts/realistic_kart_profile.cpp`
- Create overlay data: `assets/realistic/kart_profiles.xml`
- Patch file: `patches/realistic-driving-mode/0004-realistic-tire-and-drivetrain.patch`

**Interfaces:**
- `RealisticKartProfile::find(const std::string& kart_id)` returns a cached immutable profile; unknown IDs use a safe fallback and fail roster validation.
- `RealisticTireModel::calculateGrip(...)` is a pure function of wheel load, longitudinal/lateral demand, surface multiplier and wetness multiplier; Bullet applies the returned limit/scale in `btKart::updateFriction`.
- Realistic tire solver consumes per-wheel surface class, wetness factor, wheel suspension force, longitudinal impulse and lateral impulse; it enforces a combined grip ellipse/circle and a progressive transition into slip.
- Vehicle profile provides per-kart mass/center-of-mass tuning, suspension values, torque curve, drivetrain layout/torque split, gearing, brake balance and assist defaults.
- ABS and traction control are selectable Realistic-mode assists and disabled/enabled state is captured in the race config.
- Arcade calls the original code path and values unchanged.

- [ ] **Step 1: Add deterministic tire-model tests** in `tests/realistic_driving_logic_test.cpp` for grip cap, increasing slip, surface multiplier, wetness multiplier, low wheel load and zero/negative/invalid values.
- [ ] **Step 2: Compile/run the C++ test harness** with `c++ -std=c++17 -Isrc tests/realistic_driving_logic_test.cpp src/physics/realistic_surface_profile.cpp src/physics/realistic_condition_state.cpp src/physics/realistic_tire_model.cpp -o /tmp/realistic-driving-logic-test && /tmp/realistic-driving-logic-test`; confirm new cases fail before implementation.
- [ ] **Step 3: Implement progressive per-wheel combined-grip response** in `btKart::updateFriction`, using suspension force as wheel load and preserving the original path for Arcade.
- [ ] **Step 4: Implement weight-transfer-aware suspension tuning** through existing Bullet wheel forces, avoiding a second artificial transfer calculation.
- [ ] **Step 5: Implement per-kart engine/drivetrain/brake profile use** in `Kart::updateEnginePowerAndBrakes` and `Kart::applyEngineForce`; remove the fixed 40/60 split only from Realistic mode.
- [ ] **Step 6: Add optional ABS and traction-control assists** with bounded intervention and explicit off/on settings.
- [ ] **Step 7: Build and run controlled tests** for acceleration, coasting, braking, cornering, wheelspin, landing, mixed surfaces and wet grip.
- [ ] **Step 8: Run Arcade regression comparisons** on the same kart and track and confirm the Arcade path is unchanged.
- [ ] **Step 9: Commit Task 5** with the realistic physics patch and initial kart profile format.

### Task 6: Complete the 42-kart / 8-track content matrix

**Files:**
- Modify: `assets/realistic/kart_profiles.xml`
- Modify: `assets/realistic/track_profiles.xml`
- Modify: `assets/realistic/surface_profiles.xml`
- Modify: `scripts/validate-realistic-content.py`
- Modify: `tests/test_validate_realistic_content.py`
- Create: original additional kart asset folders under `assets/karts/<kart-id>/` only if the upstream inventory is below 42; the overlay script copies them into the correct upstream data paths
- Modify upstream: `src/states_screens/kart_selection.cpp` only if the audited 42-entry roster needs explicit Realistic-mode filtering
- Modify: `NOTICE.md` for new asset provenance and license records

**Interfaces:**
- Realistic mode's track picker shows the configured 8 tracks; Arcade retains the upstream full track list.
- The kart manifest has exactly 42 unique playable IDs, each resolving to a source kart asset and one valid physics profile.
- The track manifest has exactly 8 unique track IDs, each resolving to an existing track and defining Normal/Wet/Rainy condition support.
- Surface profile IDs resolve to material IDs/names found in the selected track set; unmatched surfaces use neutral fallback.
- Any new kart asset includes a source, license/permission record, author attribution where required and its physics profile.

- [ ] **Step 1: Audit the exact pinned 1.5 mobile asset archive** and record the upstream kart IDs, track IDs, license metadata and available surface material names.
- [ ] **Step 2: Select exactly 8 compatible tracks** covering the agreed surface/terrain cases; do not invent track IDs.
- [ ] **Step 3: Define the exact 42-kart roster** from audited source IDs and original licensed additions if needed; retain the original identities of included upstream karts.
- [ ] **Step 4: Tune and populate all 42 profiles** with individually valid data and class-based defaults.
- [ ] **Step 5: Populate each of the 8 track profiles** with Normal/Wet/Rainy settings and surface material mappings.
- [ ] **Step 6: Expand validator tests** to assert 42 unique karts, 8 unique tracks, 24 track-condition entries and all file/material references.
- [ ] **Step 7: Run both unit suites:** `python3 -m unittest discover -s tests -p 'test_*.py' -v` and `c++ -std=c++17 -Isrc tests/realistic_driving_logic_test.cpp src/physics/realistic_surface_profile.cpp src/physics/realistic_condition_state.cpp src/physics/realistic_tire_model.cpp -o /tmp/realistic-driving-logic-test && /tmp/realistic-driving-logic-test`; expected: all content and physics-logic tests pass.
- [ ] **Step 8: Commit Task 6** with validated roster, track manifest and attribution files.

### Task 7: Android build, device validation and release gate

**Files:**
- Modify: `docs/ROADMAP.md`
- Modify: `docs/BUILDING_ANDROID.md`
- Modify: `README.md`
- Create: `docs/testing/REALISTIC_MODE_TEST_REPORT.md`
- Modify: `.github/workflows/android-apk.yml` if additional test steps are needed

- [ ] **Step 1: Run the full validator, C++ logic tests and patch preflight** against the pinned upstream source.
- [ ] **Step 2: Run the native Android ARM64 build** with `bash scripts/build-android.sh`; expected: APK produced, signature verified and package ID/label checks pass.
- [ ] **Step 3: Install on the Infinix Note Edge** and test launch, race setup, Arcade race, Realistic race, mode/condition selection, pause, finish and exit.
- [ ] **Step 4: Run track-condition smoke coverage** for all 8 tracks × Normal/Wet/Rainy (24 combinations).
- [ ] **Step 5: Run kart-roster smoke coverage** for all 42 karts and verify each resolves to its correct profile; test a representative sample across all eight tracks.
- [ ] **Step 6: Record** frame-time percentiles, memory use, APK size, temperature after sustained races, crashes, visual issues and observed physics defects.
- [ ] **Step 7: Re-run the Arcade regression set** and verify the original mode remains unchanged.
- [ ] **Step 8: Update status documents** only with verified results; mark no feature complete merely because the build compiles.
- [ ] **Step 9: Commit Task 7** with the report and verified documentation updates.

---

## Task 1 execution notes

- **Ruling:** The repository is an integration/build wrapper, not a local upstream checkout. A direct local Git clone was blocked by this environment's DNS/network access, so implementation is committed through the connected GitHub branch and verified with local fixtures plus GitHub Actions. The actual upstream source is cloned and pinned by the Android CI script.
- **Ruling:** `--allow-missing` is temporary while the three Realistic XML manifests have not yet been populated from the audited upstream assets. It skips only when all three manifests are absent; a partial or malformed manifest set still fails. Task 6 must populate the real 42/8 manifests, after which Task 7 removes `--allow-missing`.

## Execution Order

Task 1 → Task 2 → Task 3 → Task 4 → Task 5 → Task 6 → Task 7.

Tasks 3 and 4 define the per-wheel material and condition inputs that Task 5's tire model consumes. The complete content manifest is built after the data schema is stable. Final device validation comes only after all 42 profiles and 8 tracks pass static validation.

## Risk notes

- The official mobile asset archive must be audited before selecting concrete kart and track IDs.
- The Bullet raycast result currently carries a triangle index only under some normal-smoothing conditions; the patch must preserve triangle indices and material lookup independently of whether normal smoothing is enabled.
- The official source patch is sensitive to the pinned upstream commit. Do not retarget hunks blindly if the pin changes.
- If a selected track has a surface that cannot be classified safely, use neutral grip and log the missing mapping; do not guess its material coefficient.
- If the 42-kart roster requires new assets, keep their provenance, licenses and source files in the repository before packaging.
- Physics numbers should be tuned through controlled tests; do not invent coefficients and call them realistic.
