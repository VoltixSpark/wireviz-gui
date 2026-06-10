# -*- mode: python ; coding: utf-8 -*-
import os
import sys

block_cipher = None

# Python's own Tcl/Tk runtime DLLs (8.6.15). In a venv, base_prefix points at
# the real interpreter install (e.g. C:\Python314).
PYTHON_DLLS = os.path.join(sys.base_prefix, "DLLs")

# --- Bundle GraphViz so the resulting .exe needs no separate install ---------
# The build machine's GraphViz bin directory (override with the GRAPHVIZ_BIN
# environment variable). Every file in it is copied verbatim into a "graphviz"
# subfolder of the bundle; wireviz_gui/__main__.py points `dot` at it at runtime
# via PATH + GVBINDIR.
GRAPHVIZ_BIN = os.environ.get("GRAPHVIZ_BIN", r"C:\Program Files\Graphviz\bin")
if not os.path.isdir(GRAPHVIZ_BIN):
    raise SystemExit(
        f"GraphViz bin directory not found: {GRAPHVIZ_BIN}\n"
        "Install GraphViz or set the GRAPHVIZ_BIN environment variable to its bin folder."
    )
# GraphViz ships its own Tcl language bindings (tcl86t.dll @ 8.6.10, tcldot*,
# tclplan). The `dot` CLI WireViz drives never uses them, and GraphViz's
# tcl86t.dll collides by basename with Python's (8.6.15) tkinter DLL -- if
# bundled, PyInstaller collapses the two and the wrong Tcl breaks tkinter at
# startup. Exclude all Tcl/Tk binding DLLs from the GraphViz payload.
_GV_EXCLUDE = ("tcl86t.dll", "tcldot.dll", "tcldot_builtin.dll", "tclplan.dll")
graphviz_datas = [
    (os.path.join(GRAPHVIZ_BIN, f), "graphviz")
    for f in os.listdir(GRAPHVIZ_BIN)
    if os.path.isfile(os.path.join(GRAPHVIZ_BIN, f))
    and f.lower() not in _GV_EXCLUDE
]

a = Analysis(['wireviz_gui\\__main__.py'],
             pathex=[],
             binaries=[],
             datas=graphviz_datas,
             hiddenimports=[],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)

# PyInstaller's binary-dependency scan reaches into the GraphViz bin directory
# and pulls GraphViz's tcl86t.dll/tk86t.dll (8.6.10) to the bundle root by
# basename, overriding Python's tkinter DLLs (8.6.15) and crashing tkinter at
# startup ("version conflict ... have 8.6.10, need exactly 8.6.15"). Force the
# root Tcl/Tk DLLs to be Python's own copies regardless of what was discovered.
_TCLTK = ("tcl86t.dll", "tk86t.dll")
a.binaries = [b for b in a.binaries if os.path.basename(b[0]).lower() not in _TCLTK]
a.binaries += [(name, os.path.join(PYTHON_DLLS, name), "BINARY") for name in _TCLTK]

pyz = PYZ(a.pure, a.zipped_data,
             cipher=block_cipher)
exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          [],
          name='wireviz-gui',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=False,
          upx_exclude=[],
          runtime_tmpdir=None,
          console=False,
          icon='images/slightlynybbled_icon.ico')
