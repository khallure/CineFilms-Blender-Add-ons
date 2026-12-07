"""Shared N-Panel UI for CineFilm Realism Compositor v2.0.0 across 3D Viewport, Compositor & Image Editor."""

import bpy
from bpy.types import Panel

from . import node_builder, presets, updater


def draw_cinefilm_ui(layout, context):
    scene = context.scene
    gnode = node_builder.find_master_group_node(scene)
    comp_tree = node_builder.get_scene_comp_tree(scene)
    ver = updater.get_installed_version()

    # Header & Update Alert Banner
    hdr = layout.row(align=True)
    hdr.label(text=f"CineFilm v{ver} · khallure studios", icon="CAMERA_DATA")
    if updater.UPDATE_STATE.get("update_available"):
        alert = layout.box()
        alert.alert = True
        alert.label(text=f"Update Baru Tersedia: v{updater.UPDATE_STATE.get('remote_version')}!", icon="IMPORT")
        alert.operator("cinefilm.install_update", text="Update Sekarang (1-Klik)", icon="FILE_REFRESH")

    # 1. Setup & Source
    box = layout.box()
    box.label(text="1. Setup & Sumber Gambar", icon="NODETREE")
    brow = box.row(align=True)
    op_build = brow.operator("cinefilm.build_compositor", text="Build / Reset", icon="FILE_REFRESH")
    op_build.insert_mode = False
    op_ins = brow.operator("cinefilm.build_compositor", text="Insert (Keep)", icon="PLUS")
    op_ins.insert_mode = True

    srow = box.row(align=True)
    op_3d = srow.operator("cinefilm.set_color_mode", text="3D Render (AgX)", icon="SCENE_DATA")
    op_3d.mode = "AGX"
    srow.operator("cinefilm.load_image", text="Load Image", icon="IMAGE_DATA")

    # Color Management quick strip
    cm_row = box.row(align=True)
    cm_row.label(text="Color:")
    vt = scene.view_settings.view_transform
    for m_key, m_lbl, active_vt in (
        ("AGX", "AgX", "AgX"),
        ("ACES2", "ACES 2", "ACES 2.0"),
        ("PBR_NEUTRAL", "PBR", "Khronos PBR Neutral"),
        ("IMAGE_LDR", "Std", "Standard"),
    ):
        op_cm = cm_row.operator("cinefilm.set_color_mode", text=m_lbl, depress=(vt == active_vt))
        op_cm.mode = m_key

    if comp_tree:
        sw = comp_tree.nodes.get("Input_Source_Switch")
        ext = comp_tree.nodes.get("External_Image")
        if sw and sw.inputs["Switch"].default_value:
            img_name = ext.image.name if (ext and ext.image) else "Belum ada gambar"
            box.label(text=f"Aktif: Image ({img_name})", icon="CHECKMARK")
        else:
            box.label(text=f"Aktif: 3D Render ({vt})", icon="CHECKMARK")

    # 2. Presets (10 Built-In Film Stocks + Custom User JSON Presets)
    pbox = layout.box()
    prow = pbox.row()
    prow.prop(
        scene,
        "cinefilm_show_presets",
        text="2. Preset Film (10 Stok + User)",
        icon="TRIA_DOWN" if scene.cinefilm_show_presets else "TRIA_RIGHT",
        emboss=False,
    )
    if scene.cinefilm_show_presets:
        col = pbox.column(align=True)
        for key, label, _desc in presets.PRESET_ITEMS:
            op = col.operator("cinefilm.apply_preset", text=label, depress=(scene.cinefilm_preset == key))
            op.preset_key = key

        u_names = presets.list_user_presets()
        pbox.separator()
        urow_hdr = pbox.row(align=True)
        urow_hdr.label(text=f"User Presets ({len(u_names)}):", icon="BOOKMARKS")
        urow_hdr.operator("cinefilm.save_user_preset", text="Save", icon="ADD")
        for uname in u_names:
            r = pbox.row(align=True)
            ukey = f"user::{uname}"
            op_u = r.operator("cinefilm.apply_preset", text=uname, depress=(scene.cinefilm_preset == ukey))
            op_u.preset_key = ukey
            op_del = r.operator("cinefilm.delete_user_preset", text="", icon="TRASH")
            op_del.preset_name = uname

    if gnode is None:
        layout.label(text="Klik 'Build / Reset' untuk membuat node.", icon="INFO")
        _draw_updater_box(layout, scene)
        return

    # 3. Custom 3D LUT (.cube)
    lbox = layout.box()
    lbox.label(text="3. Custom 3D LUT (.cube)", icon="COLOR")
    lrow = lbox.row(align=True)
    lrow.operator("cinefilm.load_lut", text="Load .cube LUT", icon="FILEBROWSER")
    lrow.operator("cinefilm.clear_lut", text="", icon="X")
    lbox.label(text=f"LUT: {scene.cinefilm_lut_name}", icon="FILE")
    for lname in ("10. Custom 3D LUT (.cube)", "LUT Strength", "LUT Log Space (AgX Log)"):
        lsock = gnode.inputs.get(lname)
        if lsock is not None:
            lbox.prop(lsock, "default_value", text=lname)

    # 4. Quick Inspection & Performance
    qbox = layout.box()
    qbox.label(text="4. Kontrol Cepat & Inspeksi", icon="RESTRICT_VIEW_OFF")
    row = qbox.row(align=True)
    sock_mix = gnode.inputs.get("Master Mix (Before/After)")
    ab_lbl = "BEFORE" if (sock_mix and sock_mix.default_value > 0.5) else "AFTER"
    row.operator("cinefilm.toggle_ab", text=f"A/B ({ab_lbl})", icon="ARROW_LEFTRIGHT")

    sock_wipe = gnode.inputs.get("Split Wipe Enable")
    row.operator("cinefilm.toggle_wipe", text="Split Wipe", icon="SPLIT_HORIZONTAL", depress=bool(sock_wipe and sock_wipe.default_value))

    sock_fc = gnode.inputs.get("False Color Check")
    row.operator("cinefilm.toggle_false_color", text="False Color", icon="LIGHT_SUN", depress=bool(sock_fc and sock_fc.default_value))

    if sock_mix:
        qbox.prop(sock_mix, "default_value", text="Master Mix")
    if sock_wipe and sock_wipe.default_value:
        wcol = qbox.column(align=True)
        if "Wipe Position" in gnode.inputs:
            wcol.prop(gnode.inputs["Wipe Position"], "default_value", text="Wipe Position")
        if "Wipe Angle" in gnode.inputs:
            wcol.prop(gnode.inputs["Wipe Angle"], "default_value", text="Wipe Angle")

    prow2 = qbox.row(align=True)
    prow2.label(text="Quality:")
    op_d = prow2.operator("cinefilm.set_perf_mode", text="Draft (Fast)", depress=(scene.cinefilm_perf_mode == "DRAFT"))
    op_d.mode = "DRAFT"
    op_f = prow2.operator("cinefilm.set_perf_mode", text="Final (High)", depress=(scene.cinefilm_perf_mode == "FINAL"))
    op_f.mode = "FINAL"

    vrow = qbox.row(align=True)
    vrow.label(text="Live 3D:")
    for vmode, vlbl in (("CAMERA", "Cam"), ("ALWAYS", "All"), ("DISABLED", "Off")):
        op_v = vrow.operator("cinefilm.toggle_viewport_comp", text=vlbl)
        op_v.mode = vmode

    # 5. Full Control Sliders (14 Modular Stages)
    sbox = layout.box()
    sbox.label(text="5. Full Control Sliders (14 Tahap)", icon="PREFERENCES")
    sbox.prop(scene, "cinefilm_show_all_controls", text="Tampilkan Semua Slider di Sidebar")

    if scene.cinefilm_show_all_controls:
        sections = [
            ("01. Exposure & White Balance", ["LDR Image Mode (PNG/JPG)", "Exposure", "Warmth (-Cool / +Warm)", "Tint (-Green / +Magenta)"]),
            ("02. Dreamy Glow (Pro-Mist)", ["Dreamy Strength", "Dreamy Threshold", "Dreamy Size", "Dreamy Softness", "Dreamy Tint"]),
            ("03. Highlight Bloom", ["Bloom Strength", "Bloom Threshold", "Bloom Size", "Bloom Tint"]),
            ("04. Optical Aperture Kernel", ["Aperture Strength", "Aperture Threshold", "Aperture Size", "Aperture Blades", "Aperture Roundness", "Aperture Angle", "Aperture Ring", "Aperture Chroma", "Aperture Tint"]),
            ("05. Anamorphic & Star Streaks", ["Streaks Strength", "Streaks Threshold", "Streaks Count", "Streaks Angle", "Streaks Fade", "Streaks Color Mod", "Streaks Tint"]),
            ("06. 35mm Film Halation", ["Halation Strength", "Halation Threshold", "Halation Spread", "Halation Color"]),
            ("07. Lens Ghosts & Dirt", ["Ghosts Strength", "Ghosts Threshold", "Ghosts Color Mod", "Lens Dirt Strength", "Lens Dirt Scale"]),
            ("08. Camera Lens Optics", ["Lens Softness (px)", "Lens Distortion", "Chromatic Aberration"]),
            ("09. Log Film Color & Density", ["Use AgX Log Space", "Film Density (Subtractive)", "Split Tone Strength", "Shadows Tint", "Midtones Tint", "Highlights Tint", "Filmic Contrast", "Shadow Lift (Matte Black)", "Saturation", "Gamma"]),
            ("11. Optical Vignette", ["Vignette Strength", "Vignette Radius", "Vignette Softness", "Vignette Roundness", "Vignette Color"]),
            ("12. 35mm Grain & Gate Motion", ["Grain Strength", "Grain Size", "Grain Color (Mono/RGB)", "Animate Grain", "Grain Seed", "Gate Weave", "Film Breath (Flicker)"]),
            (None, ["Micro Sharpen", "Cinema Letterbox"]),
        ]
        for toggle_name, params in sections:
            sec_box = sbox.box()
            if toggle_name and toggle_name in gnode.inputs:
                t_sock = gnode.inputs[toggle_name]
                sec_box.prop(t_sock, "default_value", text=toggle_name)
                active = bool(t_sock.default_value)
            else:
                sec_box.label(text="13. Micro Sharpen & Letterbox")
                active = True
            if active:
                sub = sec_box.column(align=True)
                for pname in params:
                    psock = gnode.inputs.get(pname)
                    if psock is not None:
                        sub.prop(psock, "default_value", text=pname)

    # 6. Auto-Update
    _draw_updater_box(layout, scene)


def _draw_updater_box(layout, scene):
    ubox = layout.box()
    urow = ubox.row()
    urow.prop(
        scene,
        "cinefilm_show_updater",
        text=f"6. Auto-Update (v{updater.get_installed_version()})",
        icon="TRIA_DOWN" if scene.cinefilm_show_updater else "TRIA_RIGHT",
        emboss=False,
    )
    if scene.cinefilm_show_updater:
        r1 = ubox.row(align=True)
        r1.operator("cinefilm.check_update", text="Cek Update", icon="VIEWZOOM")
        r1.operator("cinefilm.install_update", text="Update Sekarang", icon="IMPORT")

        r2 = ubox.row(align=True)
        op_gh = r2.operator("cinefilm.install_update", text="Via GitHub", icon="URL")
        op_gh.source = "GITHUB"
        op_loc = r2.operator("cinefilm.install_update", text="Via Repo Lokal", icon="FILE_FOLDER")
        op_loc.source = "LOCAL_REPO"

        status = updater.UPDATE_STATE.get("status", "")
        if status:
            col = ubox.column(align=True)
            for chunk_idx in range(0, len(status), 44):
                col.label(text=status[chunk_idx : chunk_idx + 44])


class CINEFILM_PT_compositor(Panel):
    bl_label = "CineFilm Realism"
    bl_idname = "CINEFILM_PT_compositor"
    bl_space_type = "NODE_EDITOR"
    bl_region_type = "UI"
    bl_category = "CineFilm"

    @classmethod
    def poll(cls, context):
        space = context.space_data
        return space is not None and space.type == "NODE_EDITOR" and space.tree_type == "CompositorNodeTree"

    def draw(self, context):
        draw_cinefilm_ui(self.layout, context)


class CINEFILM_PT_view3d(Panel):
    bl_label = "CineFilm Realism"
    bl_idname = "CINEFILM_PT_view3d"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "CineFilm"

    def draw(self, context):
        draw_cinefilm_ui(self.layout, context)


class CINEFILM_PT_image_editor(Panel):
    bl_label = "CineFilm Realism"
    bl_idname = "CINEFILM_PT_image_editor"
    bl_space_type = "IMAGE_EDITOR"
    bl_region_type = "UI"
    bl_category = "CineFilm"

    def draw(self, context):
        draw_cinefilm_ui(self.layout, context)
