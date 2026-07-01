from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class RecipeError(ValueError):
    """Raised when a recipe cannot be loaded or validated."""


@dataclass(frozen=True)
class FamilyInfo:
    name: str
    category: str
    unit: str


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
        if isinstance(raw, (int, float)):
            return cls(value=float(raw))
        if isinstance(raw, dict):
            value = raw.get("value")
            parameter = raw.get("parameter")
            if value is not None and parameter is not None:
                raise RecipeError(f"{field} cannot define both value and parameter.")
            if value is not None:
                if not isinstance(value, (int, float)):
                    raise RecipeError(f"{field}.value must be a number.")
                return cls(value=float(value))
            if parameter is not None:
                if not isinstance(parameter, str) or not parameter.strip():
                    raise RecipeError(f"{field}.parameter must be a non-empty string.")
                return cls(parameter=parameter.strip())
        raise RecipeError(f"{field} must be a number or an object with value/parameter.")


@dataclass(frozen=True)
class RectangularExtrusion:
    id: str
    width: DimensionValue
    height: DimensionValue
    depth: DimensionValue
    material: str | None = None


@dataclass(frozen=True)
class Recipe:
    family: FamilyInfo
    parameters: tuple[Parameter, ...]
    geometry: tuple[RectangularExtrusion, ...]

    def parameter_names(self) -> set[str]:
        return {parameter.name for parameter in self.parameters}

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
    geometry = _parse_geometry(raw.get("geometry", []))

    recipe = Recipe(family=family, parameters=parameters, geometry=geometry)
    _validate_parameter_references(recipe)
    return recipe


def _parse_family(raw: Any) -> FamilyInfo:
    if not isinstance(raw, dict):
        raise RecipeError("family must be an object.")

    name = _required_string(raw, "family.name")
    category = _required_string(raw, "family.category")
    unit = raw.get("unit", "mm")
    if unit != "mm":
        raise RecipeError("Only millimeter recipes are supported in the alpha.")

    return FamilyInfo(name=name, category=category, unit=unit)


def _parse_parameters(raw: Any) -> tuple[Parameter, ...]:
    if not isinstance(raw, list):
        raise RecipeError("parameters must be an array.")

    parameters: list[Parameter] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise RecipeError(f"parameters[{index}] must be an object.")

        name = _required_string(item, f"parameters[{index}].name")
        if name in seen:
            raise RecipeError(f"Duplicate parameter name: {name}")
        seen.add(name)

        parameter_type = item.get("type", "length")
        if parameter_type != "length":
            raise RecipeError(f"Only length parameters are supported: {name}")

        default = item.get("default")
        if not isinstance(default, (int, float)) or default <= 0:
            raise RecipeError(f"parameters[{index}].default must be a positive number.")

        parameters.append(Parameter(name=name, type=parameter_type, default=float(default)))

    return tuple(parameters)


def _parse_geometry(raw: Any) -> tuple[RectangularExtrusion, ...]:
    if not isinstance(raw, list):
        raise RecipeError("geometry must be an array.")

    geometry: list[RectangularExtrusion] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise RecipeError(f"geometry[{index}] must be an object.")

        geometry_id = _required_string(item, f"geometry[{index}].id")
        if geometry_id in seen:
            raise RecipeError(f"Duplicate geometry id: {geometry_id}")
        seen.add(geometry_id)

        kind = item.get("kind")
        if kind != "rectangular_extrusion":
            raise RecipeError(f"Unsupported geometry kind: {kind}")

        geometry.append(
            RectangularExtrusion(
                id=geometry_id,
                width=DimensionValue.from_raw(item.get("width"), f"geometry[{index}].width"),
                height=DimensionValue.from_raw(item.get("height"), f"geometry[{index}].height"),
                depth=DimensionValue.from_raw(item.get("depth"), f"geometry[{index}].depth"),
                material=item.get("material") if isinstance(item.get("material"), str) else None,
            )
        )

    if not geometry:
        raise RecipeError("geometry must contain at least one item.")

    return tuple(geometry)


def _validate_parameter_references(recipe: Recipe) -> None:
    names = recipe.parameter_names()
    for item in recipe.geometry:
        for field_name, dimension in (
            ("width", item.width),
            ("height", item.height),
            ("depth", item.depth),
        ):
            if dimension.parameter and dimension.parameter not in names:
                raise RecipeError(
                    f"Geometry '{item.id}' references unknown {field_name} parameter "
                    f"'{dimension.parameter}'."
                )


def _required_string(raw: dict[str, Any], field: str) -> str:
    key = field.rsplit(".", 1)[-1]
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise RecipeError(f"{field} must be a non-empty string.")
    return value.strip()

