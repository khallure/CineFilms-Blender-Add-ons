"""CineFilm Realism Compositor v2.0.0 — Quick-Run Launcher for Blender Scripting Tab."""

import os
import sys
import bpy


def _resolve_repo_root():
    if "__file__" in globals() and os.path.isfile(__file__):
        return os.path.dirname(os.path.abspath(__file__))
    for txt in bpy.data.texts:
        if txt.filepath and os.path.basename(txt.filepath) == "CineFilm_Realism_Compositor.py":
            return os.path.dirname(bpy.path.abspath(txt.filepath))
    return ""


_root = _resolve_repo_root()
if _root and _root not in sys.path:
    sys.path.insert(0, _root)

import cinefilm_realism  # noqa: E402
from cinefilm_realism import node_builder  # noqa: E402


if __name__ == "__main__":
    cinefilm_realism.register()
    node_builder.setup_cinefilm_compositor(
        bpy.context.scene,
        preset="kodak_cinema",
        apply_color_management=True,
        rebuild=True,
    )
    print(
        "[CineFilm v2.0.0] Siap! Tekan N > tab CineFilm di 3D Viewport / Compositor / Image Editor."
    )
