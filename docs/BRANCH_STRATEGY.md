# Branch strategy

The branch layout keeps the default branch stable while letting build, rendering, content and QA work advance independently.

| Branch | Responsibility |
|---|---|
| `main` | stable integration, reproducible build and release-ready documentation |
| `develop` | shared integration branch for active work |
| `build/android-ci` | Android toolchain, Gradle/NDK integration and packaging |
| `graphics/mobile-renderer` | renderer, shaders, lighting, materials and mobile visual quality |
| `content/karts-tracks` | kart, character, track and environment assets |
| `qa/device-profiling` | compatibility, performance, stability and regression testing |
| `docs/project-documentation` | README, guides, roadmap and repository maintenance |

## Workflow

1. Start work on the branch that matches the change.
2. Keep each change focused and commit messages descriptive.
3. Merge completed work into `develop` for integration.
4. Run the Android build and relevant checks before promoting to `main`.
5. Keep `main` buildable; unfinished visual features should not be presented as complete.

## Pull requests

A pull request should state:

- What changed and why.
- Which upstream files or assets were affected.
- Whether the change affects Android, rendering, gameplay or memory use.
- What was tested, including device and graphics settings where applicable.
- Any license, attribution or asset-provenance changes.

## Current state

The initial branch set is created from the same documented foundation. Branch creation does not mean that the corresponding feature work is implemented yet.
