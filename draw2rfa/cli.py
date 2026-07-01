from __future__ import annotations

import argparse
from pathlib import Path

from .recipe import RecipeError, load_recipe
from .revit_csharp import generate_command


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="draw2rfa",
        description="Generate Revit Family scripts from Draw2RFA recipes.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    compile_parser = subparsers.add_parser(
        "compile",
        help="Compile a family recipe into a Revit API C# command.",
    )
    compile_parser.add_argument("recipe", type=Path, help="Path to a family recipe JSON file.")
    compile_parser.add_argument(
        "--out",
        type=Path,
        required=True,
        help="Output path for the generated C# file.",
    )
    compile_parser.add_argument(
        "--namespace",
        default="Draw2Rfa.Generated",
        help="C# namespace for the generated command.",
    )

    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate a family recipe without generating code.",
    )
    validate_parser.add_argument("recipe", type=Path, help="Path to a family recipe JSON file.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        recipe = load_recipe(args.recipe)
    except RecipeError as exc:
        parser.error(str(exc))

    if args.command == "validate":
        print(f"OK: {args.recipe}")
        return 0

    if args.command == "compile":
        source = generate_command(recipe, namespace=args.namespace)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(source, encoding="utf-8")
        print(f"Wrote {args.out}")
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2

