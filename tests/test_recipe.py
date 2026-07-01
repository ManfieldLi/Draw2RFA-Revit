from __future__ import annotations

import unittest
from pathlib import Path

from draw2rfa.recipe import RecipeError, load_recipe, parse_recipe


ROOT = Path(__file__).resolve().parents[1]


class RecipeTests(unittest.TestCase):
    def test_loads_example_recipe(self) -> None:
        recipe = load_recipe(ROOT / "examples" / "simple_window.recipe.json")

        self.assertEqual(recipe.family.name, "Simple Window")
        self.assertEqual(recipe.parameter_default("Width"), 1200)
        self.assertEqual(recipe.geometry[0].id, "outer_frame")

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

