"""Operators for CineFilm Realism Compositor v2.0.0."""

import os
import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import Operator

from . import lut_engine, node_builder, presets, updater


def get_prefs(context):
    addons = context.preferences.addons
    pkg = __package__ or "cinefilm_realism"
    entry = addons.get(pkg)
    if entry is None:
        for key, item in addons.items():
            if key.endswith(".cinefilm_realism") or key == "cinefilm_realism":
                entry = item
                break
    return entry.preferences if entry else None


class CINEFILM_OT_build_compositor(Operator):
    bl_idname = "cinefilm.build_compositor"
    bl_label = "Build / Reset CineFilm Nodes"
    bl_description = "Buat ulang node CineFilm v2.0 atau sisipkan ke node compositor yang sudah ada"
    bl_options = {"REGISTER", "UNDO"}

    insert_mode: BoolProperty(default=False, options={"SKIP_SAVE"})

    def execute(self, context):
        if bpy.app.version < (5, 0, 0):
            self.report({"ERROR"}, f"Membutuhkan Blender 5.0+ (terdeteksi {bpy.app.version_string})")
            return {"CANCELLED"}
        preset = getattr(context.scene, "cinefilm_preset", "kodak_cinema")
        if preset.startswith("user::") and preset[6:] not in presets.list_user_presets():
            preset = "kodak_cinema"
        node_builder.setup_cinefilm_compositor(
            context.scene,
            preset=preset,
            apply_color_management=not self.insert_mode,
            rebuild=True,
            insert_mode=self.insert_mode,
        )
        mode_lbl = "disisipkan (Insert Mode)" if self.insert_mode else "siap"
        self.report({"INFO"}, f"CineFilm Compositor v2.0 {mode_lbl} ({preset})")
        return {"FINISHED"}


class CINEFILM_OT_apply_preset(Operator):
    bl_idname = "cinefilm.apply_preset"
    bl_label = "Apply CineFilm Preset"
    bl_description = "Terapkan preset film ke node CineFilm Master"
    bl_options = {"REGISTER", "UNDO"}

    preset_key: StringProperty(default="kodak_cinema")

    def execute(self, context):
        if node_builder.find_master_group_node(context.scene) is None:
            node_builder.setup_cinefilm_compositor(
                context.scene, preset=self.preset_key, apply_color_management=False, rebuild=True
            )
        else:
            ok = presets.apply_preset(context.scene, self.preset_key)
            if not ok:
                self.report({"ERROR"}, f"Preset tidak ditemukan: {self.preset_key}")
                return {"CANCELLED"}
        context.scene.cinefilm_preset = self.preset_key
        self.report({"INFO"}, f"Preset diterapkan: {self.preset_key}")
        return {"FINISHED"}


class CINEFILM_OT_save_user_preset(Operator):
    bl_idname = "cinefilm.save_user_preset"
    bl_label = "Simpan Preset User"
    bl_description = "Simpan pengaturan slider saat ini sebagai preset JSON permanen"
    bl_options = {"REGISTER"}

    preset_name: StringProperty(name="Nama Preset", default="My Film Look")

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=320)

    def execute(self, context):
        if node_builder.find_master_group_node(context.scene) is None:
            self.report({"WARNING"}, "Buat node CineFilm terlebih dahulu.")
            return {"CANCELLED"}
        safe_name, filepath = presets.save_user_preset(context.scene, self.preset_name)
        context.scene.cinefilm_preset = f"user::{safe_name}"
        self.report({"INFO"}, f"Preset tersimpan: {safe_name} ({os.path.basename(filepath)})")
        return {"FINISHED"}


class CINEFILM_OT_delete_user_preset(Operator):
    bl_idname = "cinefilm.delete_user_preset"
    bl_label = "Hapus Preset User"
    bl_description = "Hapus preset JSON buatan user"
    bl_options = {"REGISTER"}

    preset_name: StringProperty(default="")

    def execute(self, context):
        if presets.delete_user_preset(self.preset_name):
            if context.scene.cinefilm_preset == f"user::{self.preset_name}":
                context.scene.cinefilm_preset = "kodak_cinema"
            self.report({"INFO"}, f"Preset dihapus: {self.preset_name}")
            return {"FINISHED"}
        self.report({"WARNING"}, f"Preset tidak ditemukan: {self.preset_name}")
        return {"CANCELLED"}


class CINEFILM_OT_set_color_mode(Operator):
    bl_idname = "cinefilm.set_color_mode"
    bl_label = "Set Color Management Mode"
    bl_description = "Atur Color Management (AgX / ACES 2.0 / Khronos PBR Neutral / Standard)"
    bl_options = {"REGISTER", "UNDO"}

    mode: EnumProperty(
        items=[
            ("AGX", "AgX (3D Film)", "AgX - Medium High Contrast untuk render 3D sinematik"),
            ("ACES2", "ACES 2.0", "ACES 2.0 standar produksi VFX/Bioskop"),
            ("PBR_NEUTRAL", "PBR Neutral", "Khronos PBR Neutral untuk warna produk & brand 100% akurat"),
            ("IMAGE_LDR", "Standard (PNG/JPG)", "Standard + LDR Highlight Mode untuk gambar 8-bit jadi"),
        ],
        default="AGX",
    )

    def execute(self, context):
        comp_tree = node_builder.get_scene_comp_tree(context.scene)
        if comp_tree is None or node_builder.find_master_group_node(context.scene) is None:
            comp_tree = node_builder.setup_cinefilm_compositor(context.scene, apply_color_management=False)

        is_ldr = self.mode == "IMAGE_LDR"
        sw = comp_tree.nodes.get("Input_Source_Switch")
        if sw and not is_ldr:
            sw.inputs["Switch"].default_value = False

        gnode = node_builder.find_master_group_node(context.scene)
        if gnode and "LDR Image Mode (PNG/JPG)" in gnode.inputs:
            gnode.inputs["LDR Image Mode (PNG/JPG)"].default_value = is_ldr

        node_builder.set_color_management_mode(context.scene, self.mode)
        self.report({"INFO"}, f"Color Management -> {self.mode}")
        return {"FINISHED"}


class CINEFILM_OT_load_image(Operator):
    bl_idname = "cinefilm.load_image"
    bl_label = "Load Image (PNG/JPG/EXR)"
    bl_description = "Muat gambar render jadi (PNG/JPG/EXR) & sesuaikan resolusi + color mode otomatis"
    bl_options = {"REGISTER", "UNDO"}

    filepath: StringProperty(subtype="FILE_PATH")
    filter_glob: StringProperty(
        default="*.png;*.jpg;*.jpeg;*.exr;*.hdr;*.tif;*.tiff;*.webp",
        options={"HIDDEN"},
    )

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        if not self.filepath:
            return {"CANCELLED"}
        img = node_builder.load_external_image_into_compositor(context.scene, self.filepath)
        self.report({"INFO"}, f"Gambar dimuat: {img.name} ({img.size[0]}x{img.size[1]})")
        return {"FINISHED"}


class CINEFILM_OT_load_lut(Operator):
    bl_idname = "cinefilm.load_lut"
    bl_label = "Load .cube 3D LUT"
    bl_description = "Muat file .cube 3D LUT eksternal (Kodak 2383, Fuji, dll) langsung ke Compositor"
    bl_options = {"REGISTER", "UNDO"}

    filepath: StringProperty(subtype="FILE_PATH")
    filter_glob: StringProperty(default="*.cube;*.CUBE", options={"HIDDEN"})

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        if not self.filepath:
            return {"CANCELLED"}
        if node_builder.find_master_group_node(context.scene) is None:
            node_builder.setup_cinefilm_compositor(context.scene, apply_color_management=False)
        try:
            _img, lut_size, _dmin, _dmax, title = lut_engine.load_cube_lut_into_image(self.filepath)
        except Exception as e:
            self.report({"ERROR"}, f"Gagal baca .cube LUT: {e}")
            return {"CANCELLED"}

        gnode = node_builder.find_master_group_node(context.scene)
        if gnode:
            if "10. Custom 3D LUT (.cube)" in gnode.inputs:
                gnode.inputs["10. Custom 3D LUT (.cube)"].default_value = True
            if "LUT Size" in gnode.inputs:
                gnode.inputs["LUT Size"].default_value = float(lut_size)
            if "LUT Strength" in gnode.inputs and gnode.inputs["LUT Strength"].default_value < 0.05:
                gnode.inputs["LUT Strength"].default_value = 0.85

        context.scene.cinefilm_lut_name = f"{title} ({lut_size}³)"
        self.report({"INFO"}, f"3D LUT dimuat: {title} ({lut_size}x{lut_size}x{lut_size})")
        return {"FINISHED"}


class CINEFILM_OT_clear_lut(Operator):
    bl_idname = "cinefilm.clear_lut"
    bl_label = "Reset LUT"
    bl_description = "Matikan dan reset Custom 3D LUT ke netral"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        _img, sz = lut_engine.reset_lut_to_identity()
        gnode = node_builder.find_master_group_node(context.scene)
        if gnode:
            if "10. Custom 3D LUT (.cube)" in gnode.inputs:
                gnode.inputs["10. Custom 3D LUT (.cube)"].default_value = False
            if "LUT Strength" in gnode.inputs:
                gnode.inputs["LUT Strength"].default_value = 0.0
            if "LUT Size" in gnode.inputs:
                gnode.inputs["LUT Size"].default_value = float(sz)
        context.scene.cinefilm_lut_name = "Belum ada LUT"
        self.report({"INFO"}, "Custom 3D LUT direset")
        return {"FINISHED"}


class CINEFILM_OT_toggle_ab(Operator):
    bl_idname = "cinefilm.toggle_ab"
    bl_label = "Toggle Before / After (A/B)"
    bl_description = "Bandingkan gambar asli (0.0) dengan hasil CineFilm (1.0)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        gnode = node_builder.find_master_group_node(context.scene)
        if not gnode:
            self.report({"WARNING"}, "Node CineFilm belum dibuat.")
            return {"CANCELLED"}
        sock = gnode.inputs["Master Mix (Before/After)"]
        sock.default_value = 0.0 if sock.default_value > 0.5 else 1.0
        state = "AFTER (100%)" if sock.default_value > 0.5 else "BEFORE (Original)"
        self.report({"INFO"}, f"Preview: {state}")
        return {"FINISHED"}


class CINEFILM_OT_toggle_wipe(Operator):
    bl_idname = "cinefilm.toggle_wipe"
    bl_label = "Toggle Split Wipe"
    bl_description = "Nyalakan/matikan garis pemisah layar Before vs After"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        gnode = node_builder.find_master_group_node(context.scene)
        if not gnode or "Split Wipe Enable" not in gnode.inputs:
            self.report({"WARNING"}, "Node CineFilm v2.0 belum dibuat.")
            return {"CANCELLED"}
        sock = gnode.inputs["Split Wipe Enable"]
        sock.default_value = not bool(sock.default_value)
        if sock.default_value and "False Color Check" in gnode.inputs:
            gnode.inputs["False Color Check"].default_value = False
        self.report({"INFO"}, f"Split Wipe: {'ON' if sock.default_value else 'OFF'}")
        return {"FINISHED"}


class CINEFILM_OT_toggle_false_color(Operator):
    bl_idname = "cinefilm.toggle_false_color"
    bl_label = "False Color Check"
    bl_description = "Cek eksposur cahaya dengan peta warna ala kamera bioskop ARRI"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        gnode = node_builder.find_master_group_node(context.scene)
        if not gnode or "False Color Check" not in gnode.inputs:
            self.report({"WARNING"}, "Node CineFilm v2.0 belum dibuat.")
            return {"CANCELLED"}
        sock = gnode.inputs["False Color Check"]
        sock.default_value = not bool(sock.default_value)
        self.report({"INFO"}, f"False Color Exposure Check: {'ON' if sock.default_value else 'OFF'}")
        return {"FINISHED"}


class CINEFILM_OT_set_perf_mode(Operator):
    bl_idname = "cinefilm.set_perf_mode"
    bl_label = "Set Glare Quality Mode"
    bl_description = "Pilih Draft (viewport cepat) atau Final (kualitas render maksimal)"
    bl_options = {"REGISTER", "UNDO"}

    mode: EnumProperty(
        items=[
            ("DRAFT", "Draft (Fast)", "Kualitas Glare Low agar preview 3D/Compositor ngebut"),
            ("FINAL", "Final (High)", "Kualitas Glare High untuk hasil render akhir"),
        ],
        default="FINAL",
    )

    def execute(self, context):
        count = node_builder.set_performance_mode(context.scene, self.mode)
        self.report({"INFO"}, f"Glare Quality -> {self.mode} ({count} node)")
        return {"FINISHED"}


class CINEFILM_OT_toggle_viewport_comp(Operator):
    bl_idname = "cinefilm.toggle_viewport_comp"
    bl_label = "Toggle Live 3D Viewport Compositor"
    bl_description = "Nyalakan/matikan preview live CineFilm langsung di 3D Viewport"
    bl_options = {"REGISTER", "UNDO"}

    mode: EnumProperty(
        items=[
            ("CAMERA", "Camera Only", "Aktif saat lihat dari Camera View (Numpad 0)"),
            ("ALWAYS", "Always", "Selalu aktif di 3D Viewport"),
            ("DISABLED", "Off", "Matikan compositor di 3D Viewport"),
        ],
        default="CAMERA",
    )

    def execute(self, context):
        count = 0
        for win in context.window_manager.windows:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    for space in area.spaces:
                        if space.type == "VIEW_3D" and hasattr(space.shading, "use_compositor"):
                            space.shading.use_compositor = self.mode
                            count += 1
        self.report({"INFO"}, f"3D Viewport Compositor -> {self.mode} ({count} viewport)")
        return {"FINISHED"}


class CINEFILM_OT_check_update(Operator):
    bl_idname = "cinefilm.check_update"
    bl_label = "Cek Update CineFilm"
    bl_description = "Cek apakah ada versi CineFilm terbaru di GitHub atau folder repo lokal"
    bl_options = {"REGISTER"}

    source: EnumProperty(
        items=[
            ("AUTO", "Otomatis (Sesuai Preferences)", "Ikuti pengaturan Preferences"),
            ("GITHUB", "GitHub", "Cek langsung ke GitHub"),
            ("LOCAL_REPO", "Repo Lokal", "Cek folder Git lokal"),
        ],
        default="AUTO",
    )

    def execute(self, context):
        prefs = get_prefs(context)
        src = self.source
        if src == "AUTO":
            src = prefs.update_source if prefs else "GITHUB"

        if src == "LOCAL_REPO":
            repo_path = prefs.local_repo_path if prefs else ""
            newer, msg = updater.check_local_repo_update(repo_path)
        else:
            repo = prefs.github_repo if prefs else updater.DEFAULT_GITHUB_REPO
            branch = prefs.github_branch if prefs else updater.DEFAULT_BRANCH
            token = prefs.github_token if prefs else ""
            newer, msg = updater.check_github_update(repo=repo, branch=branch, token=token)

        self.report({"INFO" if newer or not updater.UPDATE_STATE["error"] else "WARNING"}, msg)
        return {"FINISHED"}


def _deferred_reload_scripts():
    try:
        bpy.ops.script.reload()
    except Exception:
        pass
    return None


class CINEFILM_OT_install_update(Operator):
    bl_idname = "cinefilm.install_update"
    bl_label = "Update Add-on Sekarang"
    bl_description = "Perbarui add-on di tempat tanpa perlu uninstall/reinstall dan reload otomatis"
    bl_options = {"REGISTER"}

    source: EnumProperty(
        items=[
            ("AUTO", "Otomatis (Sesuai Preferences)", "Ikuti pengaturan Preferences"),
            ("GITHUB", "GitHub", "Download dan timpa langsung dari GitHub"),
            ("LOCAL_REPO", "Repo Lokal", "Sync langsung dari folder Git lokal"),
        ],
        default="AUTO",
    )
    reload_scripts: BoolProperty(default=True, options={"HIDDEN"})

    def execute(self, context):
        prefs = get_prefs(context)
        src = self.source
        if src == "AUTO":
            src = prefs.update_source if prefs else "GITHUB"

        try:
            if src == "LOCAL_REPO":
                repo_path = prefs.local_repo_path if prefs else ""
                new_ver, copied, git_msg = updater.sync_update_from_local_repo(repo_path)
                msg = f"Sync Repo Lokal ke v{new_ver} selesai ({copied} file{git_msg})!"
            else:
                repo = prefs.github_repo if prefs else updater.DEFAULT_GITHUB_REPO
                branch = prefs.github_branch if prefs else updater.DEFAULT_BRANCH
                token = prefs.github_token if prefs else ""
                new_ver, copied = updater.install_update_from_github(repo=repo, branch=branch, token=token)
                msg = f"Update GitHub ke v{new_ver} selesai ({copied} file)!"
        except Exception as e:
            updater.UPDATE_STATE["error"] = str(e)
            updater.UPDATE_STATE["status"] = str(e)
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}

        if self.reload_scripts and not bpy.app.background:
            bpy.app.timers.register(_deferred_reload_scripts, first_interval=0.1)

        self.report({"INFO"}, msg)
        return {"FINISHED"}
