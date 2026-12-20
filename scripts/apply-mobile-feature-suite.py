#!/usr/bin/env python3
"""Apply the mobile feature suite to the pinned SuperTuxKart 1.5 source.

Edits are exact-match and fail-closed so a changed upstream source cannot be
silently modified at the wrong location.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path


def replace_once(text: str, old: str, new: str, description: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(
            f"Expected exactly one source anchor for {description}; found {count}"
        )
    return text.replace(old, new, 1)


def edit_file(root: Path, relative: str, transform) -> None:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Required upstream source file is missing: {relative}")
    original = path.read_text(encoding="utf-8")
    updated = transform(original)
    if updated == original:
        raise RuntimeError(f"Mobile feature patch made no change to {relative}")
    path.write_text(updated, encoding="utf-8")


def patch_race_setup(text: str) -> str:
    text = replace_once(
        text,
        '#include "race/race_manager.hpp"\n',
        '#include "race/race_manager.hpp"\n'
        '#include "race/mobile_feature_presets.hpp"\n',
        "quick-race preset helper include",
    )
    text = replace_once(
        text,
        '    DynamicRibbonWidget* w2 = getWidget<DynamicRibbonWidget>("gamemode");\n',
        '    SpinnerWidget* race_preset = getWidget<SpinnerWidget>("racepreset");\n'
        '    assert(race_preset != NULL);\n'
        '    race_preset->clearLabels();\n'
        '    race_preset->addLabel(_("Sprint (3 laps, 4 karts)"));\n'
        '    race_preset->addLabel(_("Classic (4 laps, 8 karts)"));\n'
        '    race_preset->addLabel(_("Endurance (8 laps, 12 karts)"));\n'
        '    race_preset->addLabel(_("Custom"));\n'
        '    const unsigned int normal_race_karts =\n'
        '        UserConfigParams::m_num_karts_per_gamemode[\n'
        '            static_cast<unsigned int>(RaceManager::MINOR_MODE_NORMAL_RACE)];\n'
        '    const int selected_preset = MobileFeaturePresets::findQuickRacePreset(\n'
        '        UserConfigParams::m_num_laps, normal_race_karts);\n'
        '    if (selected_preset >= 0)\n'
        '        race_preset->setValue(selected_preset);\n'
        '    else\n'
        '        race_preset->setValue(3);\n\n'
        '    DynamicRibbonWidget* w2 = getWidget<DynamicRibbonWidget>("gamemode");\n',
        "quick-race preset initialization",
    )
    text = replace_once(
        text,
        '    else if (name == "gamemode")\n',
        '    else if (name == "racepreset")\n'
        '    {\n'
        '        SpinnerWidget* preset_spinner = dynamic_cast<SpinnerWidget*>(widget);\n'
        '        if (preset_spinner == NULL)\n'
        '            return;\n'
        '        MobileFeaturePresets::QuickRacePreset preset;\n'
        '        if (!MobileFeaturePresets::getQuickRacePreset(\n'
        '                preset_spinner->getValue(), &preset))\n'
        '            return;\n'
        '        UserConfigParams::m_num_laps = preset.laps;\n'
        '        UserConfigParams::m_num_karts_per_gamemode[\n'
        '            static_cast<unsigned int>(RaceManager::MINOR_MODE_NORMAL_RACE)] =\n'
        '                preset.total_karts;\n'
        '    }\n'
        '    else if (name == "gamemode")\n',
        "quick-race preset event handler",
    )
    return text


def patch_track_info(text: str) -> str:
    text = replace_once(
        text,
        '#include "race/race_manager.hpp"\n',
        '#include "race/race_manager.hpp"\n'
        '#include "race/mobile_feature_presets.hpp"\n',
        "track info preset helper include",
    )
    return replace_once(
        text,
        '        m_target_value_spinner->setValue(m_track->getActualNumberOfLap());\n',
        '        int default_laps = m_track->getActualNumberOfLap();\n'
        '        const unsigned int normal_race_karts =\n'
        '            UserConfigParams::m_num_karts_per_gamemode[\n'
        '                static_cast<unsigned int>(RaceManager::MINOR_MODE_NORMAL_RACE)];\n'
        '        if (RaceManager::get()->getMinorMode() == RaceManager::MINOR_MODE_NORMAL_RACE &&\n'
        '            MobileFeaturePresets::findQuickRacePreset(\n'
        '                UserConfigParams::m_num_laps, normal_race_karts) >= 0)\n'
        '            default_laps = UserConfigParams::m_num_laps;\n'
        '        m_target_value_spinner->setValue(default_laps);\n',
        "quick-race preset lap propagation",
    )


def patch_fps_overlay(text: str) -> str:
    anchor = (
        '    }\n\n'
        '    static video::SColor fpsColor = video::SColor(255, 255, 255, 255);\n'
    )
    replacement = (
        '    }\n\n'
        '    // FPS-derived frame time is an estimate, not a GPU timestamp.\n'
        '    const int estimated_frame_time_ms = fps > 0 ? 1000 / fps : 0;\n'
        '    fps_string += StringUtils::insertValues(\n'
        '        L" - ~%d ms/frame", estimated_frame_time_ms);\n\n'
        '    static video::SColor fpsColor = video::SColor(255, 255, 255, 255);\n'
    )
    return replace_once(text, anchor, replacement, "FPS frame-time estimate")


def patch_ghost_defaults(text: str) -> str:
    return replace_once(
        text,
        '    m_best_times_toggle_widget->setState(/* default value */ false);\n',
        '    // Start with the fastest saved replay per track/configuration.\n'
        '    m_best_times_toggle_widget->setState(/* default value */ true);\n',
        "best-time ghost filter default",
    )


def patch_touch_editor(text: str) -> str:
    return replace_once(
        text,
        '                                                _("Touch Device")).c_str(), 4);\n',
        '                                                _("Touch Control Editor")).c_str(), 4);\n',
        "touch control editor label",
    )


def patch_touch_dialog(text: str) -> str:
    return replace_once(
        text,
        'text="Touch Device Settings" />',
        'text="Touch Control Editor" />',
        "touch control editor title",
    )


def patch_ui_telemetry_label(text: str) -> str:
    return replace_once(
        text,
        'text="Display FPS" word_wrap="true"/>',
        'text="Performance overlay (FPS + estimated frame time)" word_wrap="true"/>',
        "performance overlay label",
    )


def patch_race_setup_xml(text: str) -> str:
    return replace_once(
        text,
        '        </box>\n'
        '        <spacer height="2%" width="25"/>\n\n'
        '        <tiny-header width="100%" text="Select a game mode"',
        '        </box>\n'
        '        <spacer height="1%" width="25"/>\n'
        '        <div width="100%" height="fit" layout="horizontal-row">\n'
        '            <label width="42%" height="100%" I18N="In race setup" text="Quick race preset" align="left"/>\n'
        '            <spinner id="racepreset" width="58%" min_value="0" max_value="3" align="center"/>\n'
        '        </div>\n'
        '        <spacer height="1%" width="25"/>\n\n'
        '        <tiny-header width="100%" text="Select a game mode"',
        "quick-race preset UI",
    )


def apply(upstream_root: Path, overlay_root: Path) -> None:
    helper_source = (
        overlay_root / "patches" / "realistic-driving-mode" /
        "include" / "mobile_feature_presets.hpp"
    )
    helper_target = upstream_root / "src" / "race" / "mobile_feature_presets.hpp"
    if not helper_source.is_file():
        raise RuntimeError(f"Missing project helper: {helper_source}")
    if helper_target.exists():
        raise RuntimeError(f"Refusing to overwrite upstream file: {helper_target}")
    helper_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(helper_source, helper_target)

    edit_file(upstream_root, "src/states_screens/race_setup_screen.cpp", patch_race_setup)
    edit_file(upstream_root, "src/states_screens/track_info_screen.cpp", patch_track_info)
    edit_file(upstream_root, "src/graphics/irr_driver.cpp", patch_fps_overlay)
    edit_file(
        upstream_root, "src/states_screens/ghost_replay_selection.cpp",
        patch_ghost_defaults
    )
    edit_file(
        upstream_root, "src/states_screens/options/options_screen_input.cpp",
        patch_touch_editor
    )
    edit_file(
        upstream_root, "data/gui/dialogs/android/multitouch_settings.stkgui",
        patch_touch_dialog
    )
    edit_file(
        upstream_root, "data/gui/screens/options/options_ui.stkgui",
        patch_ui_telemetry_label
    )
    edit_file(
        upstream_root, "data/gui/screens/race_setup.stkgui",
        patch_race_setup_xml
    )


def main() -> int:
    if len(sys.argv) != 3:
        print(
            f"Usage: {Path(sys.argv[0]).name} <upstream-root> <overlay-root>",
            file=sys.stderr,
        )
        return 2
    upstream_root = Path(sys.argv[1]).resolve()
    overlay_root = Path(sys.argv[2]).resolve()
    apply(upstream_root, overlay_root)
    print("Applied Remastered mobile feature suite.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError) as exc:
        print(f"apply-mobile-feature-suite: ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
