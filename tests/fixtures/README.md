# Blender headless fixtures

A saved `.blend` fixture is required before the Blender integration test can be run.

Create a disposable scene in Blender 4.2 or newer and save it as
`tests/fixtures/known_good.blend`. It should contain:
- one triangulated mesh named `Crate`;
- applied transforms and one UV layer;
- one material with no external image dependency;
- scene asset name `Crate`, class `prop`;
- author and license metadata populated.

Do not commit production assets or private project scenes as fixtures.

When the fixture exists, run from the repository root:

```sh
blender --background tests/fixtures/known_good.blend --python tools/headless_export.py
```

The fixture is intentionally not fabricated in source control. Until a real disposable
Blender scene is supplied and tested, Blender headless export remains NOT RUN.
