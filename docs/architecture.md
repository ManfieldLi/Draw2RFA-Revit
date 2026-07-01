# Architecture

Draw2RFA uses a text-first workflow:

1. A drawing parser, a user, or another tool creates a family recipe.
2. The recipe is validated.
3. A generator emits Revit API code.
4. Revit runs the generated code to create or update the family document.

## Why Recipes Instead of Direct RFA Files

The `.rfa` format is proprietary and not suitable for reliable hand-authored
open-source generation. Recipes keep the source of truth open, reviewable, and
portable while still allowing Revit to produce the actual family file.

## Initial Components

- `draw2rfa.recipe`: Loads and validates alpha recipes.
- `draw2rfa.revit_csharp`: Emits a C# `IExternalCommand`.
- `draw2rfa.cli`: Provides `validate` and `compile` commands.

## Future Components

- `draw2rfa.vision`: Finds dimensions, outlines, and labels in drawings.
- `draw2rfa.preview`: Renders 2D/3D previews from recipes.
- `draw2rfa.pyrevit`: Runs recipes directly through pyRevit.
- `draw2rfa.constraints`: Converts recipe dimensions into reference planes,
  dimension constraints, and formulas.

