import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate-realistic-content.py"
SPEC = importlib.util.spec_from_file_location("validate_realistic_content", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
if SPEC and SPEC.loader:
    SPEC.loader.exec_module(MODULE)


class RealisticContentValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "realistic"
        self.assets = self.root / "assets"
        (self.assets / "karts").mkdir(parents=True)
        (self.assets / "tracks").mkdir(parents=True)
        self.karts = [f"kart-{i:02d}" for i in range(42)]
        self.tracks = [f"track-{i:02d}" for i in range(8)]
        for kart_id in self.karts:
            (self.assets / "karts" / kart_id).mkdir()
        for track_id in self.tracks:
            (self.assets / "tracks" / track_id).mkdir()
        self.write_valid_manifests()

    def tearDown(self):
        self.temp.cleanup()

    def write_valid_manifests(self, kart_ids=None, track_ids=None, omit=None):
        kart_ids = self.karts if kart_ids is None else kart_ids
        track_ids = self.tracks if track_ids is None else track_ids
        omit = set(omit or ())
        self.data.mkdir(parents=True, exist_ok=True)
        kart_rows = []
        for kart_id in kart_ids:
            if kart_id in omit:
                continue
            kart_rows.append(
                f'<kart id="{kart_id}" asset="karts/{kart_id}" class="standard">'
                '<physics mass="35" center-of-mass-y="0.2" '
                'suspension-stiffness="5.8" suspension-damping="0.85" '
                'suspension-travel="0.15" torque="120" redline-rpm="9000" '
                'brake-balance="0.55" tire-grip="1.0" drivetrain="4wd" '
                'front-torque-split="0.4" />'
                '</kart>'
            )
        (self.data / "kart_profiles.xml").write_text(
            '<realistic-karts version="1">' + "".join(kart_rows) + '</realistic-karts>',
            encoding="utf-8",
        )
        track_rows = []
        for track_id in track_ids:
            if track_id in omit:
                continue
            conditions = (
                '<condition id="normal" wetness="0" active-rain="false" />'
                '<condition id="wet" wetness="0.55" active-rain="false" />'
                '<condition id="rainy" wetness="0.25" active-rain="true" '
                'wetness-rate="0.03" />'
            )
            track_rows.append(
                f'<track id="{track_id}" asset="tracks/{track_id}">{conditions}</track>'
            )
        (self.data / "track_profiles.xml").write_text(
            '<realistic-tracks version="1">' + "".join(track_rows) + '</realistic-tracks>',
            encoding="utf-8",
        )
        (self.data / "surface_profiles.xml").write_text(
            '<surface-profiles version="1">'
            '<surface id="asphalt" grip="1.0" />'
            '<surface id="concrete" grip="0.95" />'
            '<surface id="dirt" grip="0.75" />'
            '<surface id="gravel" grip="0.65" />'
            '<surface id="grass" grip="0.55" />'
            '<surface id="neutral" grip="1.0" />'
            '</surface-profiles>',
            encoding="utf-8",
        )

    def validate(self):
        return MODULE.validate_content(self.data, self.assets)

    def test_accepts_exactly_42_karts_8_tracks_and_all_conditions(self):
        self.assertEqual([], self.validate())

    def test_rejects_41_karts(self):
        self.write_valid_manifests(kart_ids=self.karts[:-1])
        errors = self.validate()
        self.assertTrue(any("expected exactly 42" in error for error in errors), errors)

    def test_rejects_43_karts(self):
        self.write_valid_manifests(kart_ids=self.karts + ["kart-extra"])
        errors = self.validate()
        self.assertTrue(any("expected exactly 42" in error for error in errors), errors)

    def test_rejects_7_tracks(self):
        self.write_valid_manifests(track_ids=self.tracks[:-1])
        errors = self.validate()
        self.assertTrue(any("expected exactly 8" in error for error in errors), errors)

    def test_rejects_9_tracks(self):
        self.write_valid_manifests(track_ids=self.tracks + ["track-extra"])
        errors = self.validate()
        self.assertTrue(any("expected exactly 8" in error for error in errors), errors)

    def test_rejects_duplicate_kart_ids(self):
        self.write_valid_manifests(kart_ids=self.karts[:-1] + [self.karts[0]])
        errors = self.validate()
        self.assertTrue(any("duplicate kart id" in error for error in errors), errors)

    def test_rejects_duplicate_track_ids(self):
        self.write_valid_manifests(track_ids=self.tracks[:-1] + [self.tracks[0]])
        errors = self.validate()
        self.assertTrue(any("duplicate track id" in error for error in errors), errors)

    def test_rejects_missing_asset_reference(self):
        (self.assets / "karts" / self.karts[4]).rmdir()
        errors = self.validate()
        self.assertTrue(any("asset path does not exist" in error for error in errors), errors)

    def test_rejects_missing_required_physics_attribute(self):
        path = self.data / "kart_profiles.xml"
        text = path.read_text(encoding="utf-8").replace(' torque="120"', "", 1)
        path.write_text(text, encoding="utf-8")
        errors = self.validate()
        self.assertTrue(any("missing required physics attribute 'torque'" in error for error in errors), errors)

    def test_rejects_missing_wet_condition(self):
        path = self.data / "track_profiles.xml"
        text = path.read_text(encoding="utf-8").replace(
            '<condition id="wet" wetness="0.55" active-rain="false" />', "", 1
        )
        path.write_text(text, encoding="utf-8")
        errors = self.validate()
        self.assertTrue(any("missing condition 'wet'" in error for error in errors), errors)

    def test_rejects_missing_rainy_definition(self):
        path = self.data / "track_profiles.xml"
        text = path.read_text(encoding="utf-8").replace(
            '<condition id="rainy" wetness="0.25" active-rain="true" wetness-rate="0.03" />', "", 1
        )
        path.write_text(text, encoding="utf-8")
        errors = self.validate()
        self.assertTrue(any("missing condition 'rainy'" in error for error in errors), errors)

    def test_rejects_path_traversal_in_asset_reference(self):
        path = self.data / "kart_profiles.xml"
        text = path.read_text(encoding="utf-8").replace('asset="karts/kart-00"', 'asset="../outside"', 1)
        path.write_text(text, encoding="utf-8")
        errors = self.validate()
        self.assertTrue(any("unsafe asset path" in error for error in errors), errors)

    def test_rejects_surface_profiles_without_neutral_fallback(self):
        path = self.data / "surface_profiles.xml"
        path.write_text(
            '<surface-profiles version="1"><surface id="asphalt" grip="1.0" /></surface-profiles>',
            encoding="utf-8",
        )
        errors = self.validate()
        self.assertTrue(any("neutral" in error.lower() for error in errors), errors)

    def test_allow_missing_only_skips_when_every_manifest_is_absent(self):
        empty_data = self.root / "empty-realistic"
        errors = MODULE.validate_content(empty_data, self.assets, allow_missing=True)
        self.assertEqual([], errors)

    def test_rejects_partial_manifest_set_even_when_missing_is_allowed(self):
        (self.data / "track_profiles.xml").unlink()
        errors = MODULE.validate_content(self.data, self.assets, allow_missing=True)
        self.assertTrue(any("missing required manifest" in error for error in errors), errors)

    def test_rejects_non_finite_physics_values(self):
        path = self.data / "kart_profiles.xml"
        text = path.read_text(encoding="utf-8").replace('mass="35"', 'mass="nan"', 1)
        path.write_text(text, encoding="utf-8")
        errors = self.validate()
        self.assertTrue(any("mass" in error and "between" in error for error in errors), errors)

    def test_rejects_duplicate_track_conditions(self):
        path = self.data / "track_profiles.xml"
        text = path.read_text(encoding="utf-8").replace(
            '<condition id="wet" wetness="0.55" active-rain="false" />',
            '<condition id="wet" wetness="0.55" active-rain="false" />'
            '<condition id="wet" wetness="0.55" active-rain="false" />',
            1,
        )
        path.write_text(text, encoding="utf-8")
        errors = self.validate()
        self.assertTrue(any("duplicate condition 'wet'" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
