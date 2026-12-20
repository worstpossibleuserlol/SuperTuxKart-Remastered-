from __future__ import annotations

import importlib.util
import tempfile
import unittest
from unittest import mock
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "prepare-upstream-android.py"
SPEC = importlib.util.spec_from_file_location("prepare_upstream_android", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


ANDROID_MK_FIXTURE = """# astc-encoder
LOCAL_MODULE       := libastcenc
include $(PREBUILT_STATIC_LIBRARY)
include $(CLEAR_VARS)

# libadrenotools
ifeq ($(TARGET_ARCH_ABI), arm64-v8a)
LOCAL_MODULE       := libadrenotools
LOCAL_SRC_FILES    := deps-$(TARGET_ARCH_ABI)/libadrenotools/libadrenotools.a
include $(PREBUILT_STATIC_LIBRARY)
include $(CLEAR_VARS)
endif

# liblinkernsbypass
ifeq ($(TARGET_ARCH_ABI), arm64-v8a)
LOCAL_MODULE       := liblinkernsbypass
LOCAL_SRC_FILES    := deps-$(TARGET_ARCH_ABI)/libadrenotools/lib/linkernsbypass/liblinkernsbypass.a
include $(PREBUILT_STATIC_LIBRARY)
include $(CLEAR_VARS)
endif

# ifaddrs
LOCAL_MODULE := ifaddrs

LOCAL_CFLAGS       := -I../lib/sdl2/include/ -DGL_GLEXT_PROTOTYPES  \\
                      -I../lib/libadrenotools/include
LOCAL_LDLIBS       := -ldl -lGLESv1_CM -lGLESv2 -lOpenSLES -llog -landroid
LOCAL_STATIC_LIBRARIES := cpufeatures
ifeq ($(TARGET_ARCH_ABI), arm64-v8a)
LOCAL_STATIC_LIBRARIES += libadrenotools liblinkernsbypass
endif
include $(BUILD_SHARED_LIBRARY)
"""

MAKE_DEPS_FIXTURE = """build_deps() {
    # compile other dependencies before this
    # libadrenotools (for custom vulkan driver(s))
    if [ "$ARCH_OPTION" = "arm64-v8a" ]; then
        if [ ! -f "$DIRNAME/deps-$ARCH_OPTION/libadrenotools.stamp" ]; then
            git clone "$DIRNAME/../lib/libadrenotools" "$DIRNAME/deps-$ARCH_OPTION/libadrenotools"
        fi
        if [ ! -f "$DIRNAME/deps-$ARCH_OPTION/mesa.stamp" ]; then
            cp -a -f "$DIRNAME/../lib/mesa/"* "$DIRNAME/deps-$ARCH_OPTION/mesa"
        fi
    fi
}

if [ -z "$COMPILE_ARCH" ] || [ "$COMPILE_ARCH" = "all" ]; then
    build_deps aarch64
fi
"""


SDL_ANDROID_VULKAN_FIXTURE = """#ifdef __aarch64__
#include "SDL_system.h"
#include "adrenotools/driver.h"
#endif

const char* get_custom_vulkan_driver(void);

void* LoadVulkanDrivers(const char *path)
{
#ifdef __aarch64__
    return adrenotools_open_libvulkan(path);
#endif
    return SDL_LoadObject(path);
}
"""


GRAPHICAL_RESTRICTIONS_FIXTURE = """<?xml version="1.0"?>
<graphical-restrictions>
  <card                           os="android"                     disable="TextureFormatBGRA8888"/>
  <card                           os="android"                     disable="ColorBufferFloat"/>
  <card                           os="android"                     disable="TextureCompressionS3TC"/>
  <card os="android" disable="TextureCompressionS3TC ColorBufferFloat"/>
</graphical-restrictions>
"""


MAIN_ANDROID_FIXTURE = """void override_default_params_for_mobile()
{
    // It has an effect only on the first run, when config file is created.
    // Set smaller texture size to avoid high RAM usage
    UserConfigParams::m_max_texture_size = 256;
    UserConfigParams::m_high_definition_textures = false;

    // Enable advanced lighting only for android >= 8
#ifdef ANDROID
    UserConfigParams::m_dynamic_lights = (SDL_GetAndroidSDKVersion() >= 26);
#endif

    // Disable light scattering for better performance
    UserConfigParams::m_light_scatter = false;

    // Enable multitouch race GUI
    UserConfigParams::m_multitouch_draw_gui = true;
}
"""



class PrepareAndroidTests(unittest.TestCase):
    def test_android_mk_removes_missing_adreno_libraries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Android.mk"
            path.write_text(ANDROID_MK_FIXTURE, encoding="utf-8")
            MODULE.patch_android_mk(path)
            result = path.read_text(encoding="utf-8")
            self.assertNotIn("libadrenotools", result)
            self.assertNotIn("liblinkernsbypass", result)
            self.assertIn("LOCAL_MODULE := ifaddrs", result)
            self.assertIn("LOCAL_STATIC_LIBRARIES := cpufeatures", result)
            self.assertIn(
                "LOCAL_CFLAGS       := -I../lib/sdl2/include/ "
                "-DGL_GLEXT_PROTOTYPES -DSTK_DISABLE_ADRENOTOOLS\n",
                result,
            )

    def test_make_deps_skips_unavailable_adreno_and_freedreno_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "make_deps.sh"
            path.write_text(MAKE_DEPS_FIXTURE, encoding="utf-8")
            MODULE.patch_make_deps(path)
            result = path.read_text(encoding="utf-8")
            self.assertNotIn("libadrenotools", result)
            self.assertNotIn('"$DIRNAME/../lib/mesa/"', result)
            self.assertIn("build_deps() {", result)
            self.assertIn("build_deps aarch64", result)

    def test_sdl_android_vulkan_disables_custom_driver_hook(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SDL_androidvulkan.c"
            path.write_text(SDL_ANDROID_VULKAN_FIXTURE, encoding="utf-8")
            MODULE.patch_sdl_android_vulkan(path)
            result = path.read_text(encoding="utf-8")
            guard = "#if defined(__aarch64__) && !defined(STK_DISABLE_ADRENOTOOLS)"
            self.assertEqual(result.count(guard), 2)
            self.assertIn('#include "adrenotools/driver.h"', result)
            self.assertNotIn("#ifdef __aarch64__", result)

    def test_android_float_buffer_restriction_is_removed_but_other_rules_remain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "graphical_restrictions.xml"
            path.write_text(GRAPHICAL_RESTRICTIONS_FIXTURE, encoding="utf-8")
            MODULE.patch_graphical_restrictions(path)
            result = path.read_text(encoding="utf-8")
            self.assertNotIn('disable="ColorBufferFloat"', result)
            self.assertIn('disable="TextureFormatBGRA8888"', result)
            self.assertIn('disable="TextureCompressionS3TC"', result)
            self.assertEqual(result.count('disable="TextureCompressionS3TC"'), 2)

    def test_android_visual_defaults_scale_with_system_memory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "main_android.cpp"
            path.write_text(MAIN_ANDROID_FIXTURE, encoding="utf-8")
            MODULE.patch_android_visual_defaults(path)
            result = path.read_text(encoding="utf-8")
            self.assertIn("SDL_GetSystemRAM()", result)
            self.assertIn("system_ram_mb >= 6144", result)
            self.assertIn("system_ram_mb >= 4096", result)
            self.assertIn("m_max_texture_size = high_memory_device ? 2048", result)
            self.assertIn("(medium_memory_device ? 1024 : 512)", result)
            self.assertIn("m_high_definition_textures = high_memory_device ? 1 : 0", result)
            self.assertIn("m_anisotropic = high_memory_device ? 16", result)
            self.assertIn("m_geometry_level = high_memory_device ? 4", result)
            self.assertIn("m_shadows_resolution = high_memory_device ? 1024", result)
            self.assertIn("m_ssao = high_memory_device", result)
            self.assertIn("m_bloom = high_memory_device", result)
            self.assertIn("m_glow = high_memory_device", result)
            self.assertIn("m_mlaa = high_memory_device", result)
            self.assertIn('m_render_driver = high_memory_device ? "vulkan" : "opengl"', result)
            self.assertIn("m_degraded_IBL = !high_memory_device", result)
            self.assertIn("m_ssr = high_memory_device", result)
            self.assertIn("m_multitouch_draw_gui = true", result)



    def test_mobile_quality_of_life_patch_adds_presets_telemetry_and_touch_shortcut(self) -> None:
        user_config = '''    PARAM_PREFIX BoolUserConfigParam          m_random_player_pos
            PARAM_DEFAULT(  BoolUserConfigParam(false, "random-player-pos",
            &m_race_setup_group, "Randomize the position of the players at the start of a race. Doesn't apply to story mode.") );
    // ---- Wiimote data
'''
        race_setup = '''#include "guiengine/widgets/dynamic_ribbon_widget.hpp"
#include "states_screens/dialogs/ghost_replay_selection.hpp"
    DynamicRibbonWidget* w2 = getWidget<DynamicRibbonWidget>("gamemode");
    assert( w2 != NULL );
    else if (name == "gamemode")
'''
        race_setup_xml = '''        <spacer height="2%" width="25"/>
'''
        race_gui = '''#include <limits>
    if (!m_is_tutorial)
        drawLap(kart, viewport, scaling);
    FontDrawer::endBatching();
'''
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = [
                root / "user_config.hpp",
                root / "race_setup_screen.cpp",
                root / "race_setup.stkgui",
                root / "race_gui.cpp",
            ]
            for path, content in zip(paths, (user_config, race_setup, race_setup_xml, race_gui)):
                path.write_text(content, encoding="utf-8")
            MODULE.patch_mobile_quality_of_life(*paths)
            config_result = paths[0].read_text(encoding="utf-8")
            setup_result = paths[1].read_text(encoding="utf-8")
            xml_result = paths[2].read_text(encoding="utf-8")
            gui_result = paths[3].read_text(encoding="utf-8")

        self.assertIn('m_mobile_race_preset', config_result)
        self.assertIn('m_mobile_telemetry', config_result)
        self.assertIn('race_preset->addLabel(_("Sprint (3 laps)"))', setup_result)
        self.assertIn('UserConfigParams::m_num_laps = 8', setup_result)
        self.assertIn('RaceManager::get()->setNumKarts(UserConfigParams::m_default_num_karts)', setup_result)
        self.assertIn('RaceManager::get()->setNumLaps(UserConfigParams::m_num_laps)', setup_result)
        self.assertIn('new MultitouchSettingsDialog(0.8f, 0.9f)', setup_result)
        self.assertIn('<spinner id="racepreset"', xml_result)
        self.assertIn('<checkbox id="telemetry"', xml_result)
        self.assertIn('<button id="touchsetup"', xml_result)
        self.assertIn('UserConfigParams::m_mobile_telemetry', gui_result)
        self.assertIn('getVideoDriver()->getFPS()', gui_result)
        self.assertIn('StringUtils::timeToString(World::getWorld()->getTime())', gui_result)

    def test_android_build_uses_2048px_texture_assets(self) -> None:
        build_script = SCRIPT.parents[1] / 'scripts' / 'build-android.sh'
        workflow = (SCRIPT.parents[1] / '.github' / 'workflows' / 'android-apk.yml').read_text(encoding='utf-8')
        build_content = build_script.read_text(encoding='utf-8')
        self.assertIn('TEXTURE_SIZE: "2048"', workflow)
        self.assertIn('export TEXTURE_SIZE="${TEXTURE_SIZE:-2048}"', build_content)

    def test_sdl_patch_runs_after_dependency_sources_are_extracted(self) -> None:
        build_script = SCRIPT.parents[1] / "scripts" / "build-android.sh"
        content = build_script.read_text(encoding="utf-8")
        extract = content.index('tar -xJf "$DOWNLOAD_DIR/dependencies-android-src.tar.xz"')
        patch = content.index('prepare-upstream-android.py" --ensure-and-patch-sdl-vulkan')
        self.assertGreater(patch, extract)
        self.assertIn('"$STK_ROOT/lib"', content[patch:patch + 250])
        self.assertIn('sdl_root / "src" / "video" / "android" / "SDL_androidvulkan.c"', SCRIPT.read_text(encoding="utf-8"))

    def test_sdl_source_already_in_dependency_archive_is_reused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lib_root = Path(tmp)
            source = lib_root / "sdl2" / "src" / "video" / "android" / "SDL_androidvulkan.c"
            source.parent.mkdir(parents=True)
            source.write_text(SDL_ANDROID_VULKAN_FIXTURE, encoding="utf-8")
            with mock.patch.object(MODULE.subprocess, "run") as run:
                result = MODULE.ensure_sdl_android_vulkan(lib_root)
            self.assertEqual(result, source)
            run.assert_not_called()

    def test_missing_sdl_source_is_fetched_at_exact_upstream_submodule_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lib_root = Path(tmp)
            partial = lib_root / "sdl2"
            partial.mkdir()
            (partial / "incomplete.txt").write_text("partial archive", encoding="utf-8")
            commands = []

            def fake_run(command, **kwargs):
                commands.append(command)
                if command[:2] == ["git", "clone"]:
                    staging = Path(command[-1])
                    source = staging / "src" / "video" / "android" / "SDL_androidvulkan.c"
                    source.parent.mkdir(parents=True)
                    source.write_text(SDL_ANDROID_VULKAN_FIXTURE, encoding="utf-8")
                    return mock.Mock()
                if command[-2:] == ["rev-parse", "HEAD"]:
                    return mock.Mock(stdout=MODULE.SDL_COMMIT + "\n")
                return mock.Mock()

            with mock.patch.object(MODULE.subprocess, "run", side_effect=fake_run):
                result = MODULE.ensure_sdl_android_vulkan(lib_root)

            self.assertEqual(result, lib_root / "sdl2" / "src" / "video" / "android" / "SDL_androidvulkan.c")
            self.assertTrue(result.is_file())
            self.assertEqual(result.read_text(encoding="utf-8"), SDL_ANDROID_VULKAN_FIXTURE)
            self.assertTrue(any("https://github.com/supertuxkart/SDL.git" in cmd for cmd in commands))
            self.assertIn(MODULE.SDL_COMMIT, [part for cmd in commands for part in cmd])
            self.assertFalse((lib_root / ".sdl2-remastered-staging").exists())

    def test_launcher_icon_variants_are_configured(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            android = Path(tmp)
            icon = android / "source.png"
            icon.write_bytes(b"not decoded by this configuration-only test")
            make = android / "make.sh"
            names = (
                "APP_ICON_RELEASE", "APP_ICON_BETA", "APP_ICON_DEBUG",
                "APP_ICON_ADAPTIVE_FG_RELEASE", "APP_ICON_ADAPTIVE_FG_BETA",
                "APP_ICON_ADAPTIVE_FG_DEBUG",
                )
            make.write_text("\n".join(f'export {name}="$DIRNAME/default.png"' for name in names), encoding="utf-8")
            original_which = MODULE.shutil.which
            original_run = MODULE.subprocess.run
            try:
                MODULE.shutil.which = lambda _: "/usr/bin/convert"
                MODULE.subprocess.run = lambda command, check: (android / "icon-remastered-adaptive-fg.png").write_bytes(b"test")
                MODULE.install_launcher_icon(android, icon)
            finally:
                MODULE.shutil.which = original_which
                MODULE.subprocess.run = original_run
            updated = make.read_text(encoding="utf-8")
            for name in names[:3]:
                self.assertIn(f'export {name}="$DIRNAME/icon-remastered.png"', updated)
            for name in names[3:]:
                self.assertIn(f'export {name}="$DIRNAME/icon-remastered-adaptive-fg.png"', updated)
            self.assertEqual((android / "icon-remastered.png").read_bytes(), icon.read_bytes())



    def test_long_audio_decode_is_bounded_and_original_is_preserved(self) -> None:
        fixture = '''convert_sound()
{
    FILE="$1"
    oggdec "$FILE" -o tmp.wav
    if [ -s tmp.wav ]; then
        oggenc tmp.wav -o tmp.ogg
    fi
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "generate_assets.sh"
            path.write_text(fixture, encoding="utf-8")
            MODULE.patch_asset_audio_conversion(path)
            result = path.read_text(encoding="utf-8")

        self.assertIn('timeout 45s oggdec "$FILE" -o tmp.wav', result)
        self.assertIn('Keeping original OGG (decode timed out or failed): $FILE', result)
        self.assertIn('rm -f tmp.wav tmp.ogg', result)
        self.assertIn('return 0', result)
        self.assertIn('oggenc tmp.wav -o tmp.ogg', result)


if __name__ == "__main__":
    unittest.main()
