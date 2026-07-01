# Recipe Format

The recipe format describes a Revit family in JSON. The current alpha supports
`mm`, `cm`, `m`, `in`, and `ft` units, length parameters, material definitions,
and rectangular or circular extrusion geometry.

## Family

```json
{
  "family": {
    "name": "Simple Window",
    "category": "Windows",
    "unit": "mm"
  }
}
```

## Parameters

Parameters are named values that can be referenced by geometry.

```json
{
  "parameters": [
    { "name": "Width", "type": "length", "default": 1200 }
  ]
}
```

## Materials

Materials are optional, but declaring them makes validation stricter: geometry
that references a material must use one of the declared names.

```json
{
  "materials": [
    { "name": "Frame", "color": "#5B6770" },
    { "name": "Glass", "color": "#A7D8F0", "transparency": 65 }
  ]
}
```

## Dimensions

A dimension can be a direct number:

```json
{ "width": 1200 }
```

Or a parameter reference:

```json
{ "width": { "parameter": "Width" } }
```

## Geometry

Rectangular extrusions use width, height, and depth:

```json
{
  "geometry": [
    {
      "id": "panel_body",
      "kind": "rectangular_extrusion",
      "width": { "parameter": "Width" },
      "height": { "parameter": "Height" },
      "depth": { "parameter": "Thickness" },
      "origin": { "x": 0, "y": 0 },
      "material": "Panel"
    }
  ]
}
```

Circular extrusions use exactly one of `radius` or `diameter` plus a depth:

```json
{
  "geometry": [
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

The optional `origin` is a 2D center offset in the recipe unit. The alpha
generator still uses parameter defaults to create fixed starter geometry.
Constraint-driven geometry is planned for the next milestone.
