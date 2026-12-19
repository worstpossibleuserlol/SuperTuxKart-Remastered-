# Realistic driving mode

**Branch:** `physics/realistic-driving-mode`  
**Status:** Design approved — implementation plan awaiting review.

Realistic Driving Mode is an optional local-race physics profile supporting **8 selected tracks** and **42 playable karts**. Players choose **Normal** (dry), **Wet** (wet surface, no active rain required) or **Rainy** (active rain and accumulating surface wetness). Arcade remains the default and retains its original handling. The realistic profile builds on the existing Bullet-based four-wheel kart simulation and adds per-wheel surface response, progressive tire grip, wet/dry grip changes, weight transfer, configurable drivetrain/brakes, optional ABS/traction control and physics-driven audio/visual feedback.

See the [full approved design document](../superpowers/specs/2026-12-19-realistic-driving-mode-design.md) for upstream findings, scope, constraints, phased work and acceptance tests.

**First proof:** one kart, one controlled test track, dry asphalt, wet asphalt, dirt/gravel and grass, with repeatable Arcade-vs-Realistic comparisons on Android.
