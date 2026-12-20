# Mobile feature suite

## Included in the Android source overlay

- **Quick race presets:** Sprint (3 laps / 4 total karts), Classic (4 / 8) and Endurance (8 / 12). The selected preset feeds the existing normal-race lap and AI-kart settings. The standard track-info screen remains available for per-race changes.
- **Touch Control Editor:** the existing Android touch settings dialog is given a clearer entry name. It already supports touch-button visibility, size, inversion, deadzone, steering sensitivity, auto-acceleration, and supported accelerometer/gyroscope input.
- **Performance overlay:** when the existing FPS display is enabled, it also shows an estimated milliseconds-per-frame value derived from current FPS. This is not a GPU timer or percentile frame-time capture.
- **Personal-best ghost browsing:** the replay selector starts with best-time filtering enabled. Existing replay recording and replay comparison remain available.
- **Graphics improvements:** Android CI packages source textures up to 2048px; the runtime still applies device/GPU texture limits. High-memory Android devices use a 90% render-scale default for additional sustained frame-time headroom, with the existing quality presets retained.

## Existing upstream systems reused

SuperTuxKart already provides graphics presets, touch-device settings, an FPS display, replay recording, best-time filtering and per-track AI/lap setup. The overlay improves defaults and discoverability rather than duplicating those systems.

## Explicit limitations

- The touch editor exposes upstream scale and sensitivity controls; this patch does not add arbitrary drag-and-drop button placement or a separate alpha slider.
- Frame time is estimated as `1000 / current FPS`; it is not a hardware GPU timestamp.
- Quick-race presets currently configure local normal races only.
- Higher-resolution source textures are not all kept in GPU memory at full resolution; runtime GPU/device caps still apply.
- The full PBR model/track art overhaul, expanded weather systems and large Realistic Driving Mode content scope remain separate work.
