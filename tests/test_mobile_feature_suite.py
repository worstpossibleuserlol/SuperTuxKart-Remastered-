from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "apply-mobile-feature-suite.py"
SPEC = importlib.util.spec_from_file_location("apply_mobile_feature_suite", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class MobileFeaturePatchTests(unittest.TestCase):
    def test_quick_race_preset_menu_and_handler_are_added(self) -> None:
        source = (
            '#include "race/race_manager.hpp"\n'
            '    DynamicRibbonWidget* w2 = getWidget<DynamicRibbonWidget>("gamemode");\n'
            '    else if (name == "gamemode")\n'
        )
        result = MODULE.patch_race_setup(source)
        self.assertIn("race/mobile_feature_presets.hpp", result)
        self.assertIn('getWidget<SpinnerWidget>("racepreset")', result)
        self.assertIn("Sprint (3 laps, 4 karts)", result)
        self.assertIn("Classic (4 laps, 8 karts)", result)
        self.assertIn("Endurance (8 laps, 12 karts)", result)
        self.assertIn('race_preset->addLabel(_("Custom"))', result)
        self.assertIn("race_preset->setValue(3)", result)
        self.assertIn('else if (name == "racepreset")', result)
        self.assertIn("preset.total_karts", result)

    def test_quick_race_preset_laps_propagate_to_track_setup(self) -> None:
        source = (
            '#include "race/race_manager.hpp"\n'
            '        m_target_value_spinner->setValue(m_track->getActualNumberOfLap());\n'
        )
        result = MODULE.patch_track_info(source)
        self.assertIn("mobile_feature_presets.hpp", result)
        self.assertIn("default_laps = UserConfigParams::m_num_laps", result)

    def test_performance_overlay_reports_estimated_frame_time(self) -> None:
        source = (
            '    }\n\n'
            '    static video::SColor fpsColor = video::SColor(255, 255, 255, 255);\n'
        )
        result = MODULE.patch_fps_overlay(source)
        self.assertIn("1000 / fps", result)
        self.assertIn("~%d ms/frame", result)
        self.assertIn("not a GPU timestamp", result)

    def test_best_time_ghost_filter_defaults_on(self) -> None:
        source = '    m_best_times_toggle_widget->setState(/* default value */ false);\n'
        result = MODULE.patch_ghost_defaults(source)
        self.assertIn('setState(/* default value */ true)', result)

    def test_touch_editor_is_renamed_without_changing_controls(self) -> None:
        source = '                                                _("Touch Device")).c_str(), 4);\n'
        result = MODULE.patch_touch_editor(source)
        self.assertIn("Touch Control Editor", result)

        dialog = '<header text="Touch Device Settings" />'
        self.assertIn("Touch Control Editor", MODULE.patch_touch_dialog(dialog))

    def test_interface_label_and_race_setup_xml_are_extended(self) -> None:
        ui = 'text="Display FPS" word_wrap="true"/>'
        self.assertIn("estimated frame time", MODULE.patch_ui_telemetry_label(ui))

        race = (
            '        </box>\n'
            '        <spacer height="2%" width="25"/>\n\n'
            '        <tiny-header width="100%" text="Select a game mode"'
        )
        patched = MODULE.patch_race_setup_xml(race)
        self.assertIn('spinner id="racepreset"', patched)
        self.assertIn("Quick race preset", patched)

    def test_patchers_fail_closed_when_upstream_context_changes(self) -> None:
        with self.assertRaises(RuntimeError):
            MODULE.patch_ghost_defaults("upstream changed")


if __name__ == "__main__":
    unittest.main()
