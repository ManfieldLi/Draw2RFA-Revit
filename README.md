# Draw2RFA

Draw2RFA is an open-source toolkit for turning drawings, dimensions, and simple
family recipes into Revit Family generation scripts.

The project does not try to hand-write Autodesk's proprietary `.rfa` binary
format. Instead, it produces auditable Revit API code that can be run inside
Revit to build a family from an open JSON recipe.

## Status

Alpha. The current generator converts a `family.recipe.json` file into a C#
Revit API external command that creates default family parameters, basic
materials, and rectangular or circular extrusion geometry.

## Why This Exists

Creating Revit families is repetitive, expensive, and hard to review in Git.
Draw2RFA makes the family definition text-based:

- Recipes can be diffed, reviewed, and shared.
- Generated Revit API code is readable.
- A future drawing parser can target the same recipe format.
- Teams can build repeatable family libraries without distributing proprietary
  source binaries.

## Quick Start

```powershell
python -m draw2rfa compile examples/simple_window.recipe.json --out generated/SimpleWindowCommand.cs
```

Then open a Revit family template, compile or paste the generated command into
a Revit add-in project, and run it inside Revit.

For local development:

```powershell
python -m unittest discover -s tests
```

## Example Recipe

```json
{
  "family": {
    "name": "Simple Window",
    "category": "Windows",
    "unit": "mm"
  },
  "parameters": [
    { "name": "Width", "type": "length", "default": 1200 },
    { "name": "Height", "type": "length", "default": 1500 },
    { "name": "Depth", "type": "length", "default": 120 }
  ],
  "materials": [
    { "name": "Frame", "color": "#5B6770" },
    { "name": "Glass", "color": "#A7D8F0", "transparency": 65 },
    { "name": "Handle", "color": "#2F2F2F" }
  ],
  "geometry": [
    {
      "id": "outer_frame",
      "kind": "rectangular_extrusion",
      "width": { "parameter": "Width" },
      "height": { "parameter": "Height" },
      "depth": { "parameter": "Depth" },
      "material": "Frame"
    },
    {
      "id": "round_handle",
      "kind": "circular_extrusion",
      "diameter": 36,
      "depth": 24,
      "origin": { "x": 450, "y": 0 },
      "material": "Handle"
    }
  ]
}
```

## Current Scope

Supported in the alpha generator:

- JSON recipe loading and validation.
- Length parameters with default values in `mm`, `cm`, `m`, `in`, or `ft`.
- Positive, finite dimension validation and strict unknown-field detection.
- Material definitions with hex colors and transparency.
- Rectangular and circular extrusion primitives with 2D origin offsets.
- C# Revit API command generation for Revit 2022+ style APIs.

Planned next:

- Voids and nested frame profiles.
- Reference planes and dimension constraints.
- PDF/image dimension extraction into recipes.
- pyRevit runner for faster local testing.
- Visual recipe preview.

## Repository Layout

```text
draw2rfa/
  draw2rfa/              Python package and CLI
  schema/                JSON Schema for family recipes
  examples/              Starter recipes
  docs/                  Design notes and Revit workflow
  tests/                 Unit tests
```

## License

MIT. See [LICENSE](LICENSE).
