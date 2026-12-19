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
        source = (
            '#include "ge_vulkan_features.hpp"\\n'
            'extern "C" const char* Android_Custom_Vulkan_Driver_In_Use();\\n'
            '#if defined(__ANDROID__) && defined(__aarch64__)\\n'
            '    if (Android_Custom_Vulkan_Driver_In_Use() != NULL)\\n'
            '        g_supports_multi_draw_indirect = false;\\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ge_vulkan_features.cpp"
            path.write_text(source, encoding="utf-8")
            MODULE.patch_android_vulkan_driver_probe(path)
            patched = path.read_text(encoding="utf-8")

        self.assertIn(
            '#if defined(__ANDROID__) && defined(__aarch64__)\\n'
            'extern "C" const char* Android_Custom_Vulkan_Driver_In_Use()\\n'
            '{\\n'
            '    // Custom Vulkan driver injection is disabled; SDL uses libvulkan.so.\\n'
            '    return nullptr;\\n'
            '}\\n'
            '#else\\n',
            patched,
        )
        self.assertEqual(
            patched.count('extern "C" const char* Android_Custom_Vulkan_Driver_In_Use();'),
            1,
        )
        self.assertIn("return nullptr;", patched)
        self.assertIn("g_supports_multi_draw_indirect = false;", patched)

    def test_unexpected_upstream_source_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ge_vulkan_features.cpp"
            original = "extern \\"C\\" void unrelated_symbol();\\n"
            path.write_text(original, encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Unexpected Vulkan driver probe declaration"):
                MODULE.patch_android_vulkan_driver_probe(path)
            self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
