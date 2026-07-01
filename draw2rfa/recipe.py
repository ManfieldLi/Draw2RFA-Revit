from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class RecipeError(ValueError):
    """Raised when a recipe cannot be loaded or validated."""


SUPPORTED_UNITS = {"mm", "cm", "m", "in", "ft"}
_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


@dataclass(frozen=True)
class FamilyInfo:
    name: str
    category: str
    unit: str


@dataclass(frozen=True)
class MaterialSpec:
    name: str
    color: str | None = None
    transparency: int | None = None


@dataclass(frozen=True)
class Parameter:
    name: str
    type: str
    default: float


@dataclass(frozen=True)
class DimensionValue:
    value: float | None = None
    parameter: str | None = None

    @classmethod
    def from_raw(cls, raw: Any, field: str) -> "DimensionValue":
        if _is_number(raw):
            return cls(value=_finite_number(raw, field, positive=True))
        if isinstance(raw, dict):
            _reject_unknown_keys(raw, {"value", "parameter"}, field)
            value = raw.get("value")
            parameter = raw.get("parameter")
            if value is not None and parameter is not None:
                raise RecipeError(f"{field} cannot define both value and parameter.")
            if value is not None:
                return cls(value=_finite_number(value, f"{field}.value", positive=True))
            if parameter is not None:
                if not isinstance(parameter, str) or not parameter.strip():
                    raise RecipeError(f"{field}.parameter must be a non-empty string.")
                return cls(parameter=parameter.strip())
        raise RecipeError(f"{field} must be a number or an object with value/parameter.")


@dataclass(frozen=True)
class Point2D:
    x: float = 0.0
    y: float = 0.0

    @classmethod
    def from_raw(cls, raw: Any, field: str) -> "Point2D":
        if raw is None:
            return cls()
        if not isinstance(raw, dict):
            raise RecipeError(f"{field} must be an object with x/y coordinates.")
        _reject_unknown_keys(raw, {"x", "y"}, field)
        return cls(
            x=_finite_number(raw.get("x", 0), f"{field}.x", positive=False),
            y=_finite_number(raw.get("y", 0), f"{field}.y", positive=False),
        )


@dataclass(frozen=True)
class RectangularExtrusion:
    id: str
    width: DimensionValue
    height: DimensionValue
    depth: DimensionValue
    origin: Point2D = Point2D()
    material: str | None = None


@dataclass(frozen=True)
class CircularExtrusion:
    id: str
    depth: DimensionValue
    radius: DimensionValue | None = None
    diameter: DimensionValue | None = None
    origin: Point2D = Point2D()
    material: str | None = None


GeometryItem = RectangularExtrusion | CircularExtrusion


@dataclass(frozen=True)
class Recipe:
    family: FamilyInfo
    parameters: tuple[Parameter, ...]
    materials: tuple[MaterialSpec, ...]
    geometry: tuple[GeometryItem, ...]

    def parameter_names(self) -> set[str]:
        return {parameter.name for parameter in self.parameters}

    def material_names(self) -> set[str]:
        return {material.name for material in self.materials}

    def parameter_default(self, name: str) -> float:
        for parameter in self.parameters:
            if parameter.name == name:
                return parameter.default
        raise KeyError(name)


def load_recipe(path: Path) -> Recipe:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RecipeError(f"Recipe not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RecipeError(f"Invalid JSON in {path}: {exc}") from exc

    return parse_recipe(raw)


def parse_recipe(raw: Any) -> Recipe:
    if not isinstance(raw, dict):
        raise RecipeError("Recipe root must be an object.")

    family = _parse_family(raw.get("family"))
    parameters = _parse_parameters(raw.get("parameters", []))
    materials = _parse_materials(raw.get("materials", []))
    geometry = _parse_geometry(raw.get("geometry", []))

    recipe = Recipe(
        family=family,
        parameters=parameters,
        materials=materials,
        geometry=geometry,
    )
    _validate_parameter_references(recipe)
    _validate_material_references(recipe)
    return recipe


def _parse_family(raw: Any) -> FamilyInfo:
    if not isinstance(raw, dict):
        raise RecipeError("family must be an object.")
    _reject_unknown_keys(raw, {"name", "category", "unit"}, "family")

    name = _required_string(raw, "family.name")
    category = _required_string(raw, "family.category")
    unit = raw.get("unit", "mm")
    if unit not in SUPPORTED_UNITS:
        supported = ", ".join(sorted(SUPPORTED_UNITS))
        raise RecipeError(f"family.unit must be one of: {supported}.")

    return FamilyInfo(name=name, category=category, unit=unit)


def _parse_materials(raw: Any) -> tuple[MaterialSpec, ...]:
    if not isinstance(raw, list):
        raise RecipeError("materials must be an array.")

    materials: list[MaterialSpec] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise RecipeError(f"materials[{index}] must be an object.")
        _reject_unknown_keys(item, {"name", "color", "transparency"}, f"materials[{index}]")

        name = _required_string(item, f"materials[{index}].name")
        if name in seen:
            raise RecipeError(f"Duplicate material name: {name}")
        seen.add(name)

        color = item.get("color")
        if color is not None:
            if not isinstance(color, str) or not _HEX_COLOR_RE.match(color):
                raise RecipeError(
                    f"materials[{index}].color must be a #RRGGBB hex color."
                )
            color = color.upper()

        transparency = item.get("transparency")
        if transparency is not None:
            if isinstance(transparency, bool) or not isinstance(transparency, int):
                raise RecipeError(f"materials[{index}].transparency must be an integer.")
            if transparency < 0 or transparency > 100:
                raise RecipeError(
                    f"materials[{index}].transparency must be between 0 and 100."
                )

        materials.append(
            MaterialSpec(name=name, color=color, transparency=transparency)
        )

    return tuple(materials)


def _parse_parameters(raw: Any) -> tuple[Parameter, ...]:
    if not isinstance(raw, list):
        raise RecipeError("parameters must be an array.")

    parameters: list[Parameter] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise RecipeError(f"parameters[{index}] must be an object.")
        _reject_unknown_keys(item, {"name", "type", "default"}, f"parameters[{index}]")

        name = _required_string(item, f"parameters[{index}].name")
        if name in seen:
            raise RecipeError(f"Duplicate parameter name: {name}")
        seen.add(name)

        parameter_type = item.get("type", "length")
        if parameter_type != "length":
            raise RecipeError(f"Only length parameters are supported: {name}")

        default = item.get("default")
        default_value = _finite_number(
            default,
            f"parameters[{index}].default",
            positive=True,
        )

        parameters.append(Parameter(name=name, type=parameter_type, default=default_value))

    return tuple(parameters)


def _parse_geometry(raw: Any) -> tuple[GeometryItem, ...]:
    if not isinstance(raw, list):
        raise RecipeError("geometry must be an array.")

    geometry: list[GeometryItem] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise RecipeError(f"geometry[{index}] must be an object.")

        geometry_id = _required_string(item, f"geometry[{index}].id")
        if geometry_id in seen:
            raise RecipeError(f"Duplicate geometry id: {geometry_id}")
        seen.add(geometry_id)

        kind = item.get("kind")
        if kind == "rectangular_extrusion":
            _reject_unknown_keys(
                item,
                {"id", "kind", "width", "height", "depth", "origin", "material"},
                f"geometry[{index}]",
            )

            geometry.append(
                RectangularExtrusion(
                    id=geometry_id,
                    width=DimensionValue.from_raw(item.get("width"), f"geometry[{index}].width"),
                    height=DimensionValue.from_raw(item.get("height"), f"geometry[{index}].height"),
                    depth=DimensionValue.from_raw(item.get("depth"), f"geometry[{index}].depth"),
                    origin=Point2D.from_raw(item.get("origin"), f"geometry[{index}].origin"),
                    material=_optional_string(item, "material", f"geometry[{index}].material"),
                )
            )
            continue

        if kind == "circular_extrusion":
            _reject_unknown_keys(
                item,
                {"id", "kind", "radius", "diameter", "depth", "origin", "material"},
                f"geometry[{index}]",
            )

            radius = item.get("radius")
            diameter = item.get("diameter")
            if (radius is None) == (diameter is None):
                raise RecipeError(
                    f"geometry[{index}] must define exactly one of radius or diameter."
                )
            geometry.append(
                CircularExtrusion(
                    id=geometry_id,
                    radius=(
                        DimensionValue.from_raw(radius, f"geometry[{index}].radius")
                        if radius is not None
                        else None
                    ),
                    diameter=(
                        DimensionValue.from_raw(diameter, f"geometry[{index}].diameter")
                        if diameter is not None
                        else None
                    ),
                    depth=DimensionValue.from_raw(item.get("depth"), f"geometry[{index}].depth"),
                    origin=Point2D.from_raw(item.get("origin"), f"geometry[{index}].origin"),
                    material=_optional_string(item, "material", f"geometry[{index}].material"),
                )
            )
            continue

        raise RecipeError(f"Unsupported geometry kind: {kind}")

    if not geometry:
        raise RecipeError("geometry must contain at least one item.")

    return tuple(geometry)


def _validate_parameter_references(recipe: Recipe) -> None:
    names = recipe.parameter_names()
    for item in recipe.geometry:
        for field_name, dimension in _geometry_dimensions(item):
            if dimension.parameter and dimension.parameter not in names:
                raise RecipeError(
                    f"Geometry '{item.id}' references unknown {field_name} parameter "
                    f"'{dimension.parameter}'."
                )


def _validate_material_references(recipe: Recipe) -> None:
    material_names = recipe.material_names()
    if not material_names:
        return

    for item in recipe.geometry:
        if item.material and item.material not in material_names:
            raise RecipeError(
                f"Geometry '{item.id}' references unknown material '{item.material}'."
            )


def _geometry_dimensions(item: GeometryItem) -> tuple[tuple[str, DimensionValue], ...]:
    if isinstance(item, RectangularExtrusion):
        return (
            ("width", item.width),
            ("height", item.height),
            ("depth", item.depth),
        )
    if isinstance(item, CircularExtrusion):
        dimensions: list[tuple[str, DimensionValue]] = [("depth", item.depth)]
        if item.radius is not None:
            dimensions.append(("radius", item.radius))
        if item.diameter is not None:
            dimensions.append(("diameter", item.diameter))
        return tuple(dimensions)
    raise TypeError(f"Unsupported geometry item: {type(item)!r}")


def _required_string(raw: dict[str, Any], field: str) -> str:
    key = field.rsplit(".", 1)[-1]
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise RecipeError(f"{field} must be a non-empty string.")
    return value.strip()


def _optional_string(raw: dict[str, Any], key: str, field: str) -> str | None:
    value = raw.get(key)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise RecipeError(f"{field} must be a non-empty string.")
    return value.strip()


def _is_number(raw: Any) -> bool:
    return not isinstance(raw, bool) and isinstance(raw, (int, float))


def _finite_number(raw: Any, field: str, *, positive: bool) -> float:
    if not _is_number(raw):
        raise RecipeError(f"{field} must be a number.")

    value = float(raw)
    if not math.isfinite(value):
        raise RecipeError(f"{field} must be a finite number.")
    if positive and value <= 0:
        raise RecipeError(f"{field} must be a positive number.")
    return value


def _reject_unknown_keys(raw: dict[str, Any], allowed: set[str], field: str) -> None:
    unknown = sorted(set(raw) - allowed)
    if unknown:
        names = ", ".join(unknown)
        raise RecipeError(f"{field} has unsupported field(s): {names}.")
