#!/usr/bin/env bash
set -Eeuo pipefail

# Apply project-owned source overlays to one exact upstream checkout.
# This script deliberately refuses dirty trees and already-applied patches.

readonly DEFAULT_UPSTREAM_COMMIT="1fb491f507216c5d181ccd85f29ff08eca003827"
readonly EXPECTED_UPSTREAM_COMMIT="${STK_EXPECTED_UPSTREAM_COMMIT:-$DEFAULT_UPSTREAM_COMMIT}"

log() { printf '[stk-remastered-overlay] %s\n' "$*"; }
fail() { printf '[stk-remastered-overlay] ERROR: %s\n' "$*" >&2; exit 1; }

[[ $# -ge 2 && $# -le 3 ]] || fail "Usage: $0 <upstream-root> <overlay-root> [asset-root]"
readonly UPSTREAM_ROOT="$(cd "$1" 2>/dev/null && pwd -P)" || fail "Upstream root does not exist: $1"
readonly OVERLAY_ROOT="$(cd "$2" 2>/dev/null && pwd -P)" || fail "Overlay root does not exist: $2"
if [[ $# -eq 3 ]]; then
  [[ -d "$3" ]] || fail "Asset root does not exist: $3"
  readonly ASSET_ROOT="$(cd "$3" && pwd -P)"
else
  readonly ASSET_ROOT="$UPSTREAM_ROOT/data"
fi

command -v git >/dev/null 2>&1 || fail "git is required"
command -v cp >/dev/null 2>&1 || fail "cp is required"
command -v find >/dev/null 2>&1 || fail "find is required"
command -v install >/dev/null 2>&1 || fail "install is required"

git -C "$UPSTREAM_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1 || fail "Upstream root is not a Git working tree"
actual_commit="$(git -C "$UPSTREAM_ROOT" rev-parse HEAD)"
[[ "$actual_commit" == "$EXPECTED_UPSTREAM_COMMIT" ]] || fail "Upstream commit $actual_commit does not match pinned commit $EXPECTED_UPSTREAM_COMMIT"

if [[ -n "$(git -C "$UPSTREAM_ROOT" status --porcelain)" ]]; then
  fail "Upstream source tree is not clean; refusing to stack overlays or overwrite changes"
fi

readonly SERIES="$OVERLAY_ROOT/patches/realistic-driving-mode/series"
patch_count=0
if [[ -f "$SERIES" ]]; then
  while IFS= read -r patch_name || [[ -n "$patch_name" ]]; do
    patch_name="${patch_name%%#*}"
    patch_name="${patch_name//[[:space:]]/}"
    [[ -z "$patch_name" ]] && continue
    [[ "$patch_name" != */* && "$patch_name" != *..* ]] || fail "Unsafe patch entry in series: $patch_name"
    patch_path="$OVERLAY_ROOT/patches/realistic-driving-mode/$patch_name"
    [[ -s "$patch_path" ]] || fail "Patch listed in series is missing or empty: $patch_name"
    log "Checking patch $patch_name"
    git -C "$UPSTREAM_ROOT" apply --check --whitespace=error-all "$patch_path" || fail "Patch does not apply cleanly: $patch_name"
    git -C "$UPSTREAM_ROOT" apply --whitespace=error-all "$patch_path" || fail "Could not apply patch: $patch_name"
    patch_count=$((patch_count + 1))
  done < "$SERIES"
else
  log "No patch series is present yet; retaining the upstream baseline"
fi

# Install the dependency-free mode/condition helper used by contract tests
# and the pinned upstream source patch set.
helper_source="$OVERLAY_ROOT/patches/realistic-driving-mode/include/realistic_mode.hpp"
if [[ -f "$helper_source" ]]; then
  helper_target="$UPSTREAM_ROOT/src/race/realistic_mode.hpp"
  [[ ! -e "$helper_target" ]] || fail "Refusing to overwrite upstream helper header: $helper_target"
  install -D -m 0644 "$helper_source" "$helper_target"
  log "Installed Realistic mode contract header"
fi

# Copy only project-owned XML manifests into upstream game data. Do not replace
# an existing upstream asset file silently.
realistic_source="$OVERLAY_ROOT/assets/realistic"
if [[ -d "$realistic_source" ]]; then
  mapfile -t xml_files < <(find "$realistic_source" -maxdepth 1 -type f -name '*.xml' -print | sort)
  if [[ ${#xml_files[@]} -gt 0 ]]; then
    mkdir -p "$UPSTREAM_ROOT/data/realistic"
    for source_file in "${xml_files[@]}"; do
      target_file="$UPSTREAM_ROOT/data/realistic/$(basename "$source_file")"
      [[ ! -e "$target_file" ]] || fail "Refusing to overwrite upstream data file: $target_file"
      install -D -m 0644 "$source_file" "$target_file"
    done
    log "Copied ${#xml_files[@]} Realistic-mode XML manifest(s)"
  fi
fi

# Additional karts are copied only when their IDs do not already exist in the
# audited official asset set. This prevents silent replacement of an upstream kart.
kart_source="$OVERLAY_ROOT/assets/karts"
if [[ -d "$kart_source" ]]; then
  mkdir -p "$ASSET_ROOT/karts"
  shopt -s nullglob
  for source_dir in "$kart_source"/*; do
    [[ -d "$source_dir" ]] || continue
    kart_id="$(basename "$source_dir")"
    [[ "$kart_id" =~ ^[a-z0-9][a-z0-9_-]*$ ]] || fail "Unsafe additional kart ID: $kart_id"
    target_dir="$ASSET_ROOT/karts/$kart_id"
    [[ ! -e "$target_dir" ]] || fail "Additional kart '$kart_id' would overwrite an existing asset; use a new audited ID"
    symlink="$(find "$source_dir" -type l -print -quit)"
    [[ -z "$symlink" ]] || fail "Additional kart '$kart_id' contains a symlink: $symlink"
    cp -a "$source_dir" "$target_dir"
    log "Added licensed project kart asset: $kart_id"
  done
  shopt -u nullglob
fi

# Patch only the generated upstream checkout. The optional Qualcomm Adreno /
# Freedreno custom-driver build is not present in the pinned 1.5 source archive;
# this project uses Android's installed graphics driver on Mali and other GPUs.
# The same helper installs the approved launcher icon for all Android variants.
if [[ -f "$UPSTREAM_ROOT/android/make.sh" ]]; then
  branding_icon="$OVERLAY_ROOT/assets/branding/supertuxkart-remastered-icon.png"
  [[ -s "$branding_icon" ]] || fail "Missing Remastered launcher icon asset: $branding_icon"
  [[ -f "$OVERLAY_ROOT/scripts/prepare-upstream-android.py" ]] || fail "Missing Android preparation helper"
  command -v python3 >/dev/null 2>&1 || fail "python3 is required for Android preparation"
  python3 "$OVERLAY_ROOT/scripts/prepare-upstream-android.py" "$UPSTREAM_ROOT" "$branding_icon"
fi

if [[ -f "$OVERLAY_ROOT/scripts/apply-mobile-feature-suite.py" ]]; then
  command -v python3 >/dev/null 2>&1 || fail "python3 is required for the mobile feature suite"
  log "Applying the Remastered mobile feature suite"
  python3 "$OVERLAY_ROOT/scripts/apply-mobile-feature-suite.py" "$UPSTREAM_ROOT" "$OVERLAY_ROOT"
fi

git -C "$UPSTREAM_ROOT" diff --check || fail "Whitespace/conflict-marker check failed after applying overlays"
log "Overlay complete: $patch_count patch(es) applied to $actual_commit"
