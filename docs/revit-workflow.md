# Revit Workflow

The alpha generator emits C# code for a Revit `IExternalCommand`.

## Steps

1. Create or open a Revit family document from the right template.
2. Generate the command:

   ```powershell
   python -m draw2rfa compile examples/simple_window.recipe.json --out generated/SimpleWindowCommand.cs
   ```

3. Add the generated `.cs` file to a Revit add-in project.
4. Build the add-in against the target Revit version.
5. Run the command while the family document is active.
6. Save the resulting family as `.rfa` from Revit.

## Revit API Target

Generated code currently targets Revit 2022+ style API symbols such as
`SpecTypeId`, `GroupTypeId`, and `UnitTypeId`.

## Known Limits

- Geometry is created from default parameter values.
- Reference planes, labeled dimensions, formulas, and flex testing are not yet
  generated.
- Material creation and assignment are tracked but not applied yet.

