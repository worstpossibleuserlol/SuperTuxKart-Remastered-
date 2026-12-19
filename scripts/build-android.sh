#!/usr/bin/env bash
set -Eeuo pipefail

# Builds the official SuperTuxKart 1.5 Android source as a separate
# "SuperTuxKart Remastered" package. This is the baseline build pipeline;
# it does not yet apply the planned graphics overhaul.

readonly UPSTREAM_TAG="${STK_UPSTREAM_TAG:-1.5}"
readonly UPSTREAM_COMMIT="1fb491f507216c5d181ccd85f29ff08eca003827"
readonly ASSET_URL="https://github.com/supertuxkart/stk-assets-mobile/releases/download/1.5/stk-assets-full.zip"
readonly ASSET_SHA256="1799c72e40e777a4090b5392ad76678cf9bf1fb2666a752a55e8c312e434ab2b"
readonly DEPS_URL="https://github.com/supertuxkart/dependencies/releases/download/1.5/dependencies-android-src.tar.xz"
readonly DEPS_SHA256="961793e4190951c7503c7f5a37efa88ea5346918c48bf8c31c57276d629dde79"
readonly ADRENOTOOLS_COMMIT="8fae8ce254dfc1344527e05301e43f37dea2df80"
readonly NDK_VERSION="28.1.13356709"
readonly ANDROID_TARGET="35"

readonly REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly TEMP_ROOT="${RUNNER_TEMP:-${TMPDIR:-/tmp}}"
readonly BUILD_ROOT="${STK_BUILD_ROOT:-$TEMP_ROOT/stk-remastered-build}"
readonly STK_ROOT="$BUILD_ROOT/stk-code"
readonly ANDROID_DIR="$STK_ROOT/android"
readonly DOWNLOAD_DIR="$BUILD_ROOT/downloads"
readonly ARTIFACT_DIR="${GITHUB_WORKSPACE:-$REPO_ROOT}/dist"
readonly ICON_SOURCE="$REPO_ROOT/assets/branding/supertuxkart-remastered-icon.png"

log() { printf '\n[stk-remastered] %s\n' "$*"; }
fail() { printf '\n[stk-remastered] ERROR: %s\n' "$*" >&2; exit 1; }
require_cmd() { command -v "$1" >/dev/null 2>&1 || fail "Missing required command: $1"; }

for command_name in git curl sha256sum tar unzip python3 cmake make keytool; do
  require_cmd "$command_name"
done

SDK_PATH="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
[[ -n "$SDK_PATH" && -d "$SDK_PATH" ]] || fail "ANDROID_HOME or ANDROID_SDK_ROOT must point to an installed Android SDK."
[[ -d "$SDK_PATH/ndk/$NDK_VERSION" ]] || fail "Android NDK $NDK_VERSION is missing under $SDK_PATH/ndk."

rm -rf "$BUILD_ROOT"
mkdir -p "$DOWNLOAD_DIR" "$ARTIFACT_DIR"

log "Cloning upstream SuperTuxKart source at tag $UPSTREAM_TAG"
git clone --depth 1 --branch "$UPSTREAM_TAG" https://github.com/supertuxkart/stk-code.git "$STK_ROOT"
actual_commit="$(git -C "$STK_ROOT" rev-parse HEAD)"
[[ "$actual_commit" == "$UPSTREAM_COMMIT" ]] || fail "Upstream tag resolved to $actual_commit, expected pinned commit $UPSTREAM_COMMIT."

log "Downloading the matching official mobile assets"
curl --fail --location --retry 3 --retry-delay 2 "$ASSET_URL" -o "$DOWNLOAD_DIR/stk-assets-full.zip"
echo "$ASSET_SHA256  $DOWNLOAD_DIR/stk-assets-full.zip" | sha256sum --check -

mkdir -p "$BUILD_ROOT/stk-assets"
unzip -q "$DOWNLOAD_DIR/stk-assets-full.zip" -d "$BUILD_ROOT/stk-assets"
ASSET_ROOT="$BUILD_ROOT/stk-assets"
if [[ ! -d "$ASSET_ROOT/tracks" ]]; then
  tracks_dir="$(find "$ASSET_ROOT" -type d -name tracks -print -quit)"
  [[ -n "$tracks_dir" ]] || fail "Could not find the tracks directory in the official assets archive."
  ASSET_ROOT="${tracks_dir%/tracks}"
fi
[[ -d "$ASSET_ROOT/karts" && -d "$ASSET_ROOT/tracks" ]] || fail "The extracted assets are missing karts or tracks."

log "Applying the pinned Realistic-mode source overlay"
bash "$REPO_ROOT/scripts/apply-upstream-patches.sh" "$STK_ROOT" "$REPO_ROOT" "$ASSET_ROOT"

log "Validating Realistic-mode manifests before asset generation"
python3 "$REPO_ROOT/scripts/validate-realistic-content.py" \
  --data-dir "$REPO_ROOT/assets/realistic" \
  --asset-root "$ASSET_ROOT" \
  --allow-missing

log "Downloading matching Android dependency sources"
curl --fail --location --retry 3 --retry-delay 2 "$DEPS_URL" -o "$DOWNLOAD_DIR/dependencies-android-src.tar.xz"
echo "$DEPS_SHA256  $DOWNLOAD_DIR/dependencies-android-src.tar.xz" | sha256sum --check -
mkdir -p "$STK_ROOT/lib"
tar -xJf "$DOWNLOAD_DIR/dependencies-android-src.tar.xz" -C "$STK_ROOT/lib"

log "Disabling optional SDL Adreno custom-driver injection"
python3 "$REPO_ROOT/scripts/prepare-upstream-android.py" --patch-sdl-vulkan \
  "$STK_ROOT/lib/sdl2/src/video/android/SDL_androidvulkan.c"

# The upstream 1.5 Android dependency archive omits libadrenotools even though
# android/make_deps.sh requires it for every ARM64 build. Fetch the exact source
# revision expected by this build instead of allowing make_deps.sh to continue
# after a failed local clone.
if [[ ! -f "$STK_ROOT/lib/libadrenotools/CMakeLists.txt" ]]; then
  [[ ! -e "$STK_ROOT/lib/libadrenotools" ]] || fail "The extracted libadrenotools path exists but is incomplete."
  log "Fetching the missing pinned libadrenotools Android dependency"
  git clone --no-checkout https://github.com/bylaws/libadrenotools.git "$STK_ROOT/lib/libadrenotools"
  git -C "$STK_ROOT/lib/libadrenotools" checkout --detach "$ADRENOTOOLS_COMMIT"
  actual_adrenotools_commit="$(git -C "$STK_ROOT/lib/libadrenotools" rev-parse HEAD)"
  [[ "$actual_adrenotools_commit" == "$ADRENOTOOLS_COMMIT" ]] || fail "libadrenotools resolved to $actual_adrenotools_commit, expected $ADRENOTOOLS_COMMIT."
  [[ -f "$STK_ROOT/lib/libadrenotools/.gitmodules" ]] || fail "Pinned libadrenotools source is missing its submodule manifest."
fi

log "Setting a unique app label and package ID"
MAKE_SCRIPT="$ANDROID_DIR/make.sh"
sed -i \
  -e 's|^export APP_NAME_BETA=.*|export APP_NAME_BETA="SuperTuxKart Remastered"|' \
  -e 's|^export PACKAGE_NAME_BETA=.*|export PACKAGE_NAME_BETA="org.supertuxkart.remastered"|' \
  -e 's|^export PACKAGE_CLASS_NAME_BETA=.*|export PACKAGE_CLASS_NAME_BETA="org/supertuxkart/remastered"|' \
  -e 's|^export APP_DIR_NAME_BETA=.*|export APP_DIR_NAME_BETA="supertuxkart-remastered"|' \
  "$MAKE_SCRIPT"

grep -q 'export PACKAGE_NAME_BETA="org.supertuxkart.remastered"' "$MAKE_SCRIPT" || fail "Could not apply the Remastered package ID."

log "Installing the supplied SuperTuxKart Remastered launcher icon"
[[ -s "$ICON_SOURCE" ]] || fail "The project launcher icon is missing: $ICON_SOURCE"
cp "$ICON_SOURCE" "$ANDROID_DIR/icon-dbg.png"
if command -v magick >/dev/null 2>&1; then
  IMAGE_TOOL="magick"
elif command -v convert >/dev/null 2>&1; then
  IMAGE_TOOL="convert"
else
  fail "ImageMagick is required to generate the adaptive launcher icon."
fi
"$IMAGE_TOOL" "$ICON_SOURCE" \
  -fuzz 2% -transparent white -resize 72% \
  -gravity center -background none -extent 256x256 \
  "$ANDROID_DIR/icon_adaptive_fg-dbg.png"
legacy_icon_size="$("$IMAGE_TOOL" "$ANDROID_DIR/icon-dbg.png" -format '%wx%h' info:)"
adaptive_icon_size="$("$IMAGE_TOOL" "$ANDROID_DIR/icon_adaptive_fg-dbg.png" -format '%wx%h' info:)"
[[ "$legacy_icon_size" == "256x256" ]] || fail "Unexpected legacy launcher icon size: $legacy_icon_size"
[[ "$adaptive_icon_size" == "256x256" ]] || fail "Unexpected adaptive launcher foreground size: $adaptive_icon_size"
cmp -s "$ICON_SOURCE" "$ANDROID_DIR/icon-dbg.png" || fail "The legacy launcher icon does not match the supplied artwork."

log "Generating Android assets"
cd "$ANDROID_DIR"
export SDK_PATH
export NDK_PATH="$SDK_PATH/ndk"
export STK_NDK_VERSION="$NDK_VERSION"
export STK_TARGET_ANDROID_SDK="$ANDROID_TARGET"
export BUILD_TOOLS_VER="${BUILD_TOOLS_VER:-35.0.0}"
export COMPILE_ARCH="aarch64"
export BUILD_TYPE="beta"
export PROJECT_VERSION="1.5"
export PROJECT_CODE="150"
export KARTS="all"
export TRACKS="all"
export ASSETS_PATHS="$ASSET_ROOT"
export TEXTURE_SIZE="${TEXTURE_SIZE:-1024}"
export DECREASE_QUALITY="${DECREASE_QUALITY:-1}"

./generate_assets.sh

log "Compiling native Android dependencies"
./make_deps.sh

log "Creating an ephemeral signing key for this CI artifact"
CI_STOREPASS="temporary-${GITHUB_RUN_ID:-local}-${GITHUB_RUN_ATTEMPT:-1}-stk"
export STK_STOREPASS="$CI_STOREPASS"
export STK_KEYSTORE="$ANDROID_DIR/remastered-ci.jks"
export STK_ALIAS="remastered-ci"
keytool -genkeypair -noprompt -v \
  -keystore "$STK_KEYSTORE" \
  -storepass "$STK_STOREPASS" \
  -keypass "$STK_STOREPASS" \
  -alias "$STK_ALIAS" \
  -keyalg RSA -keysize 2048 -validity 3650 \
  -dname "CN=SuperTuxKart Remastered CI"

log "Building optimized ARM64 APK"
./make.sh

log "Locating and verifying the generated APK"
mapfile -t apk_files < <(find "$ANDROID_DIR" -type f -name '*.apk' -path '*/outputs/apk/*' -print | sort)
[[ "${#apk_files[@]}" -gt 0 ]] || fail "The Android build completed without producing an APK."

apk_path="${apk_files[0]}"
build_tools="$SDK_PATH/build-tools/$BUILD_TOOLS_VER"
[[ -x "$build_tools/apksigner" ]] || fail "apksigner was not found in Android Build Tools $BUILD_TOOLS_VER."
[[ -x "$build_tools/aapt" ]] || fail "aapt was not found in Android Build Tools $BUILD_TOOLS_VER."
"$build_tools/apksigner" verify --verbose "$apk_path"
badging="$("$build_tools/aapt" dump badging "$apk_path")"
grep -q "name='org.supertuxkart.remastered'" <<< "$badging" || fail "APK package ID is not org.supertuxkart.remastered."
grep -q "SuperTuxKart Remastered" <<< "$badging" || fail "APK label is not SuperTuxKart Remastered."

output_apk="$ARTIFACT_DIR/SuperTuxKart_Remastered-arm64-v8a.apk"
cp "$apk_path" "$output_apk"
(
  cd "$ARTIFACT_DIR"
  sha256sum "$(basename "$output_apk")" > "$(basename "$output_apk").sha256"
)

log "Build complete: $output_apk"
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
  {
    echo "## SuperTuxKart Remastered — Android baseline"
    echo
    echo "- Upstream: SuperTuxKart $UPSTREAM_TAG"
    echo "- ABI: arm64-v8a"
    echo "- Package: org.supertuxkart.remastered"
    echo "- APK: $(basename "$output_apk")"
    echo "- SHA-256: $(cut -d ' ' -f 1 "$ARTIFACT_DIR/$(basename "$output_apk").sha256")"
    echo
    echo "> This is the first reproducible Android baseline. The planned graphics and content overhaul has not been applied yet."
  } >> "$GITHUB_STEP_SUMMARY"
fi
