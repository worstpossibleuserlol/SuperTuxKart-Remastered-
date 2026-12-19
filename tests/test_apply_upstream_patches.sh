#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/scripts/apply-upstream-patches.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { printf 'FAIL: %s\n' "$*" >&2; exit 1; }
assert_file_contains() {
  local file="$1" expected="$2"
  grep -Fq "$expected" "$file" || fail "Expected '$expected' in $file"
}

setup_repo() {
  local root="$1"
  mkdir -p "$root/src" "$root/data"
  git -C "$root" init -q
  git -C "$root" config user.email test@example.invalid
  git -C "$root" config user.name Test
  printf 'before\n' > "$root/src/example.txt"
  git -C "$root" add src/example.txt
  git -C "$root" commit -qm 'baseline fixture'
  git -C "$root" rev-parse HEAD
}

setup_overlay() {
  local overlay="$TMP/overlay"
  mkdir -p "$overlay/patches/realistic-driving-mode/include" "$overlay/assets/realistic" "$overlay/assets/karts/test-addon"
  cat > "$overlay/patches/realistic-driving-mode/series" <<'SERIES'
# Test patch series
0001-test.patch
SERIES
  cat > "$overlay/patches/realistic-driving-mode/0001-test.patch" <<'PATCH'
diff --git a/src/example.txt b/src/example.txt
--- a/src/example.txt
+++ b/src/example.txt
@@ -1 +1 @@
-before
+after
PATCH
  printf '#ifndef TEST_MODE_HELPER\n#define TEST_MODE_HELPER\n#endif\n' > "$overlay/patches/realistic-driving-mode/include/realistic_mode.hpp"
  printf '<test />\n' > "$overlay/assets/realistic/test.xml"
  printf 'addon\n' > "$overlay/assets/karts/test-addon/addon.txt"
  printf '%s' "$overlay"
}

UPSTREAM="$TMP/upstream"
ASSETS="$TMP/assets"
mkdir -p "$ASSETS/karts"
EXPECTED="$(setup_repo "$UPSTREAM")"
OVERLAY="$(setup_overlay)"

STK_EXPECTED_UPSTREAM_COMMIT="$EXPECTED" bash "$SCRIPT" "$UPSTREAM" "$OVERLAY" "$ASSETS"
assert_file_contains "$UPSTREAM/src/example.txt" 'after'
assert_file_contains "$UPSTREAM/src/race/realistic_mode.hpp" 'TEST_MODE_HELPER'
assert_file_contains "$UPSTREAM/data/realistic/test.xml" '<test />'
assert_file_contains "$ASSETS/karts/test-addon/addon.txt" 'addon'
printf 'PASS: applies ordered patches and overlays XML/kart assets plus mode helper\n'

if STK_EXPECTED_UPSTREAM_COMMIT="$EXPECTED" bash "$SCRIPT" "$UPSTREAM" "$OVERLAY" "$ASSETS" >/dev/null 2>&1; then
  fail 'Expected a second application to reject a dirty/already-patched source tree'
fi
printf 'PASS: rejects dirty or already-patched source tree\n'

UPSTREAM2="$TMP/upstream-mismatch"
mkdir -p "$UPSTREAM2"
git -C "$UPSTREAM2" init -q
git -C "$UPSTREAM2" config user.email test@example.invalid
git -C "$UPSTREAM2" config user.name Test
printf 'wrong\n' > "$UPSTREAM2/file"
git -C "$UPSTREAM2" add file
git -C "$UPSTREAM2" commit -qm 'wrong baseline'
if STK_EXPECTED_UPSTREAM_COMMIT="$EXPECTED" bash "$SCRIPT" "$UPSTREAM2" "$OVERLAY" "$ASSETS" >/dev/null 2>&1; then
  fail 'Expected a revision mismatch to fail'
fi
printf 'PASS: rejects an unexpected upstream revision\n'
