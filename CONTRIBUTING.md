# Contributing

Thanks for helping improve SuperTuxKart Remastered.

## Before changing code or assets

- Read the [roadmap](docs/ROADMAP.md) and [branch strategy](docs/BRANCH_STRATEGY.md).
- Check the upstream SuperTuxKart source before changing shared engine behavior.
- Keep the original game's gameplay and identities intact unless a change is explicitly approved.
- Do not add assets without recording their author, source and license.
- Do not commit generated build output, large downloaded upstream archives, signing keys or passwords.

## Make focused changes

- Use the branch that matches the work.
- Prefer small, reviewable commits.
- Explain performance trade-offs for renderer changes.
- Keep mobile memory use in mind; package size and runtime memory are different budgets.
- Use LOD, mipmaps and streaming rather than loading every high-resolution asset at once.

## Testing and reporting

State exactly what was tested. For Android changes, include the ABI, Android version, device/GPU, graphics settings and observed behavior where available.

Do not claim a feature or performance target is verified unless it was tested. A successful compilation is not a substitute for a real-device gameplay test.

## Pull requests

Use the pull request template. Include screenshots or short recordings for visible changes, and provide before/after comparisons when changing graphics. Remove private information from logs and screenshots before posting.
