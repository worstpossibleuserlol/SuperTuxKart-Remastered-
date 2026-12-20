#!/usr/bin/env python3
"""Prepare pinned SuperTuxKart Android sources for the Remastered ARM64 build.

This Mali-first ARM64 build uses Android's system Vulkan driver. The optional
SDL custom-driver injection path is disabled explicitly, and its Adreno/
Freedreno build dependencies are removed from the upstream make script. SDL
continues to load the device's normal libvulkan.so.

The preparation step also installs the project-owned launcher artwork into all
Android build variants (release, beta and debug), including adaptive icons.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path


def replace_region_once(text: str, start_marker: str, end_marker: str,
                        replacement: str, description: str) -> str:
    start = text.find(start_marker)
    if start < 0:
        raise RuntimeError(f"Could not locate start of {description}: {start_marker!r}")
    end = text.find(end_marker, start)
    if end < 0:
        raise RuntimeError(f"Could not locate end of {description}: {end_marker!r}")
    if text.find(start_marker, start + len(start_marker)) >= 0:
        raise RuntimeError(f"Found more than one start marker for {description}")
    return text[:start] + replacement + text[end:]


def patch_android_mk(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    text = replace_region_once(
        text,
        "# libadrenotools\n",
        "# ifaddrs\n",
        "# Optional Qualcomm Adreno custom-driver libraries are not part of the\n"
        "# pinned source archive; use the Android-provided GPU driver.\n\n",
        "optional Adreno library declarations",
    )

    cflags_old = (
        "LOCAL_CFLAGS       := -I../lib/sdl2/include/ -DGL_GLEXT_PROTOTYPES  \\\n"
        "                      -I../lib/libadrenotools/include\n"
    )
    cflags_new = (
        "LOCAL_CFLAGS       := -I../lib/sdl2/include/ "
        "-DGL_GLEXT_PROTOTYPES -DSTK_DISABLE_ADRENOTOOLS\n"
    )
    if text.count(cflags_old) != 1:
        raise RuntimeError("Unexpected Android.mk SDL include flags; refusing an unsafe edit")
    text = text.replace(cflags_old, cflags_new, 1)

    static_old = (
        "ifeq ($(TARGET_ARCH_ABI), arm64-v8a)\n"
        "LOCAL_STATIC_LIBRARIES += libadrenotools liblinkernsbypass\n"
        "endif\n"
    )
    if text.count(static_old) != 1:
        raise RuntimeError("Unexpected Android.mk Adreno link block; refusing an unsafe edit")
    text = text.replace(static_old, "", 1)
    if "libadrenotools" in text or "liblinkernsbypass" in text:
        raise RuntimeError("Android.mk still references unavailable optional Adreno libraries")
    path.write_text(text, encoding="utf-8")


def patch_sdl_android_vulkan(path: Path) -> None:
    """Compile SDL's normal Android Vulkan loader without vendor injection."""
    text = path.read_text(encoding="utf-8")
    arch_guard = "#ifdef __aarch64__"
    count = text.count(arch_guard)
    if count != 2:
        raise RuntimeError(
            "Unexpected SDL_androidvulkan.c architecture guards; refusing an unsafe edit"
        )
    replacement = "#if defined(__aarch64__) && !defined(STK_DISABLE_ADRENOTOOLS)"
    text = text.replace(arch_guard, replacement)
    if text.count(replacement) != 2:
        raise RuntimeError("Failed to disable both SDL custom-driver blocks")
    path.write_text(text, encoding="utf-8")


SDL_REPOSITORY = "https://github.com/supertuxkart/SDL.git"
# Exact SDL submodule revision pinned by the official SuperTuxKart 1.5 dependencies.
SDL_COMMIT = "274c21f16d7786f46699dcbbad92a61751446495"


def ensure_sdl_android_vulkan(lib_root: Path) -> Path:
    """Ensure the pinned SDL source exists at the path expected by Android.mk.

    Recover from dependency archives that omit the SDL submodule by fetching
    the exact official submodule revision, never a moving branch.
    """
    lib_root.mkdir(parents=True, exist_ok=True)
    sdl_root = lib_root / "sdl2"
    source = sdl_root / "src" / "video" / "android" / "SDL_androidvulkan.c"
    if source.is_file():
        return source

    staging = lib_root / ".sdl2-remastered-staging"
    if staging.exists():
        shutil.rmtree(staging)

    subprocess.run(
        ["git", "clone", "--filter=blob:none", "--no-checkout",
         SDL_REPOSITORY, str(staging)],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(staging), "checkout", "--detach", SDL_COMMIT],
        check=True,
    )
    actual_commit = subprocess.run(
        ["git", "-C", str(staging), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    if actual_commit != SDL_COMMIT:
        shutil.rmtree(staging, ignore_errors=True)
        raise RuntimeError(
            f"SDL checkout resolved to {actual_commit}, expected pinned {SDL_COMMIT}"
        )

    staged_source = staging / "src" / "video" / "android" / "SDL_androidvulkan.c"
    if not staged_source.is_file():
        shutil.rmtree(staging, ignore_errors=True)
        raise RuntimeError("Pinned SDL checkout is missing SDL_androidvulkan.c")

    # Replace only the incomplete SDL dependency directory; leave other libs alone.
    if sdl_root.exists():
        shutil.rmtree(sdl_root)
    shutil.move(str(staging), str(sdl_root))
    return source


def patch_graphical_restrictions(path: Path) -> None:
    """Allow float buffers only where CentralVideoSettings detects GL support.

    The renderer checks GL_EXT_color_buffer_float at runtime and falls back to
    RGBA8 when unavailable. Remove only the Android block on this capability;
    preserve any other restrictions sharing the same XML card.
    """
    text = path.read_text(encoding="utf-8")
    card_pattern = re.compile(
        r'(?m)^(?P<indent>[ \t]*)<card(?P<attrs>[^>\r\n]*)(?P<close>/>)'
        r'(?P<tail>[ \t]*(?:\r?\n|$))'
    )
    removed = 0

    def update_card(match: re.Match[str]) -> str:
        nonlocal removed
        attrs = match.group("attrs")
        os_match = re.search(r'\bos="([^"]*)"', attrs)
        disable_match = re.search(r'\bdisable="([^"]*)"', attrs)
        if not os_match or os_match.group(1) != "android" or not disable_match:
            return match.group(0)

        disabled = disable_match.group(1).split()
        if "ColorBufferFloat" not in disabled:
            return match.group(0)

        removed += 1
        remaining = [item for item in disabled if item != "ColorBufferFloat"]
        if not remaining:
            return ""

        start, end = disable_match.span(1)
        new_attrs = attrs[:start] + " ".join(remaining) + attrs[end:]
        return (
            match.group("indent") + "<card" + new_attrs
            + match.group("close") + match.group("tail")
        )

    text = card_pattern.sub(update_card, text)
    if removed < 1:
        raise RuntimeError(
            "Could not find an Android ColorBufferFloat restriction; refusing an unsafe edit"
        )
    if re.search(
        r'(?m)^[ \t]*<card(?=[^>\r\n]*\bos="android")'
        r'(?=[^>\r\n]*\bdisable="[^"]*\bColorBufferFloat\b)[^>\r\n]*/>',
        text,
    ):
        raise RuntimeError("An Android ColorBufferFloat restriction remains after editing")
    path.write_text(text, encoding="utf-8")

def patch_android_visual_defaults(path: Path) -> None:
    """Select realistic, memory-scaled first-run visual defaults for Android.

    High-memory devices enable the renderer's PBR path, specular IBL, SSR,
    ambient occlusion, bloom, MLAA, higher geometry detail and anisotropic
    filtering. Saved player settings remain authoritative on later launches.
    """
    text = path.read_text(encoding="utf-8")
    replacement = (
        "    // Choose visual defaults from physical RAM; saved user settings win later.\n"
        "#ifdef ANDROID\n"
        "    const int system_ram_mb = SDL_GetSystemRAM();\n"
        "    const bool high_memory_device = system_ram_mb >= 6144;\n"
        "    const bool medium_memory_device = system_ram_mb >= 4096;\n"
        "    UserConfigParams::m_max_texture_size = high_memory_device ? 2048 :\n"
        "        (medium_memory_device ? 1024 : 512);\n"
        "    UserConfigParams::m_high_definition_textures = high_memory_device ? 1 : 0;\n"
        "    UserConfigParams::m_anisotropic = high_memory_device ? 16 :\n"
        "        (medium_memory_device ? 4 : 2);\n"
        "    UserConfigParams::m_geometry_level = high_memory_device ? 4 :\n"
        "        (medium_memory_device ? 3 : 2);\n"
        "    UserConfigParams::m_render_driver = high_memory_device ? \"vulkan\" : \"opengl\";\n"
        "    UserConfigParams::m_dynamic_lights = (SDL_GetAndroidSDKVersion() >= 26);\n"
        "    UserConfigParams::m_degraded_IBL = !high_memory_device;\n"
        "    UserConfigParams::m_ssr = high_memory_device;\n"
        "    UserConfigParams::m_shadows_resolution = high_memory_device ? 1024 :\n"
        "        (medium_memory_device ? 512 : 0);\n"
        "    UserConfigParams::m_ssao = high_memory_device;\n"
        "    UserConfigParams::m_bloom = high_memory_device;\n"
        "    UserConfigParams::m_glow = high_memory_device;\n"
        "    UserConfigParams::m_mlaa = high_memory_device;\n"
        "#else\n"
        "    UserConfigParams::m_max_texture_size = 256;\n"
        "    UserConfigParams::m_high_definition_textures = false;\n"
        "#endif\n"
        "\n"
        "    // Disable light scattering for better performance\n"
        "    UserConfigParams::m_light_scatter = false;\n"
        "\n"
    )
    text = replace_region_once(
        text,
        "    // Set smaller texture size to avoid high RAM usage",
        "    // Enable multitouch race GUI",
        replacement,
        "Android mobile visual defaults",
    )
    # Assert that the RAM-aware block was installed without coupling this
    # guard to a particular quality-tier expression.
    if "SDL_GetSystemRAM()" not in text or "high_memory_device" not in text:
        raise RuntimeError("Android memory-scaled visual defaults were not installed")
    path.write_text(text, encoding="utf-8")



def patch_mobile_quality_of_life(user_config_path: Path, race_setup_path: Path,
                                 race_setup_gui_path: Path, race_gui_path: Path) -> None:
    """Integrate useful mobile race tools into the pinned upstream game.

    Quick-race presets and the optional telemetry HUD are project additions.
    Touch-layout editing and ghost replay reuse existing upstream STK systems.
    Every edit is anchored and count-checked so an upstream source drift fails
    the build instead of silently producing a partial feature set.
    """
    def once(source: str, old_text: str, new_text: str, description: str) -> str:
        count = source.count(old_text)
        if count != 1:
            raise RuntimeError(
                f"Expected exactly one anchor for {description}; found {count}"
            )
        return source.replace(old_text, new_text, 1)

    config = user_config_path.read_text(encoding="utf-8")
    config_anchor = """    PARAM_PREFIX BoolUserConfigParam          m_random_player_pos
            PARAM_DEFAULT(  BoolUserConfigParam(false, "random-player-pos",
            &m_race_setup_group, "Randomize the position of the players at the start of a race. Doesn't apply to story mode.") );
"""
    config_addition = config_anchor + (
        '    PARAM_PREFIX IntUserConfigParam           m_mobile_race_preset\n'
        '            PARAM_DEFAULT( IntUserConfigParam(1, "mobile-race-preset",\n'
        '            &m_race_setup_group, "Quick race preset: 0=sprint, 1=standard, 2=endurance.") );\n'
        '    PARAM_PREFIX BoolUserConfigParam          m_mobile_telemetry\n'
        '            PARAM_DEFAULT( BoolUserConfigParam(false, "mobile-telemetry",\n'
        '            &m_race_setup_group, "Show the optional in-race speed, FPS and time HUD.") );\n'
    )
    if "m_mobile_race_preset" in config or "m_mobile_telemetry" in config:
        raise RuntimeError("Mobile feature config parameters already exist; refusing duplicate insertion")
    config = once(config, config_anchor, config_addition, "mobile race config parameters")
    user_config_path.write_text(config, encoding="utf-8")

    setup = race_setup_path.read_text(encoding="utf-8")
    setup = once(
        setup,
        '#include "guiengine/widgets/dynamic_ribbon_widget.hpp"\n',
        '#include "guiengine/widgets/dynamic_ribbon_widget.hpp"\n'
        '#include "guiengine/widgets/check_box_widget.hpp"\n',
        "race setup checkbox include",
    )
    setup = once(
        setup,
        '#include "states_screens/dialogs/ghost_replay_selection.hpp"\n',
        '#include "states_screens/dialogs/ghost_replay_selection.hpp"\n'
        '#include "states_screens/dialogs/multitouch_settings_dialog.hpp"\n',
        "race setup touch settings dialog include",
    )
    init_anchor = (
        '    DynamicRibbonWidget* w2 = getWidget<DynamicRibbonWidget>("gamemode");\n'
        '    assert( w2 != NULL );\n'
    )
    init_addition = (
        '    SpinnerWidget* race_preset = getWidget<SpinnerWidget>("racepreset");\n'
        '    assert(race_preset != NULL);\n'
        '    race_preset->clearLabels();\n'
        '    race_preset->addLabel(_("Sprint (3 laps)"));\n'
        '    race_preset->addLabel(_("Standard (4 laps)"));\n'
        '    race_preset->addLabel(_("Endurance (8 laps)"));\n'
        '    int preset_value = UserConfigParams::m_mobile_race_preset;\n'
        '    if (preset_value < 0 || preset_value > 2)\n'
        '    {\n'
        '        preset_value = 1;\n'
        '        UserConfigParams::m_mobile_race_preset = preset_value;\n'
        '    }\n'
        '    race_preset->setValue(preset_value);\n'
        '\n'
        '    CheckBoxWidget* telemetry = getWidget<CheckBoxWidget>("telemetry");\n'
        '    assert(telemetry != NULL);\n'
        '    telemetry->setState(UserConfigParams::m_mobile_telemetry);\n'
        '\n'
        + init_anchor
    )
    setup = once(setup, init_anchor, init_addition, "race setup preset initialization")

    callback_anchor = '    else if (name == "gamemode")\n'
    callback_addition = (
        '    else if (name == "racepreset")\n'
        '    {\n'
        '        SpinnerWidget* preset = dynamic_cast<SpinnerWidget*>(widget);\n'
        '        if (preset != NULL)\n'
        '        {\n'
        '            int value = preset->getValue();\n'
        '            if (value < 0 || value > 2) value = 1;\n'
        '            UserConfigParams::m_mobile_race_preset = value;\n'
        '            if (value == 0)\n'
        '            {\n'
        '                UserConfigParams::m_num_laps = 3;\n'
        '                UserConfigParams::m_default_num_karts = 4;\n'
        '            }\n'
        '            else if (value == 1)\n'
        '            {\n'
        '                UserConfigParams::m_num_laps = 4;\n'
        '                UserConfigParams::m_default_num_karts = 4;\n'
        '            }\n'
        '            else\n'
        '            {\n'
        '                UserConfigParams::m_num_laps = 8;\n'
        '                UserConfigParams::m_default_num_karts = 8;\n'
        '            }\n'
        '            RaceManager::get()->setNumKarts(UserConfigParams::m_default_num_karts);\n'
        '            RaceManager::get()->setNumLaps(UserConfigParams::m_num_laps);\n'
        '        }\n'
        '    }\n'
        '    else if (name == "telemetry")\n'
        '    {\n'
        '        CheckBoxWidget* telemetry = dynamic_cast<CheckBoxWidget*>(widget);\n'
        '        if (telemetry != NULL)\n'
        '            UserConfigParams::m_mobile_telemetry = telemetry->getState();\n'
        '    }\n'
        '    else if (name == "touchsetup")\n'
        '    {\n'
        '        new MultitouchSettingsDialog(0.8f, 0.9f);\n'
        '    }\n'
        + callback_anchor
    )
    setup = once(setup, callback_anchor, callback_addition, "race setup feature callbacks")
    race_setup_path.write_text(setup, encoding="utf-8")

    setup_xml = race_setup_gui_path.read_text(encoding="utf-8")
    xml_anchor = '        <spacer height="2%" width="25"/>\n'
    xml_addition = (
        '        <box width="100%" proportion="2" padding="6" layout="vertical-row">\n'
        '            <div width="100%" height="50%" layout="horizontal-row">\n'
        '                <label width="32%" height="100%" text="Quick race" align="left"/>\n'
        '                <spinner id="racepreset" width="68%" align="center"/>\n'
        '            </div>\n'
        '            <div width="100%" height="50%" layout="horizontal-row">\n'
        '                <label width="32%" height="100%" text="Telemetry HUD" align="left"/>\n'
        '                <checkbox id="telemetry" width="16%" align="center"/>\n'
        '                <button id="touchsetup" width="52%" text="Touch controls..."/>\n'
        '            </div>\n'
        '        </box>\n'
        + xml_anchor
    )
    setup_xml = once(setup_xml, xml_anchor, xml_addition, "race setup mobile controls layout")
    race_setup_gui_path.write_text(setup_xml, encoding="utf-8")

    race_gui = race_gui_path.read_text(encoding="utf-8")
    race_gui = once(
        race_gui,
        '#include <limits>\n',
        '#include <limits>\n#include <sstream>\n',
        "race telemetry stream include",
    )
    telemetry_anchor = (
        '    if (!m_is_tutorial)\n'
        '        drawLap(kart, viewport, scaling);\n'
        '    FontDrawer::endBatching();\n'
    )
    telemetry_addition = (
        '    if (!m_is_tutorial)\n'
        '        drawLap(kart, viewport, scaling);\n'
        '\n'
        '    if (UserConfigParams::m_mobile_telemetry)\n'
        '    {\n'
        '        std::ostringstream telemetry_stream;\n'
        '        telemetry_stream << "SPD " << (int)kart->getSpeed()\n'
        '            << " | FPS " << irr_driver->getVideoDriver()->getFPS()\n'
        '            << " | " << StringUtils::timeToString(World::getWorld()->getTime());\n'
        '        core::stringw telemetry_text(telemetry_stream.str().c_str());\n'
        '        gui::ScalableFont* telemetry_font = GUIEngine::getFont();\n'
        '        core::rect<s32> telemetry_pos(\n'
        '            viewport.UpperLeftCorner.X + 12,\n'
        '            viewport.UpperLeftCorner.Y + 12,\n'
        '            viewport.LowerRightCorner.X - 12,\n'
        '            viewport.UpperLeftCorner.Y + 40);\n'
        '        telemetry_font->setScale(0.8f);\n'
        '        telemetry_font->setBlackBorder(true);\n'
        '        telemetry_font->draw(telemetry_text, telemetry_pos,\n'
        '            video::SColor(255, 255, 255, 255), false, false, NULL, true);\n'
        '        telemetry_font->setBlackBorder(false);\n'
        '        telemetry_font->setScale(1.0f);\n'
        '    }\n'
        '    FontDrawer::endBatching();\n'
    )
    race_gui = once(race_gui, telemetry_anchor, telemetry_addition, "optional race telemetry HUD")
    race_gui_path.write_text(race_gui, encoding="utf-8")

def patch_android_vulkan_driver_probe(path: Path) -> None:
    """Provide the SDL driver-probe hook when optional custom-driver injection is disabled.

    This build intentionally uses Android's system Vulkan loader and removes
    SDL's optional Adreno/Freedreno injection code. Upstream still references
    the SDL hook from the ARM64 Vulkan feature probe, so define the matching
    no-custom-driver result on Android ARM64 instead of leaving an unresolved
    native symbol at link time.
    """
    text = path.read_text(encoding="utf-8")
    declaration = 'extern "C" const char* Android_Custom_Vulkan_Driver_In_Use();'
    if text.count(declaration) != 1:
        raise RuntimeError(
            "Unexpected Vulkan driver probe declaration; refusing an unsafe edit"
        )

    replacement = (
        "#if defined(__ANDROID__) && defined(__aarch64__)\n"
        'extern "C" const char* Android_Custom_Vulkan_Driver_In_Use()\n'
        "{\n"
        "    // Custom Vulkan driver injection is disabled; SDL uses libvulkan.so.\n"
        "    return nullptr;\n"
        "}\n"
        "#else\n"
        + declaration + "\n"
        "#endif"
    )
    text = text.replace(declaration, replacement, 1)
    path.write_text(text, encoding="utf-8")


def patch_asset_audio_conversion(path: Path) -> None:
    """Bound Android OGG downsampling time without damaging source audio.

    Some long ambient loops take disproportionately long to decode on CI.
    If decoding exceeds the timeout, keep the original, already-valid OGG and
    continue asset generation. This affects only optional size optimization.
    """
    text = path.read_text(encoding="utf-8")
    original = '    oggdec "$FILE" -o tmp.wav\n'
    if text.count(original) != 1:
        raise RuntimeError(
            "Unexpected generate_assets.sh OGG decoder command; refusing an unsafe edit"
        )

    replacement = (
        "    # Bound optional audio optimization; preserve the source OGG on timeout.\n"
        "    if command -v timeout >/dev/null 2>&1; then\n"
        '        if ! timeout 45s oggdec "$FILE" -o tmp.wav; then\n'
        '            echo "  Keeping original OGG (decode timed out or failed): $FILE"\n'
        "            rm -f tmp.wav tmp.ogg\n"
        "            return 0\n"
        "        fi\n"
        "    else\n"
        '        oggdec "$FILE" -o tmp.wav\n'
        "    fi\n"
    )
    text = text.replace(original, replacement, 1)
    path.write_text(text, encoding="utf-8")


def patch_make_deps(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    text = replace_region_once(
        text,
        "    # libadrenotools (for custom vulkan driver(s))",
        "\n}\n\nif [ -z \"$COMPILE_ARCH\" ]",
        "    # Optional Adreno/Freedreno custom Vulkan-driver build intentionally\n"
        "    # omitted: the required sources are absent from the pinned 1.5 tree.\n",
        "optional Adreno and Freedreno dependency build",
    )
    if "libadrenotools" in text or '"$DIRNAME/../lib/mesa/"' in text:
        raise RuntimeError("make_deps.sh still references unavailable custom-driver sources")
    path.write_text(text, encoding="utf-8")


def install_launcher_icon(android_dir: Path, icon_source: Path) -> None:
    if not icon_source.is_file() or icon_source.stat().st_size == 0:
        raise RuntimeError(f"Launcher icon asset is missing or empty: {icon_source}")

    icon_target = android_dir / "icon-remastered.png"
    adaptive_target = android_dir / "icon-remastered-adaptive-fg.png"
    shutil.copyfile(icon_source, icon_target)

    image_tool = shutil.which("magick") or shutil.which("convert")
    if image_tool is None:
        raise RuntimeError("ImageMagick (magick or convert) is required to create the adaptive icon")

    subprocess.run(
        [image_tool, str(icon_target), "-resize", "660x660", "-background", "white",
         "-gravity", "center", "-extent", "1024x1024", str(adaptive_target)],
        check=True,
    )

    make_script = android_dir / "make.sh"
    make_text = make_script.read_text(encoding="utf-8")
    replacements = {
        "APP_ICON_RELEASE": '$DIRNAME/icon-remastered.png',
        "APP_ICON_BETA": '$DIRNAME/icon-remastered.png',
        "APP_ICON_DEBUG": '$DIRNAME/icon-remastered.png',
        "APP_ICON_ADAPTIVE_FG_RELEASE": '$DIRNAME/icon-remastered-adaptive-fg.png',
        "APP_ICON_ADAPTIVE_FG_BETA": '$DIRNAME/icon-remastered-adaptive-fg.png',
        "APP_ICON_ADAPTIVE_FG_DEBUG": '$DIRNAME/icon-remastered-adaptive-fg.png',
    }
    for variable, value in replacements.items():
        pattern = rf"(?m)^export {re.escape(variable)}=.*$"
        make_text, count = re.subn(pattern, f'export {variable}="{value}"', make_text)
        if count != 1:
            raise RuntimeError(f"Expected exactly one {variable} assignment in android/make.sh; got {count}")
    make_script.write_text(make_text, encoding="utf-8")


def prepare(upstream_root: Path, icon_source: Path) -> None:
    android_dir = upstream_root / "android"
    if not (android_dir / "Android.mk").is_file() or not (android_dir / "make_deps.sh").is_file():
        raise RuntimeError(f"Pinned upstream Android build files not found under {android_dir}")
    patch_android_mk(android_dir / "Android.mk")
    patch_make_deps(android_dir / "make_deps.sh")
    patch_graphical_restrictions(upstream_root / "data" / "graphical_restrictions.xml")
    patch_android_visual_defaults(upstream_root / "src" / "main_android.cpp")
    patch_mobile_quality_of_life(
        upstream_root / "src" / "config" / "user_config.hpp",
        upstream_root / "src" / "states_screens" / "race_setup_screen.cpp",
        upstream_root / "data" / "gui" / "screens" / "race_setup.stkgui",
        upstream_root / "src" / "states_screens" / "race_gui.cpp",
    )
    patch_asset_audio_conversion(android_dir / "generate_assets.sh")
    patch_android_vulkan_driver_probe(
        upstream_root / "lib" / "graphics_engine" / "src" / "ge_vulkan_features.cpp"
    )

    install_launcher_icon(android_dir, icon_source)


def main() -> int:
    if (len(sys.argv) == 3 and sys.argv[1] == "--ensure-and-patch-sdl-vulkan"):
        lib_root = Path(sys.argv[2]).resolve()
        sdl_vulkan = ensure_sdl_android_vulkan(lib_root)
        patch_sdl_android_vulkan(sdl_vulkan)
        print(f"Patched pinned SDL source at {sdl_vulkan}: optional Adreno injection disabled.")
        return 0

    if len(sys.argv) == 3 and sys.argv[1] == "--patch-sdl-vulkan":
        sdl_vulkan = Path(sys.argv[2]).resolve()
        if not sdl_vulkan.is_file():
            raise RuntimeError(f"Bundled SDL Android Vulkan source not found: {sdl_vulkan}")
        patch_sdl_android_vulkan(sdl_vulkan)
        print("Patched bundled SDL: optional Adreno custom-driver injection disabled.")
        return 0

    if len(sys.argv) == 3 and sys.argv[1] == "--patch-vulkan-driver-probe":
        source = Path(sys.argv[2]).resolve()
        if not source.is_file():
            raise RuntimeError(f"Vulkan driver probe source not found: {source}")
        patch_android_vulkan_driver_probe(source)
        print("Patched Android ARM64 Vulkan probe to use the system Vulkan loader.")
        return 0

    if len(sys.argv) != 3:
        print(
            f"Usage: {Path(sys.argv[0]).name} <upstream-root> <launcher-icon.png> "
            "OR --ensure-and-patch-sdl-vulkan <lib-root> OR --patch-sdl-vulkan <SDL_androidvulkan.c>",
            file=sys.stderr,
        )
        return 2
    upstream_root = Path(sys.argv[1]).resolve()
    icon_source = Path(sys.argv[2]).resolve()
    prepare(upstream_root, icon_source)
    print("Prepared Android build: Remastered icon installed; mobile graphics defaults configured.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"prepare-upstream-android: ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
