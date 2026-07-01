from __future__ import annotations

import unittest
from pathlib import Path

from draw2rfa.recipe import CircularExtrusion, RecipeError, load_recipe, parse_recipe


ROOT = Path(__file__).resolve().parents[1]


class RecipeTests(unittest.TestCase):
    def test_loads_example_recipe(self) -> None:
        recipe = load_recipe(ROOT / "examples" / "simple_window.recipe.json")

        self.assertEqual(recipe.family.name, "Simple Window")
        self.assertEqual(recipe.parameter_default("Width"), 1200)
        self.assertEqual(recipe.geometry[0].id, "outer_frame")
        self.assertEqual(recipe.materials[1].name, "Glass")
        self.assertEqual(recipe.materials[1].transparency, 65)
        self.assertIsInstance(recipe.geometry[2], CircularExtrusion)

    def test_rejects_unknown_parameter_reference(self) -> None:
        with self.assertRaisesRegex(RecipeError, "unknown width parameter"):
            parse_recipe(
                {
                    "family": {"name": "Broken", "category": "Generic Models"},
                    "parameters": [],
                    "geometry": [
                        {
                            "id": "body",
                            "kind": "rectangular_extrusion",
                            "width": {"parameter": "Missing"},
                            "height": 100,
                            "depth": 10,
                        }
                    ],
                }
            )

    def test_rejects_unknown_material_when_materials_are_declared(self) -> None:
        with self.assertRaisesRegex(RecipeError, "unknown material"):
            parse_recipe(
                {
                    "family": {"name": "Broken", "category": "Generic Models"},
                    "materials": [{"name": "Frame", "color": "#5B6770"}],
                    "geometry": [
                        {
                            "id": "body",
                            "kind": "rectangular_extrusion",
                            "width": 100,
                            "height": 100,
                            "depth": 10,
                            "material": "Glass",
                        }
                    ],
                }
            )

    def test_rejects_non_positive_dimensions(self) -> None:
        with self.assertRaisesRegex(RecipeError, "positive number"):
            parse_recipe(
                {
                    "family": {"name": "Broken", "category": "Generic Models"},
                    "geometry": [
                        {
                            "id": "body",
                            "kind": "rectangular_extrusion",
                            "width": 0,
                            "height": 100,
                            "depth": 10,
                        }
                    ],
                }
            )

    def test_rejects_circular_extrusion_without_single_size(self) -> None:
        with self.assertRaisesRegex(RecipeError, "exactly one of radius or diameter"):
            parse_recipe(
                {
                    "family": {"name": "Broken", "category": "Generic Models"},
                    "geometry": [
                        {
                            "id": "knob",
                            "kind": "circular_extrusion",
                            "radius": 10,
                            "diameter": 20,
                            "depth": 5,
                        }
                    ],
                }
            )

    def test_rejects_empty_geometry(self) -> None:
        with self.assertRaisesRegex(RecipeError, "at least one"):
            parse_recipe(
                {
                    "family": {"name": "Broken", "category": "Generic Models"},
                    "geometry": [],
                }
            )


if __name__ == "__main__":
    unittest.main()
