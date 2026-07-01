from __future__ import annotations

import unittest
from pathlib import Path

from draw2rfa.recipe import load_recipe
from draw2rfa.revit_csharp import generate_command


ROOT = Path(__file__).resolve().parents[1]


class RevitCSharpTests(unittest.TestCase):
    def test_generates_external_command(self) -> None:
        recipe = load_recipe(ROOT / "examples" / "simple_window.recipe.json")
        source = generate_command(recipe)

        self.assertIn("public class SimpleWindowCommand : IExternalCommand", source)
        self.assertIn('SetLengthParameter(familyManager, "Width", 1200, recipeUnit);', source)
        self.assertIn("ForgeTypeId recipeUnit = UnitTypeId.Millimeters;", source)
        self.assertIn("NewExtrusion", source)
        self.assertIn('outerFrameExtrusion.Name = "outer_frame";', source)
        self.assertIn('EnsureMaterial(doc, "Glass", "#A7D8F0", 65);', source)
        self.assertIn("CreateCircleExtrusion(", source)
        self.assertIn('ApplyMaterial(doc, roundHandleExtrusion, "Handle");', source)


if __name__ == "__main__":
    unittest.main()
