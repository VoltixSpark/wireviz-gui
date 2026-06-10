import logging
import os
import sys
from pathlib import Path

import click

from wireviz_gui.app import Application


def _bundled_graphviz_dir() -> Path | None:
    """When running as a frozen PyInstaller bundle, GraphViz is shipped under
    ``<bundle>/graphviz``. Return that directory if it contains ``dot.exe``."""
    base = getattr(sys, "_MEIPASS", None)
    if base:
        candidate = Path(base) / "graphviz"
        if (candidate / "dot.exe").exists():
            return candidate
    return None


def _configure_graphviz(graphviz_path: str | None) -> None:
    """Make a ``dot`` executable discoverable and able to load its plugins.

    Resolution priority:
        1. explicit ``--graphviz-path`` argument
        2. the copy bundled inside the frozen .exe
        3. whatever is already on the system PATH (dev / pip installs)

    For the bundled copy we also set ``GVBINDIR`` so that ``dot`` finds its
    plugin DLLs and ``config`` file alongside itself in the bundle directory.
    """
    if graphviz_path:
        gv_dir: Path | None = Path(graphviz_path)
    else:
        gv_dir = _bundled_graphviz_dir()

    if gv_dir and gv_dir.exists():
        os.environ["PATH"] = str(gv_dir) + os.pathsep + os.environ.get("PATH", "")
        os.environ["GVBINDIR"] = str(gv_dir)


@click.command()
@click.option(
    "--graphviz-path",
    "-p",
    default=None,
    help="Directory containing the GraphViz 'dot' binary (overrides bundled/system).",
)
def main(graphviz_path):
    _configure_graphviz(graphviz_path)

    logging.basicConfig(level=logging.DEBUG)
    Application()


main()
