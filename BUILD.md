# Building the standalone WireViz GUI

This fork builds a single, self-contained `wireviz-gui.exe` for Windows. End
users need **no** Python and **no** separate GraphViz install: the Python
runtime, tkinter, and a full GraphViz are bundled inside the `.exe`.

## Prerequisites (build machine only)

| Tool | Notes |
|------|-------|
| Windows | Build and target platform |
| Python 3.14+ | Must include tkinter (the standard python.org installer does). Verify: `python -c "import tkinter"` |
| [uv](https://docs.astral.sh/uv/) | Dependency + venv manager. Install: `pip install uv` |
| [GraphViz](https://graphviz.org/download/) | Its `bin` directory is copied into the `.exe`. Default location `C:\Program Files\Graphviz\bin` |

The bundled GraphViz is taken from the build machine, so install a current
GraphViz before building. End users do not need it.

## Repository layout

This GUI depends on our WireViz **fork**, referenced as a sibling directory via
`[tool.uv.sources]` in `pyproject.toml`:

```
3rd-party/
  wireviz/        <- the WireViz fork (editable dependency, "../wireviz")
  wireviz-gui/    <- this repository
```

Clone both side by side. If your layout differs, update the `wireviz` path in
`[tool.uv.sources]`.

## Build steps

```powershell
# from the wireviz-gui directory
uv sync                                              # create .venv, install deps + editable fork
uv run pyinstaller wireviz_gui.spec --noconfirm --clean
```

Output: `dist/wireviz-gui.exe` (one file, ~35 MB). Distribute that single file;
it self-extracts to a temp directory at launch.

### Pointing at a different GraphViz

The spec reads `C:\Program Files\Graphviz\bin` by default. Override with an
environment variable:

```powershell
$env:GRAPHVIZ_BIN = "D:\tools\Graphviz\bin"
uv run pyinstaller wireviz_gui.spec --noconfirm --clean
```

## Running from source (development)

```powershell
uv run python -m wireviz_gui
```

When running from source (not frozen), GraphViz must be on your `PATH` -- the
bundled-GraphViz lookup only activates inside the packaged `.exe`. Either add
`C:\Program Files\Graphviz\bin` to `PATH`, or pass it explicitly:

```powershell
uv run python -m wireviz_gui --graphviz-path "C:\Program Files\Graphviz\bin"
```

## Packaging notes

These are encoded in `wireviz_gui.spec` and `wireviz_gui/__main__.py`; they
exist for reasons that are easy to regress:

- **GraphViz Tcl bindings are excluded** (`tcl86t.dll`, `tcldot*.dll`,
  `tclplan.dll`). GraphViz ships Tcl 8.6.10; Python's tkinter needs 8.6.15.
  Bundling GraphViz's copies makes them collide by basename and crash tkinter
  at startup. The `dot` CLI does not use these DLLs.
- **Root Tcl/Tk DLLs are forced to Python's copies** (8.6.15) after analysis,
  because PyInstaller's dependency scan otherwise pulls GraphViz's 8.6.10
  copies to the bundle root.
- **UPX is disabled** -- it can corrupt GraphViz DLLs.
- At runtime the app points `dot` at the bundled `graphviz/` folder via `PATH`
  and `GVBINDIR` (so GraphViz finds its plugins and config).
