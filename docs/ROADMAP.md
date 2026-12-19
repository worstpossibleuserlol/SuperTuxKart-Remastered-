# Roadmap

This roadmap separates work that is planned from work that has been implemented and verified. A milestone is not complete just because its documentation or build script exists.

## 0 — Android foundation

**Goal:** create a reproducible Android ARM64 build that installs separately from the original game.

- [x] Expand the repository documentation and define a branch strategy.
- [x] Add a pinned Android build script and GitHub Actions workflow.
- [ ] Get the first CI APK build to pass.
- [ ] Install the APK on a physical ARM64 Android device.
- [ ] Verify launch, menus, touch controls, one race and clean exit.
- [ ] Record APK size, memory use, frame pacing and device temperature.

**Exit condition:** a verified baseline APK and a short device-test report.

## 1 — One-track / one-kart visual proof

**Goal:** prove that a visual overhaul can be delivered without destabilizing the game.

- [ ] Select one representative track and one kart.
- [ ] Create a repeatable asset import and validation process.
- [ ] Upgrade the kart's body, paint, wheels, tires, glass and materials.
- [ ] Upgrade the selected track's road, terrain, vegetation and scenery.
- [ ] Keep original identities and gameplay behavior recognizable.
- [ ] Compare frame time, memory and visual quality against the baseline.

**Exit condition:** a playable Android demonstration with before/after evidence and measured performance.

## 2 — Full asset overhaul

- [ ] Apply the validated workflow to the remaining original karts.
- [ ] Upgrade character models, materials and animations.
- [ ] Upgrade track surfaces, scenery, buildings and vegetation.
- [ ] Use PBR-style material maps where the Android renderer supports them.
- [ ] Add appropriate levels of detail and texture mipmaps.
- [ ] Stream or load assets by scene rather than keeping every high-resolution asset resident.

**Exit condition:** all selected original content is upgraded and tested for memory and frame-time regressions.

## 3 — Lighting, weather and environment

- [ ] Profile the existing Android renderer before enabling expensive effects.
- [ ] Improve sunlight, ambient lighting and atmospheric depth.
- [ ] Tune shadow quality and distance for mobile performance.
- [ ] Expand weather presentation: clear, cloudy, fog, drizzle, rain and storms.
- [ ] Add suitable snow conditions on selected tracks.
- [ ] Improve water response, reflections and waves.
- [ ] Add conditional post-rain rainbow effects where the lighting and weather support them.

**Exit condition:** effects are configurable, visually coherent and validated on the target device.

## 4 — Original content expansion

- [ ] Design at least four original additional karts for the first expansion.
- [ ] Keep new designs original and avoid unlicensed brand or character likenesses.
- [ ] Validate collision, animation, kart balance and track compatibility.
- [ ] Track asset provenance and license information.

**Exit condition:** new content is integrated, credited and playable.

## 5 — Release validation

- [ ] Test installation and upgrades with a persistent release signing key.
- [ ] Test low, medium and high graphics presets.
- [ ] Test sustained races, multiple tracks and weather conditions.
- [ ] Check memory, storage, crashes, heat and frame pacing.
- [ ] Publish reproducible build information, known issues and checksums.

**Exit condition:** a release candidate backed by device-test results.

---

## Current Android visual preset work

The Android build now installs a first-run, memory-scaled quality profile. On devices reporting at least 6 GB of system RAM, it prefers the Vulkan renderer (the upstream device-creation path falls back to the default OpenGL renderer if Vulkan cannot initialize). Vulkan enables the engine's dynamic-light/PBR path when the Android API supports it, alongside full specular image-based lighting, screen-space reflections, SSAO, bloom, glow, MLAA, 16x anisotropic filtering, geometry level 4, high-definition textures, and 1024 shadow maps. The 4–6 GB tier uses reduced geometry, 4x anisotropic filtering and 512 shadow maps; lower-memory devices keep conservative settings. The Android asset pipeline now retains up to 2048px source textures with higher JPEG/PNG encoding quality, while runtime texture-size limits prevent lower-memory GPUs from loading full-resolution versions.

These are renderer settings, not a completed asset remake. Forza Horizon 6 is a visual direction only: the project must still build original vehicle/track materials and scenery, prove the changes on the target Mali device, and measure frame pacing, memory and temperature. Ray tracing and proprietary Forza assets are not assumed or copied.

## Performance principles

- Optimize measured bottlenecks, not assumptions.
- Prefer LOD and culling over drawing distant high-detail objects.
- Use texture mipmaps and stream large assets.
- Avoid keeping every 2K/4K texture in GPU memory at once.
- Make expensive shadows, reflections and weather effects scalable.
- Preserve stable gameplay and control responsiveness before adding visual effects.
- Never label an FPS target as achieved without a recorded device test.


## Gameplay and quality-of-life expansion

These are planned additions alongside the visual overhaul. They are designed to improve replay value and mobile usability without changing the core kart-racing feel.

- [ ] **Time-trial ghosts:** save personal-best laps, show a translucent replay ghost and compare split times.
- [ ] **Replay and photo mode:** review completed races with camera presets, a free camera and clean screenshot framing.
- [ ] **Custom race events:** configure laps, AI count/difficulty, grid size, track direction where supported, time of day and weather.
- [ ] **Touch HUD editor:** move, resize and adjust opacity for touch controls; tune steering sensitivity and HUD scale.
- [ ] **Controller support:** support remapping for supported external gamepads and remember per-device layouts.
- [ ] **Graphics presets:** provide performance, balanced and quality profiles with manual overrides for shadows, reflections, weather and render scale.
- [ ] **Performance overlay:** expose optional frame-time, memory and graphics-preset information for development and troubleshooting.

All items above are **planned**. Each must receive implementation tests and Android device validation before being marked complete.

## Visual quality direction

The reference is premium racing-game presentation: detailed vehicle materials, convincing road surfaces, layered scenery, controlled sunlight, soft shadows, reflective wet roads and atmospheric weather. The practical Android implementation should use supported GLES/mobile techniques, LOD, mipmaps, streaming and quality tiers. Do not assume ray tracing, PC-only upscalers or desktop renderer features are available on the target Mali GPU.
