import struct
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ICON = ROOT / "assets" / "branding" / "supertuxkart-remastered-icon.png"
BUILD_SCRIPT = ROOT / "scripts" / "build-android.sh"


class AndroidBrandingTests(unittest.TestCase):
    def test_launcher_icon_is_a_valid_256px_png(self):
        data = ICON.read_bytes()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreaterEqual(len(data), 33)
        self.assertEqual(data[12:16], b"IHDR")
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual((width, height), (256, 256))
        self.assertEqual(data[-12:-4], b"\x00\x00\x00\x00IEND")

    def test_build_installs_both_legacy_and_adaptive_icon_inputs(self):
        script = BUILD_SCRIPT.read_text(encoding="utf-8")
        self.assertIn('readonly ICON_SOURCE="$REPO_ROOT/assets/branding/supertuxkart-remastered-icon.png"', script)
        self.assertIn('cp "$ICON_SOURCE" "$ANDROID_DIR/icon-dbg.png"', script)
        self.assertIn('"$ANDROID_DIR/icon_adaptive_fg-dbg.png"', script)
        self.assertIn("-transparent white -resize 72%", script)
        self.assertIn('cmp -s "$ICON_SOURCE" "$ANDROID_DIR/icon-dbg.png"', script)

    def test_arm64_missing_dependency_is_fetched_at_a_pinned_revision(self):
        script = BUILD_SCRIPT.read_text(encoding="utf-8")
        self.assertIn('readonly ADRENOTOOLS_COMMIT="8fae8ce254dfc1344527e05301e43f37dea2df80"', script)
        self.assertIn("https://github.com/bylaws/libadrenotools.git", script)
        self.assertIn('git -C "$STK_ROOT/lib/libadrenotools" checkout --detach "$ADRENOTOOLS_COMMIT"', script)


if __name__ == "__main__":
    unittest.main()
