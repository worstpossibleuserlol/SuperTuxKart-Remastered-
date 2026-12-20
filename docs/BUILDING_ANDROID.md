# Android build guide

This project builds a separate ARM64 Android package from the upstream SuperTuxKart 1.5 source. The current pipeline is a **baseline build**, not the finished graphics remaster.

## GitHub Actions

The workflow is [Android APK](../.github/workflows/android-apk.yml).

1. Open the repository's **Actions** tab.
2. Select **Android APK**.
3. Choose **Run workflow** on the branch you want to build.
4. Open the completed run and download the `SuperTuxKart-Remastered-Android-APK` artifact.

Build-related pushes to the configured branches also run the workflow automatically. Markdown-only documentation changes do not.

The workflow uses a short-lived CI signing key generated during each run. This is suitable for installing and testing the APK. Because the key is temporary, a later CI build cannot update an APK signed by an earlier run. A public release needs a persistent signing key stored in GitHub Actions Secrets; the key file and passwords must never be committed.

## What the build downloads

The script pins matching upstream components and verifies the downloaded archives by SHA-256:

| Component | Pinned version |
|---|---|
| SuperTuxKart source | tag `1.5`, commit `1fb491f507216c5d181ccd85f29ff08eca003827` |
| Official mobile assets | release `1.5`, full assets archive |
| Android dependency sources | release `1.5` |
| Android NDK | `28.1.13356709` |
| Android target SDK | `35` |

The full asset archive and dependency bundle are downloaded during the build and are not checked into this repository. The upstream 1.5 dependency archive omits `libadrenotools`, although its ARM64 build script requires it; the project build script fetches the pinned source revision `8fae8ce254dfc1344527e05301e43f37dea2df80` and verifies the checkout before continuing.

The launcher uses the supplied artwork at `assets/branding/supertuxkart-remastered-icon.png`. The build installs it as the beta launcher icon and generates a transparent adaptive-icon foreground so the same branding is used by legacy and adaptive Android launchers.

## Local build environment

The upstream Android build scripts are designed for Linux. Use a Linux environment with:

- Git, curl, unzip and xz/tar.
- Java 17 or a compatible JDK.
- Android SDK Platform 35 and Build Tools 35.0.0.
- Android NDK 28.1.13356709.
- CMake, Meson, Make, Autoconf, Automake, Bison and Flex.
- ImageMagick, pngquant, optipng, advancecomp, libjpeg tools and vorbis-tools.
- Python 3 with the `packaging` and `mako` modules.

Set `ANDROID_HOME` to the SDK directory. The build script expects the NDK at `$ANDROID_HOME/ndk/28.1.13356709`.

On Ubuntu, the system packages can be installed with:

```bash
sudo apt-get update
sudo apt-get install -y \
  autoconf automake bison flex make python3 python3-pip python3-venv \
  imagemagick cmake meson vorbis-tools pngquant advancecomp \
  libjpeg-progs optipng xz-utils yasm unzip curl git
python3 -m venv .venv
. .venv/bin/activate
pip install packaging mako
```

Install Android SDK Platform 35, Build Tools 35.0.0 and NDK 28.1.13356709 through Android Studio's SDK Manager or `sdkmanager`.

Then run:

```bash
export ANDROID_HOME="$HOME/Android/Sdk"
bash scripts/build-android.sh
```

The generated APK and its SHA-256 checksum are placed in `dist/`.

## Build configuration

The Android integration also adds persistent Sprint/Standard/Endurance quick-race presets, an opt-in speed/FPS/time telemetry HUD, and a direct touch-controls settings shortcut. STK's existing ghost-replay race and live time-difference display are retained; its existing seven-level graphics settings remain available.

The current script builds:

- ABI: `arm64-v8a` only.
- Build variant: optimized beta/release configuration.
- App label: `SuperTuxKart Remastered`.
- Package ID: `org.supertuxkart.remastered`.
- Game version and asset set: upstream `1.5`.
- Texture processing: up to 2048 px in the initial baseline asset pass.

The application ID is different from the upstream package ID so both apps can be installed side by side.

## Troubleshooting

- **NDK not found:** confirm the exact directory `$ANDROID_HOME/ndk/28.1.13356709` exists.
- **Asset validation fails:** do not mix source and asset versions. The script pins both to 1.5 and checks archive hashes.
- **Missing build tools:** install Android SDK Build Tools 35.0.0.
- **APK package ID is wrong:** the script patches the upstream beta app identity before building and then validates the resulting APK.
- **Launcher icon is unchanged:** confirm the latest build includes `assets/branding/supertuxkart-remastered-icon.png`; the script copies it into the upstream Android icon inputs before `make.sh` generates launcher resources.
- **Build fails after an upstream change:** inspect the Actions log first; update the pinned tag, commit and archive hashes together only after validating a matching upstream release.

## Important limitation

An APK that compiles successfully proves the build chain works. It does not prove the game runs correctly on a physical phone, meets a frame-rate target, or contains the planned new graphics. Those require installation, gameplay, stability, heat and frame-time testing on real devices.
