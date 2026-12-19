# Realistic-mode asset manifests

This folder contains project-owned XML profile manifests consumed by the Android build overlay and validated before asset generation.

**Current state:** the schemas and validator are in place, but the final manifests are intentionally not populated yet. The official SuperTuxKart 1.5 mobile asset archive must first be audited so the project does not invent kart or track identifiers.

## Required files

- `kart_profiles.xml`: exactly 42 unique kart IDs. Each entry references a real asset directory under the extracted asset archive and supplies a Realistic-mode physics profile.
- `track_profiles.xml`: exactly 8 unique track IDs. Every track defines Normal, Wet and Rainy conditions.
- `surface_profiles.xml`: supported surface grip multipliers, including a neutral fallback.

## Kart profile shape

```xml
<realistic-karts version="1">
  <kart id="audited-kart-id" asset="karts/audited-kart-id" class="standard">
    <physics
      mass="..."
      center-of-mass-y="..."
      suspension-stiffness="..."
      suspension-damping="..."
      suspension-travel="..."
      torque="..."
      redline-rpm="..."
      brake-balance="..."
      tire-grip="..."
      drivetrain="4wd"
      front-torque-split="0.4" />
  </kart>
</realistic-karts>
```

Supported drivetrain values are `fwd`, `rwd` and `4wd`. Front torque split is 1.0 for FWD and 0.0 for RWD. The remaining values must be tuned from measured/in-game behavior and valid kart characteristics; do not copy a generic number into all 42 profiles and call them tuned.

## Track condition shape

```xml
<realistic-tracks version="1">
  <track id="audited-track-id" asset="tracks/audited-track-id">
    <condition id="normal" wetness="0" active-rain="false" />
    <condition id="wet" wetness="..." active-rain="false" />
    <condition id="rainy" wetness="..." active-rain="true" wetness-rate="..." />
  </track>
</realistic-tracks>
```

- **Normal:** dry, zero wetness, no active rainfall.
- **Wet:** wet surface, positive wetness, no active rainfall.
- **Rainy:** active rainfall, an initial wetness and a positive wetness accumulation rate.

Wetness values and accumulation rates are design parameters to tune and verify in-game. The validator enforces structure and safe numeric ranges, not real-world calibration.

## Surface shape

```xml
<surface-profiles version="1">
  <surface id="asphalt" grip="..." />
  <surface id="concrete" grip="..." />
  <surface id="dirt" grip="..." />
  <surface id="gravel" grip="..." />
  <surface id="grass" grip="..." />
  <surface id="neutral" grip="1.0" />
</surface-profiles>
```

Grip values are bounded multipliers. The neutral surface is required for unknown/non-track contacts; do not map an unknown surface to zero grip.

## Validation

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/validate-realistic-content.py \
  --data-dir assets/realistic \
  --asset-root /path/to/extracted/stk-assets-full
```

The intermediate baseline build passes `--allow-missing` until all three production manifests are added. If any manifest exists, the validator requires the complete set and validates all references; partial or malformed manifests always fail. Before release, remove `--allow-missing` from the Android build.

## Asset identity and licensing

Kart/track IDs must come from the pinned 1.5 assets. A new kart may only be added when its model, textures, icon, animation and attribution are original or properly licensed. Keep a provenance entry in `NOTICE.md`. The overlay script refuses to overwrite an existing upstream kart directory.
