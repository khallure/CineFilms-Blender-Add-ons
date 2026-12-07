"""CineFilm Realism Compositor v2.0.0 — Blender 5.x Official Extension Package."""

import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import AddonPreferences, Operator

from . import lut_engine, node_builder, operators, presets, ui, updater


class CINEFILM_AddonPreferences(AddonPreferences):
    bl_idname = __package__ or "cinefilm_realism"

    update_source: EnumProperty(
        name="Sumber Auto-Update",
        description="Pilih sumber pembaruan add-on tanpa perlu uninstall/reinstall",
        items=[
            ("GITHUB", "GitHub Repository", "Ambil update langsung dari GitHub khallure/CineFilms-Blender-Add-ons"),
            ("LOCAL_REPO", "Folder Repo Lokal", "Sinkronkan langsung dari folder proyek Git di komputer ini (bisa offline)"),
        ],
        default="GITHUB",
    )
    github_repo: StringProperty(
        name="GitHub Repo",
        default=updater.DEFAULT_GITHUB_REPO,
        description="Format: owner/repo",
    )
    github_branch: StringProperty(
        name="Branch",
        default=updater.DEFAULT_BRANCH,
    )
    github_token: StringProperty(
        name="GitHub Token (Opsional)",
        subtype="PASSWORD",
        default="",
        description="Isi Personal Access Token (PAT) hanya jika repositori GitHub masih Private",
    )
    local_repo_path: StringProperty(
        name="Folder Repo Lokal",
        subtype="DIR_PATH",
        default="",
        description="Path ke folder repo cinefilm_compositor (berisi subfolder cinefilm_realism)",
    )

    def draw(self, context):
        layout = self.layout
        ver = updater.get_installed_version()
        box = layout.box()
        box.label(text=f"CineFilm Realism Compositor v{ver} — Auto-Updater", icon="FILE_REFRESH")
        box.prop(self, "update_source")

        if self.update_source == "GITHUB":
            box.prop(self, "github_repo")
            box.prop(self, "github_branch")
            box.prop(self, "github_token")
            if not updater.is_online_access_allowed():
                box.label(
                    text="Info: 'Allow Online Access' di System > Network sedang OFF.",
                    icon="INFO",
                )
        else:
            box.prop(self, "local_repo_path")

        row = box.row(align=True)
        row.operator("cinefilm.check_update", text="Cek Update", icon="VIEWZOOM")
        row.operator("cinefilm.install_update", text="Update Sekarang (Tanpa Uninstall)", icon="IMPORT")

        status = updater.UPDATE_STATE.get("status", "")
        if status:
            box.label(text=status, icon="INFO")

        pbox = layout.box()
        pbox.label(text=f"User Presets Tersimpan Aman di: {presets.get_user_presets_dir()}", icon="BOOKMARKS")


CLASSES = (
    CINEFILM_AddonPreferences,
    operators.CINEFILM_OT_build_compositor,
    operators.CINEFILM_OT_apply_preset,
    operators.CINEFILM_OT_save_user_preset,
    operators.CINEFILM_OT_delete_user_preset,
    operators.CINEFILM_OT_set_color_mode,
    operators.CINEFILM_OT_load_image,
    operators.CINEFILM_OT_load_lut,
    operators.CINEFILM_OT_clear_lut,
    operators.CINEFILM_OT_toggle_ab,
    operators.CINEFILM_OT_toggle_wipe,
    operators.CINEFILM_OT_toggle_false_color,
    operators.CINEFILM_OT_set_perf_mode,
    operators.CINEFILM_OT_toggle_viewport_comp,
    operators.CINEFILM_OT_check_update,
    operators.CINEFILM_OT_install_update,
    ui.CINEFILM_PT_compositor,
    ui.CINEFILM_PT_view3d,
    ui.CINEFILM_PT_image_editor,
)


def _rna_name_for_class(cls):
    bl_id = getattr(cls, "bl_idname", "")
    if "." in bl_id and issubclass(cls, Operator):
        cat, op = bl_id.split(".", 1)
        return f"{cat.upper()}_OT_{op}"
    return cls.__name__


def _safe_unregister_existing(cls):
    if getattr(cls, "is_registered", False):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
    for tname in {cls.__name__, _rna_name_for_class(cls)}:
        existing = getattr(bpy.types, tname, None)
        if existing is not None:
            try:
                bpy.utils.unregister_class(existing)
            except Exception:
                pass


def register():
    for legacy_name in (
        "CINEFILM_PT_panel",
        "CINEFILM_OT_build",
        "CINEFILM_OT_mode_3d",
        "CINEFILM_OT_mode_3d_hdr",
        "CINEFILM_OT_viewport_comp",
    ):
        existing = getattr(bpy.types, legacy_name, None)
        if existing is not None:
            try:
                bpy.utils.unregister_class(existing)
            except Exception:
                pass

    for cls in CLASSES:
        _safe_unregister_existing(cls)
        bpy.utils.register_class(cls)

    bpy.types.Scene.cinefilm_preset = StringProperty(
        name="CineFilm Preset",
        default="kodak_cinema",
    )
    bpy.types.Scene.cinefilm_show_all_controls = BoolProperty(
        name="Show All Controls",
        default=False,
    )
    bpy.types.Scene.cinefilm_show_presets = BoolProperty(
        name="Show Presets",
        default=True,
    )
    bpy.types.Scene.cinefilm_show_updater = BoolProperty(
        name="Show Updater",
        default=False,
    )
    bpy.types.Scene.cinefilm_perf_mode = EnumProperty(
        name="Performance Mode",
        items=[("DRAFT", "Draft", ""), ("FINAL", "Final", "")],
        default="FINAL",
    )
    bpy.types.Scene.cinefilm_lut_name = StringProperty(
        name="Active LUT",
        default="Belum ada LUT",
    )


def unregister():
    for cls in reversed(CLASSES):
        _safe_unregister_existing(cls)
    for attr in (
        "cinefilm_preset",
        "cinefilm_show_all_controls",
        "cinefilm_show_presets",
        "cinefilm_show_updater",
        "cinefilm_perf_mode",
        "cinefilm_lut_name",
    ):
        if hasattr(bpy.types.Scene, attr):
            delattr(bpy.types.Scene, attr)
