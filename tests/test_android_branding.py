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

    def test_android_asset_pipeline_preserves_higher_resolution_textures(self):
        script = BUILD_SCRIPT.read_text(encoding="utf-8")
        self.assertIn('export TEXTURE_SIZE="${TEXTURE_SIZE:-2048}"', script)
        self.assertIn('export JPEG_QUALITY="${JPEG_QUALITY:-92}"', script)
        self.assertIn('export PNG_QUALITY="${PNG_QUALITY:-98}"', script)
        self.assertIn('export PNGQUANT_QUALITY="${PNGQUANT_QUALITY:-95}"', script)
        self.assertIn('export DECREASE_QUALITY="${DECREASE_QUALITY:-1}"', script)

    def test_optional_adreno_driver_is_disabled_without_fetching_unused_sources(self):
        script = BUILD_SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn("ADRENOTOOLS_COMMIT", script)
        self.assertNotIn("git clone --no-checkout https://github.com/bylaws/libadrenotools.git", script)
        extract = script.index('tar -xJf "$DOWNLOAD_DIR/dependencies-android-src.tar.xz"')
        patch = script.index('prepare-upstream-android.py" --ensure-and-patch-sdl-vulkan')
        self.assertGreater(patch, extract)
        self.assertIn('"$STK_ROOT/lib"', script[patch:patch + 250])
        prepare_script = (ROOT / "scripts" / "prepare-upstream-android.py").read_text(encoding="utf-8")
        self.assertIn('sdl_root / "src" / "video" / "android" / "SDL_androidvulkan.c"', prepare_script)
        self.assertIn('SDL_COMMIT = "274c21f16d7786f46699dcbbad92a61751446495"', prepare_script)
        self.assertIn('--filter=blob:none', prepare_script)


if __name__ == "__main__":
    unittest.main()
