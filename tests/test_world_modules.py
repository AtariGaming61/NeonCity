import unittest

import main
from settings import WEB_DIR
from shaders import SHADERS
from world_generator import generate_city_grid


class WorldModuleTests(unittest.TestCase):
    def test_grid_dimensions(self):
        grid = generate_city_grid()
        self.assertEqual(len(grid["xs"]), len(grid["widthsX"]))
        self.assertEqual(len(grid["zs"]), len(grid["widthsZ"]))
        self.assertEqual(grid["xs"], sorted(set(grid["xs"])))
        self.assertEqual(grid["zs"], sorted(set(grid["zs"])))
        self.assertEqual(grid["xs"][0], -414)
        self.assertEqual(grid["widthsX"][0], 19)

    def test_shader_sources_are_embedded(self):
        for name, kind in SHADERS:
            source = (WEB_DIR / "shaders" / (name + ".glsl")).read_text(encoding="utf8")
            self.assertIn(f'<script id="{name}" type="{kind}">{source}</script>', main.PAGE)
