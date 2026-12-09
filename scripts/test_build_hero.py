"""Tests for scripts/build_hero.py. Run: python3 -m unittest discover -s scripts"""
import contextlib
import io
import math
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET  # parses only the generator's own output
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_hero as hero  # noqa: E402

SVG_NS = "{http://www.w3.org/2000/svg}"


class TrajectoryTest(unittest.TestCase):
    def test_loop_starts_and_ends_at_ket_zero(self):
        points = hero.trajectory()
        self.assertAlmostEqual(points[0][0], 0.0)
        self.assertAlmostEqual(points[-1][0], 0.0)

    def test_loop_reaches_ket_one_halfway(self):
        points = hero.trajectory()
        self.assertAlmostEqual(points[len(points) // 2][0], math.pi)

    def test_first_and_last_sample_project_to_the_same_point(self):
        points = hero.trajectory()
        first, last = hero.project(*points[0]), hero.project(*points[-1])
        for a, b in zip(first, last):
            self.assertAlmostEqual(a, b, places=6)


class ProjectionTest(unittest.TestCase):
    def test_poles_sit_on_the_vertical_axis(self):
        north_x, north_y, _ = hero.project(0.0, 0.0)
        south_x, south_y, _ = hero.project(math.pi, 0.0)
        self.assertAlmostEqual(north_x, 0.0)
        self.assertAlmostEqual(south_x, 0.0)
        self.assertLess(north_y, 0, "|0> is drawn at the top (SVG y grows downwards)")
        self.assertAlmostEqual(north_y, -south_y)

    def test_every_sample_stays_inside_the_sphere_outline(self):
        for theta, phi in hero.trajectory():
            x, y, depth = hero.project(theta, phi)
            self.assertLessEqual(math.hypot(x, y), hero.R + 1e-9)
            self.assertLessEqual(abs(depth), 1 + 1e-9)

    def test_x_axis_points_down_left_and_towards_the_viewer(self):
        x, y, depth = hero.project(math.pi / 2, 0.0)
        self.assertLess(x, 0)
        self.assertGreater(y, 0)
        self.assertGreater(depth, 0)


class ProbabilityTest(unittest.TestCase):
    def test_born_rule_at_the_poles_and_the_equator(self):
        self.assertAlmostEqual(hero.p_works(0.0), 1.0)
        self.assertAlmostEqual(hero.p_works(math.pi), 0.0)
        self.assertAlmostEqual(hero.p_works(math.pi / 2), 0.5)


class CatTest(unittest.TestCase):
    def test_pupils_stay_inside_the_eyes_while_tracking(self):
        for theta, phi in hero.trajectory():
            x, y, _ = hero.project(theta, phi)
            dx, dy = hero.pupil_offset(hero.CX + x, hero.CY + y)
            self.assertLessEqual(abs(dx) + hero.PUPIL_RX, hero.EYE_RX)
            self.assertLessEqual(abs(dy) + hero.PUPIL_RY, hero.EYE_RY)

    def test_cat_looks_up_at_ket_zero_and_down_at_ket_one(self):
        north_x, north_y, _ = hero.project(0.0, 0.0)
        south_x, south_y, _ = hero.project(math.pi, 0.0)
        _, up = hero.pupil_offset(hero.CX + north_x, hero.CY + north_y)
        _, down = hero.pupil_offset(hero.CX + south_x, hero.CY + south_y)
        self.assertLess(up, 0)
        self.assertGreater(down, 0)


class SvgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svg = hero.build_svg()
        cls.root = ET.fromstring(cls.svg)

    def test_is_well_formed_svg_with_a_viewbox(self):
        self.assertEqual(self.root.tag, SVG_NS + "svg")
        self.assertEqual(self.root.get("viewBox"), "0 0 %d %d" % (hero.WIDTH, hero.HEIGHT))

    def test_has_an_accessible_name(self):
        self.assertIsNotNone(self.root.find(SVG_NS + "title"))
        self.assertIsNotNone(self.root.find(SVG_NS + "desc"))

    def test_is_self_contained(self):
        """GitHub serves README images sandboxed: no scripts, no external resources."""
        self.assertIsNone(self.root.find(".//" + SVG_NS + "script"))
        without_namespace = self.svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
        self.assertNotRegex(without_namespace, r"https?://")
        self.assertNotIn("@import", self.svg)

    def test_every_sampled_animation_has_one_value_per_sample(self):
        animations = [
            el for el in self.root.iter()
            if el.tag in (SVG_NS + "animate", SVG_NS + "animateTransform")
        ]
        self.assertGreaterEqual(len(animations), 6)
        for el in animations:
            values = el.get("values").split(";")
            self.assertEqual(len(values), hero.SAMPLES + 1, el.get("attributeName"))
            self.assertEqual(el.get("dur"), hero.DURATION)
            self.assertEqual(el.get("repeatCount"), "indefinite")

    def test_probability_bar_never_overflows_its_track(self):
        bar = next(
            el for el in self.root.iter(SVG_NS + "animate")
            if el.get("attributeName") == "width"
        )
        widths = [float(v) for v in bar.get("values").split(";")]
        self.assertAlmostEqual(max(widths), hero.BAR_WIDTH, places=1)
        self.assertAlmostEqual(min(widths), 0.0, places=1)

    def test_honours_reduced_motion(self):
        self.assertRegex(self.svg, r"@media\s*\(prefers-reduced-motion:\s*reduce\)")
        classes = {c for el in self.root.iter() for c in (el.get("class") or "").split()}
        self.assertIn("moving", classes)
        self.assertIn("static", classes)

    def test_colours_are_only_set_through_the_palette(self):
        """Every colour lives in the <style> palette, so a re-theme is one edit."""
        body = self.svg.split("</style>", 1)[1]
        self.assertEqual(re.findall(r"#[0-9A-Fa-f]{6}\b", body), [])


class SchemeTest(unittest.TestCase):
    def test_default_scheme_follows_the_readers_setting(self):
        """GitHub shows the README on a light or a dark page, by the reader's setting."""
        self.assertIn("@media (prefers-color-scheme:dark)", hero.build_svg())

    def test_dark_scheme_is_fixed_to_the_dark_palette(self):
        """arcelabs.com is dark for every visitor, whatever their system setting."""
        svg = hero.build_svg(scheme="dark")
        self.assertNotIn("prefers-color-scheme", svg)
        for name, colour in hero.DARK.items():
            self.assertIn("--%s:%s" % (name, colour), svg)
        ET.fromstring(svg)

    def test_schemes_differ_only_in_the_palette(self):
        default, dark = hero.build_svg(), hero.build_svg(scheme="dark")
        self.assertEqual(default.split("</style>", 1)[1], dark.split("</style>", 1)[1])

    def test_unknown_scheme_is_rejected(self):
        with self.assertRaises(ValueError):
            hero.build_svg(scheme="sepia")


class LayoutTest(unittest.TestCase):
    def test_default_layout_is_the_wide_readme_banner(self):
        root = ET.fromstring(hero.build_svg())
        self.assertEqual(root.get("viewBox"), "0 0 %d %d" % hero.SIZES["wide"])

    def test_stacked_layout_has_its_own_canvas(self):
        root = ET.fromstring(hero.build_svg(layout="stacked"))
        width, height = hero.SIZES["stacked"]
        self.assertEqual(root.get("viewBox"), "0 0 %d %d" % (width, height))
        self.assertEqual((root.get("width"), root.get("height")), (str(width), str(height)))

    def test_readout_fits_on_the_canvas_in_every_layout(self):
        for layout, (width, height) in hero.SIZES.items():
            dx, dy = hero.READOUT_OFFSET[layout]
            self.assertGreaterEqual(hero.BAR_X + dx, 0, layout)
            self.assertLessEqual(hero.BAR_X + hero.BAR_WIDTH + dx, width, layout)
            self.assertLessEqual(hero.READOUT_BOTTOM + dy, height, layout)

    def test_stacked_readout_sits_below_the_sphere_and_its_label(self):
        _, dy = hero.READOUT_OFFSET["stacked"]
        self.assertGreater(hero.READOUT_TOP + dy, hero.CY + hero.R + 26)

    def test_stacked_readout_is_centred(self):
        dx, _ = hero.READOUT_OFFSET["stacked"]
        width, _ = hero.SIZES["stacked"]
        left = hero.BAR_X + dx
        self.assertAlmostEqual(left, width - (left + hero.BAR_WIDTH))

    def test_layouts_share_the_same_drawing(self):
        """Only the canvas and the readout's position change, never the animation."""
        def animations(svg):
            return re.findall(r'values="[^"]*"', svg)
        self.assertEqual(animations(hero.build_svg()), animations(hero.build_svg(layout="stacked")))

    def test_unknown_layout_is_rejected(self):
        with self.assertRaises(ValueError):
            hero.build_svg(layout="diagonal")


class CommandLineTest(unittest.TestCase):
    def test_site_option_writes_the_dark_stacked_variant_to_the_given_path(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "bloch-cat.svg"
            with contextlib.redirect_stdout(io.StringIO()):
                hero.main(["--site", str(target)])
            self.assertEqual(
                target.read_text(encoding="utf-8"), hero.build_svg(scheme="dark", layout="stacked"))

    def test_unknown_arguments_exit_with_the_usage(self):
        with self.assertRaises(SystemExit) as raised:
            hero.main(["--sepia"])
        self.assertIn("Usage", str(raised.exception))


class CommittedAssetTest(unittest.TestCase):
    def test_committed_svg_matches_the_generator(self):
        self.assertTrue(hero.OUT.exists(), "run: python3 scripts/build_hero.py")
        self.assertEqual(hero.OUT.read_text(encoding="utf-8"), hero.build_svg())


if __name__ == "__main__":
    unittest.main()
