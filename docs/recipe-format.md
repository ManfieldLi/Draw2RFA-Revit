# Recipe Format

The recipe format describes a Revit family in JSON. The current alpha supports
millimeter units, length parameters, and rectangular extrusion geometry.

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

```json
{
  "geometry": [
    {
      "id": "panel_body",
      "kind": "rectangular_extrusion",
      "width": { "parameter": "Width" },
      "height": { "parameter": "Height" },
      "depth": { "parameter": "Thickness" },
      "material": "Panel"
    }
  ]
}
```

The alpha generator uses parameter defaults to create fixed starter geometry.
Constraint-driven geometry is planned for the next milestone.

