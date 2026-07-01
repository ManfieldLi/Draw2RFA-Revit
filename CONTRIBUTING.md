# Contributing

Thanks for helping build Draw2RFA.

## Good First Issues

- Add more example recipes.
- Improve validation error messages.
- Add generated-code snapshot tests.
- Document Revit API build setup for a specific Revit version.

## Development

```powershell
python -m unittest discover -s tests
python -m draw2rfa validate examples/simple_window.recipe.json
python -m draw2rfa compile examples/simple_window.recipe.json --out generated/SimpleWindowCommand.cs
```

## Design Principles

- Keep the recipe format open and reviewable.
- Generate code that humans can inspect.
- Prefer small primitives that can become parameterized later.
- Treat direct `.rfa` output as a Revit-owned step, not a hand-written file.

## Pull Requests

Please include:

- A short explanation of the use case.
- Tests or example recipes where practical.
- Notes about the Revit API version if generated code changes.
