# Realistic Driving Mode — Design

**Date:** 2026-12-19  
**Status:** Approved design; implementation plan ready for review  
**Project:** SuperTuxKart Remastered  
**Target:** Android ARM64, with the Infinix Note Edge as the first profiling device

## Intent

Add an optional, substantially more realistic driving experience to SuperTuxKart Remastered without removing the original arcade handling. Players choose **Arcade** or **Realistic** before a local race. Arcade remains the default and must retain its original handling, boosts, skidding behavior and overall game feel.

Realistic mode should make a kart feel like a small physical vehicle: tire grip depends on the surface and slip, the chassis responds to acceleration/braking/turning, the suspension follows uneven ground, and engine/brake behavior feels consistent. The goal is believable scaled kart physics—not a simulation of a full-size road car. The completed mode must support a curated roster of **42 playable karts** across **8 selected tracks**, with selectable Normal, Wet and Rainy track conditions.

## What players get

### 8-track and 42-kart scope

- The release scope is **8 curated tracks** selected from the pinned official 1.5 mobile asset set after a track and license audit. The eight tracks should collectively cover dry racing surfaces, mixed asphalt/grass contact, dirt/gravel, elevation changes, banked corners, bumps/jumps and at least one track with visible water or wet-weather scenery where available.
- The release scope is **42 playable kart entries**. Existing official karts and properly licensed original additions may be used to reach this total. Do not assume the upstream roster already contains 42; inventory it first and record every included kart ID and asset provenance.
- Each of the 42 karts must have a valid Realistic-mode vehicle profile: mass/inertia tuning, suspension, engine response, drivetrain/torque distribution, gearing, brake balance, tire grip defaults and supported assists. Profiles may inherit shared class defaults, but each kart must be individually validated and may override the shared values where its dimensions or intended behavior require it.
- The eight-track set and 42-kart roster must be available in local Realistic races. The track picker shows only these eight tracks while Realistic mode is selected; Arcade retains the complete original track and kart lists.

### Selectable track conditions

Players can choose one of three conditions before starting a supported local race:

| Setting | Weather and surface state | Realistic physics response |
|---|---|---|
| **Normal** | Dry surfaces and no active rainfall | Baseline dry grip and rolling resistance |
| **Wet** | Track is already wet; no active rainfall is required | Reduced grip, longer braking and increased slip sensitivity |
| **Rainy** | Active rainfall with wetness accumulating over time | Wet grip plus rain effects, spray and condition changes as the surface becomes wetter |

The selected condition must be reproducible for a race. Rainy mode may accumulate wetness over the race, but the same initial settings and deterministic weather timing must produce comparable tests. Arcade mode may show the selected weather visually, but its original driving physics must remain unchanged.

### Driving and tire behavior

- Progressive tire grip based on wheel load and the difference between where a tire is pointing and where it is travelling.
- A combined grip limit: hard acceleration, braking and cornering compete for the tire's available grip.
- Different dry grip and rolling behavior for asphalt, concrete, dirt, gravel, grass and other supported track materials.
- Wetness reduces grip progressively; standing water can add additional instability where a track explicitly supports it.
- Per-wheel surface contact so a kart straddling asphalt and grass does not receive one averaged surface value.
- More believable understeer, oversteer, wheelspin, braking distance and recovery when the player eases off the controls.

### Chassis and suspension

- Tune suspension stiffness, compression/rebound damping, travel and ride height for the chosen kart.
- Use the physics simulation's wheel loads to produce natural weight transfer under braking, acceleration and cornering.
- Improve wheel rotation, steering angle and suspension travel animation so the visual wheels follow the simulated wheels.
- Improve landing response and chassis settling after jumps and uneven track sections.
- Keep collisions and rescue behavior stable; cosmetic impact marks may be added later, but mechanical damage is not part of the first physics proof.

### Engine, drivetrain and braking

- Replace the current arcade-style acceleration curve in Realistic mode with a tunable engine torque curve and speed-dependent power delivery.
- Add a lightweight automatic transmission model first; manual shifting can be considered after the automatic model is validated.
- Make the drive layout and front/rear torque split configurable per kart instead of applying one fixed split to every kart.
- Apply brake force progressively and support configurable front/rear brake balance.
- Offer optional ABS and traction-control assists so players can choose more help or fewer assists.
- Keep nitro and fantasy power-ups out of the default Realistic race rules; a race setup option may enable them for mixed arcade events.

### Feedback and immersion

- Engine sound should follow simulated engine speed and gear changes rather than use only a decorative speed-based pitch pattern.
- Tire scrub, wheelspin, gravel/grass contact, wet-road spray and wind noise should respond to actual driving state.
- Add optional telemetry for speed, gear, engine RPM, assist status and tire slip in a developer/advanced HUD.
- Camera options may include the existing chase view plus cockpit/low chase views, subject to visibility and performance checks.

## Approaches considered

### A. Replace the vehicle physics with a new custom simulator

This would give full control over the driving model, but it would replace a large part of a working Bullet integration, increase regression risk and require re-validating kart contacts, collisions, track interactions, rewinds and Android behavior. It is not recommended.

### B. Extend the existing Bullet kart simulation with selectable profiles — selected

Keep the existing Bullet-based four-wheel vehicle and add a Realistic physics profile alongside the current Arcade profile. Use per-wheel contact information, surface grip parameters, a progressive tire model, configurable drivetrain/brakes and tuned suspension. This builds on the existing collision and suspension foundation while keeping Arcade behavior separate.

### C. Only retune the existing kart XML values

This is lower effort, but it cannot deliver the requested per-wheel surface response, progressive slip behavior, selectable assists or more believable drivetrain behavior by itself. It can be used for later tuning, but not as the complete feature.

**Selected approach:** B. It offers the best path to a meaningful realistic mode without rewriting the entire game physics layer.

## Findings from upstream SuperTuxKart 1.5

The design is grounded in the pinned upstream source used by this repository:

- `src/physics/btKart.cpp` contains the custom Bullet kart vehicle, wheel suspension update and per-wheel forward/sideways friction impulses. It already limits combined longitudinal/lateral tire impulses using each wheel's suspension force and `m_frictionSlip`.
- `src/karts/kart.cpp` creates four Bullet wheels and configures suspension stiffness, compression/rebound damping, travel, tire friction slip and roll influence from kart characteristics.
- `Kart::updatePhysics()` applies steering and updates skidding; `Kart::updateEnginePowerAndBrakes()` controls the arcade acceleration, braking and coasting behavior.
- `Kart::applyEngineForce()` currently distributes drive force using a fixed 40/60 front/rear split.
- `Kart::updateSliding()` contains a comment stating that terrain material is not currently available per wheel; its slope-grip calculation is already per wheel.
- `src/tracks/terrain_info.cpp` and `TerrainInfo` expose track surface/material information, but the current kart-level terrain query is not sufficient for mixed materials under individual wheels.
- The Android project uses the same native game simulation, so the physics work should avoid extra per-frame allocations and keep wheel-contact processing bounded.

These existing parts should be extended, not duplicated. Exact integration points and available triangle-to-material lookup APIs must be reconfirmed during implementation.

## Scope and sequencing

### Phase 1 — Realistic physics proof

Use one representative kart and one test track as a vertical slice. Add the mode switch and the minimum physics profile needed to compare the same course in Arcade and Realistic modes:

1. A race setup choice for Arcade/Realistic, defaulting to Arcade.
2. A separate Realistic configuration/profile so Arcade constants and code paths stay unchanged.
3. Per-wheel contact surface identification with safe fallback for non-track/unknown contacts.
4. Per-surface grip multipliers and a wetness modifier, initially for dry asphalt, wet asphalt, dirt, gravel and grass.
5. Progressive tire slip/grip response with a combined longitudinal/lateral grip budget.
6. Tuned suspension and wheel-load response, then engine/brake curves for one kart.
7. A small optional telemetry panel for debugging speed, gear, RPM, surface and slip.
8. Repeatable handling tests and an Android device performance check.

### Phase 2 — Expand vehicle and track coverage to the approved scope

- Audit the pinned official 1.5 asset package and choose the eight-track set; record each track ID and its surface/terrain coverage.
- Audit the available kart IDs and asset licenses; build the 42-entry release roster, adding original licensed content only where needed.
- Add a track-condition profile and test tags for Normal, Wet and Rainy to each of the eight supported tracks.
- Add an individually addressable Realistic vehicle profile for all 42 karts, with class defaults and per-kart overrides.
- Validate every kart on representative handling tests and ensure every selected track loads with all three conditions.
- Add per-kart engine torque curves, drivetrain layout, torque split, gearing and brake balance.
- Tune different kart classes rather than forcing every kart to share one handling setup.
- Add ABS and traction-control assists with clear in-game settings.
- Validate jumps, landings, steep surfaces, banked corners and mixed-surface transitions.

### Phase 3 — Complete the driving experience

- Upgrade RPM/gear-aware engine sound and surface-specific tire audio.
- Add wheelspin, tire scrub, dirt/gravel spray and wet-road effects driven by actual wheel state.
- Add optional camera/HUD choices and cosmetic impact marks.
- Profile and tune AI driving behavior under Realistic mode before enabling it for AI-heavy races.

## Goals

- The final Realistic-mode release scope contains exactly 8 selected tracks and 42 selectable karts.
- Every selected track supports Normal, Wet and Rainy conditions.
- Every selected kart has an audited and validated Realistic-mode physics profile.
- Arcade remains the default and retains its existing handling.
- Realistic mode has understandable, consistent and testable physics.
- Tire grip responds to individual wheel contact, surface and wetness.
- Suspension, weight transfer, acceleration, braking and steering interact coherently.
- All physics behavior remains usable on Android ARM64.
- Players can choose driver assists rather than being forced into one difficulty.

## Track selection behavior

When Realistic mode is selected, the local track picker exposes the curated eight-track set only. When Arcade mode is selected, the original track picker and complete upstream content list remain unchanged. Kart selection exposes the approved 42-entry Realistic roster; any original additional karts are also available in Arcade only if separately approved and integrated without changing existing entries.

## Non-goals for the first proof

- Replacing Bullet or rewriting the whole physics engine.
- Full-size car simulation, clutch simulation or a costly motorsport tire solver.
- Mechanical tire wear, heat cycles, punctures or engine failures.
- Network/multiplayer Realistic mode. Start with local races; consider network support only after deterministic behavior and compatibility are proven.
- Changing the original game modes, tracks, characters, kart identities or Arcade handling.
- Claiming real-world accuracy without repeatable comparison tests and measured tuning.

## Technical constraints

- Use the pinned upstream SuperTuxKart 1.5 source and its existing Bullet integration.
- Preserve Arcade behavior through separate mode-specific code/configuration, not by changing shared defaults.
- Use a fixed physics time step and avoid frame-rate-dependent forces.
- Use existing wheel contact data and bounded per-wheel surface lookup; avoid expensive whole-track searches every render frame.
- Unknown or unsupported surface materials must fall back to neutral grip, not zero grip.
- Weather modifiers must be explicit, bounded and deterministic for the selected race conditions.
- Do not assume full car or motorsport tire accuracy; tune for believable scaled kart behavior.
- Profile CPU time, memory and sustained frame pacing on physical Android hardware. The performance target is at least 30 FPS with a stretch goal of 60 FPS, subject to actual profiling.

## Acceptance criteria

- [ ] The race setup exposes Arcade and Realistic modes; Arcade is selected by default.
- [ ] The Realistic-mode content set contains 8 selected tracks and 42 selectable karts.
- [ ] Each of the 8 tracks can start in Normal, Wet and Rainy conditions.
- [ ] All 42 karts have valid individually addressable Realistic physics profiles and pass the roster validation check.
- [ ] The Normal/Wet/Rainy setting is saved for race setup, displayed clearly before the race, and applied consistently to all supported tracks.
- [ ] Rainy condition includes active precipitation and a wetness state; Wet condition uses wet surfaces without requiring active rain; Normal remains dry.
- [ ] The same kart and track retain the original Arcade handling within a repeatable baseline comparison.
- [ ] Realistic mode can distinguish each wheel's current supported contact surface.
- [ ] A kart with two wheels on asphalt and two on grass receives a blended response from its individual wheel contacts, not one kart-wide material value.
- [ ] Dry and wet asphalt produce measurably different grip in a controlled test, with smooth transitions and no sudden binary grip switch.
- [ ] Combined braking/cornering/acceleration remains within the configured tire grip envelope.
- [ ] Suspension and chassis motion respond coherently to braking, acceleration, cornering and track bumps.
- [ ] Acceleration, coasting and braking are smooth and do not introduce unstable oscillation, speed exploits or uncontrollable reversals.
- [ ] Optional ABS and traction control can be enabled/disabled without changing Arcade mode.
- [ ] Unknown track surfaces safely use neutral fallback behavior.
- [ ] The feature builds for Android ARM64 and passes a physical-device race smoke test.
- [ ] Frame time, memory use, stability and temperature are recorded for the test track on the target device.

## Test plan

Use repeatable scenarios on a controlled test track, then run the full approved content matrix:

- Verify that all 8 selected tracks load in Normal, Wet and Rainy conditions (24 track-condition combinations).
- Verify that all 42 kart IDs resolve to one valid physics profile (42 profile checks).
- Run a representative handling smoke test with each kart on at least one standard test track; run full track-specific combinations on the eight-track set.
- Test all three condition selectors from race setup, including changing selections between races and confirming the next race receives the new choice.

Run these repeatable scenarios on the controlled test track:

1. Normal condition on flat dry asphalt: standing start, acceleration, straight-line braking and coasting.
2. Constant-radius corner: compare understeer and oversteer as speed and steering input change.
3. Mixed surface: left/right or front/rear wheels contacting asphalt and grass simultaneously.
4. Wet condition on wet asphalt: repeat the dry tests under a fixed wetness setting, without active rainfall.
5. Rainy condition: verify active rain, wetness accumulation, tire spray and changing grip over a repeatable race timeline.
6. Dirt/gravel: acceleration, braking and corner exit with visible but controllable slip.
7. Suspension: repeated bumps, a small jump, landing and chassis settling.
8. Assist comparison: repeat a low-grip corner with ABS/traction control on and off.
9. Arcade regression: run the same track in Arcade mode and compare handling against the baseline.

Record mode, kart, track, surface/weather settings, frame time, average and worst frame time, memory, device temperature and observed physics issues. Do not publish numeric performance or real-world accuracy claims unless those results were actually measured.

## Licensing and attribution

Use the upstream SuperTuxKart and Bullet code under their existing license obligations. New models, sounds and textures must be original or properly licensed and recorded in the project's asset provenance/notice documents.


## Approved content and condition decision

The user approved the design with the following scope additions on 2026-12-19:

- Final Realistic-mode content set: **8 tracks** and **42 playable karts**.
- User-selectable conditions: **Normal**, **Wet** and **Rainy**.
- Wet means an already-wet road with no requirement for active rainfall; Rainy means active rainfall and a wetness state that can build during the race; Normal means dry conditions.
- Arcade mode stays available and its physics behavior remains unchanged.

The actual eight track IDs and 42 kart IDs must be chosen only after auditing the pinned upstream 1.5 assets and their licenses. Do not invent or assume those IDs.
