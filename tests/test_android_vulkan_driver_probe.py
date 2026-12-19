from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "prepare-upstream-android.py"
SPEC = importlib.util.spec_from_file_location("prepare_upstream_android", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AndroidVulkanDriverProbeTests(unittest.TestCase):
    def test_android_arm64_gets_null_probe_when_custom_loader_is_disabled(self) -> None:
        source = """#include "ge_vulkan_features.hpp"
extern "C" const char* Android_Custom_Vulkan_Driver_In_Use();
#if defined(__ANDROID__) && defined(__aarch64__)
    if (Android_Custom_Vulkan_Driver_In_Use() != NULL)
        g_supports_multi_draw_indirect = false;
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ge_vulkan_features.cpp"
            path.write_text(source, encoding="utf-8")
            MODULE.patch_android_vulkan_driver_probe(path)
            patched = path.read_text(encoding="utf-8")

        expected = """#if defined(__ANDROID__) && defined(__aarch64__)
extern "C" const char* Android_Custom_Vulkan_Driver_In_Use()
{
    // Custom Vulkan driver injection is disabled; SDL uses libvulkan.so.
    return nullptr;
}
#else
"""
        self.assertIn(expected, patched)
        self.assertEqual(
            patched.count('extern "C" const char* Android_Custom_Vulkan_Driver_In_Use();'),
            1,
        )
        self.assertIn("return nullptr;", patched)
        self.assertIn("g_supports_multi_draw_indirect = false;", patched)

    def test_build_script_applies_vulkan_probe_patch_after_dependency_extraction(self) -> None:
        build_script = SCRIPT.parents[0] / "build-android.sh"
        content = build_script.read_text(encoding="utf-8")
        extract = content.index('tar -xJf "$DOWNLOAD_DIR/dependencies-android-src.tar.xz"')
        sdl_patch = content.index('prepare-upstream-android.py" --ensure-and-patch-sdl-vulkan')
        probe_patch = content.index('prepare-upstream-android.py" --patch-vulkan-driver-probe')
        self.assertGreater(sdl_patch, extract)
        self.assertGreater(probe_patch, sdl_patch)
        self.assertIn(
            '"$STK_ROOT/lib/graphics_engine/src/ge_vulkan_features.cpp"',
            content[probe_patch:probe_patch + 300],
        )

    def test_unexpected_upstream_source_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ge_vulkan_features.cpp"
            original = 'extern "C" void unrelated_symbol();\\n'
            path.write_text(original, encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Unexpected Vulkan driver probe declaration"):
                MODULE.patch_android_vulkan_driver_probe(path)
            self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
