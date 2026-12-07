"""14-Stage v2.0.0 Photochemical Cinema Master Compositor Node Group & Scene Attachment."""

import math
import os
import bpy

from . import lut_engine

MASTER_GROUP_NAME = "CineFilm_Realism_Master"
COMP_TREE_NAME = "CineFilm_Compositor"
EFFECT_NAME = "CineFilm Compositor"


# ---------------------------------------------------------------------------
# Node Graph Helper Utilities (Verified Blender 5.3.0 Socket Identifiers)
# ---------------------------------------------------------------------------

def get_socket(node, identifier, is_output=False):
    coll = node.outputs if is_output else node.inputs
    for sock in coll:
        if sock.identifier == identifier:
            return sock
    return coll[identifier]


def add_frame(nt, label, color=(0.22, 0.22, 0.22)):
    frame = nt.nodes.new("NodeFrame")
    frame.label = label
    frame.use_custom_color = True
    frame.color = color
    frame.label_size = 18
    return frame


def add_mix_rgba(nt, blend_type="MIX", clamp_result=False, clamp_factor=True, factor=1.0, label="", frame=None, loc=(0, 0)):
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    node.blend_type = blend_type
    node.clamp_result = clamp_result
    node.clamp_factor = clamp_factor
    get_socket(node, "Factor_Float").default_value = factor
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_mix_vec(nt, clamp_factor=True, factor=0.5, label="", frame=None, loc=(0, 0)):
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "VECTOR"
    node.clamp_factor = clamp_factor
    get_socket(node, "Factor_Float").default_value = factor
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_math(nt, operation, val0=0.0, val1=0.0, use_clamp=False, label="", frame=None, loc=(0, 0)):
    node = nt.nodes.new("ShaderNodeMath")
    node.operation = operation
    node.use_clamp = use_clamp
    node.inputs[0].default_value = val0
    if len(node.inputs) > 1:
        node.inputs[1].default_value = val1
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_vmath(nt, operation, v0=(0.0, 0.0, 0.0), v1=(0.0, 0.0, 0.0), scale=1.0, label="", frame=None, loc=(0, 0)):
    node = nt.nodes.new("ShaderNodeVectorMath")
    node.operation = operation
    node.inputs[0].default_value = v0
    if len(node.inputs) > 1 and node.inputs[1].type == "VECTOR":
        node.inputs[1].default_value = v1
    if len(node.inputs) > 3 and node.inputs[3].type == "VALUE":
        node.inputs[3].default_value = scale
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_map_range(nt, from_min=0.0, from_max=1.0, to_min=0.0, to_max=1.0, interp="LINEAR", clamp=True, label="", frame=None, loc=(0, 0)):
    node = nt.nodes.new("ShaderNodeMapRange")
    node.data_type = "FLOAT"
    node.interpolation_type = interp
    node.clamp = clamp
    node.inputs[1].default_value = from_min
    node.inputs[2].default_value = from_max
    node.inputs[3].default_value = to_min
    node.inputs[4].default_value = to_max
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_switch(nt, label="", frame=None, loc=(0, 0)):
    node = nt.nodes.new("CompositorNodeSwitch")
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_socket(
    nt,
    name,
    socket_type,
    default=None,
    min_val=None,
    max_val=None,
    subtype=None,
    parent=None,
    is_toggle=False,
    description="",
):
    sock = nt.interface.new_socket(
        name=name,
        description=description,
        in_out="INPUT",
        socket_type=socket_type,
        parent=parent,
    )
    if is_toggle:
        sock.is_panel_toggle = True
    if subtype is not None:
        sock.subtype = subtype
    if min_val is not None:
        sock.min_value = min_val
    if max_val is not None:
        sock.max_value = max_val
    if default is not None:
        sock.default_value = default
    return sock


def add_glare_branch(
    nt,
    source_socket,
    toggle_socket,
    glare_type,
    label,
    frame,
    y_offset,
    threshold_socket,
    strength_socket,
    size_socket=None,
    tint_socket=None,
    smoothness_val=0.25,
    smoothness_socket=None,
    saturation_val=1.0,
    streaks_count_socket=None,
    streaks_angle_socket=None,
    streaks_fade_socket=None,
    color_mod_socket=None,
    kernel_color_socket=None,
    iterations=3,
    quality="High",
):
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.label = label
    glare.parent = frame
    glare.location = (-800, y_offset)
    glare.inputs["Type"].default_value = glare_type
    glare.inputs["Quality"].default_value = quality
    glare.inputs["Clamp"].default_value = True
    glare.inputs["Maximum"].default_value = 15.0
    glare.inputs["Smoothness"].default_value = smoothness_val
    glare.inputs["Saturation"].default_value = saturation_val
    glare.inputs["Iterations"].default_value = iterations

    nt.links.new(source_socket, glare.inputs["Image"])
    nt.links.new(threshold_socket, glare.inputs["Threshold"])
    nt.links.new(strength_socket, glare.inputs["Strength"])

    if size_socket is not None:
        nt.links.new(size_socket, glare.inputs["Size"])
    if tint_socket is not None:
        nt.links.new(tint_socket, glare.inputs["Tint"])
    if smoothness_socket is not None:
        nt.links.new(smoothness_socket, glare.inputs["Smoothness"])
    if streaks_count_socket is not None:
        nt.links.new(streaks_count_socket, glare.inputs["Streaks"])
    if streaks_angle_socket is not None:
        nt.links.new(streaks_angle_socket, glare.inputs["Streaks Angle"])
    if streaks_fade_socket is not None:
        nt.links.new(streaks_fade_socket, glare.inputs["Fade"])
    if color_mod_socket is not None:
        nt.links.new(color_mod_socket, glare.inputs["Color Modulation"])
    if kernel_color_socket is not None:
        glare.inputs["Kernel Data Type"].default_value = "Color"
        nt.links.new(kernel_color_socket, get_socket(glare, "Color Kernel"))

    sw = add_switch(nt, label=f"Enable {label}", frame=frame, loc=(-520, y_offset))
    sw.inputs["Off"].default_value = (0.0, 0.0, 0.0, 0.0)
    nt.links.new(toggle_socket, sw.inputs["Switch"])
    nt.links.new(glare.outputs["Glare"], sw.inputs["On"])
    return sw.outputs["Image"]


# ---------------------------------------------------------------------------
# Master Reusable Node Group Builder (14 Stages, Zero Python Drivers)
# ---------------------------------------------------------------------------

def build_master_group(rebuild=True):
    lut_nt = lut_engine.build_lut_subgroup(rebuild=rebuild)

    existing = bpy.data.node_groups.get(MASTER_GROUP_NAME)
    if existing is not None:
        if not rebuild:
            return existing
        nt = existing
        nt.nodes.clear()
        nt.interface.clear()
    else:
        nt = bpy.data.node_groups.new(MASTER_GROUP_NAME, "CompositorNodeTree")

    nt.use_fake_user = True

    nt.interface.new_socket(name="Image", in_out="INPUT", socket_type="NodeSocketColor")
    nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    # -----------------------------------------------------------------------
    # 14 Organized Panels (Toggle socket name == Panel name for Blender 5.x)
    # -----------------------------------------------------------------------
    p01 = nt.interface.new_panel("01. Exposure & White Balance", default_closed=False)
    add_socket(nt, "01. Exposure & White Balance", "NodeSocketBool", True, parent=p01, is_toggle=True)
    add_socket(nt, "LDR Image Mode (PNG/JPG)", "NodeSocketBool", False, parent=p01, description="Nyalakan saat pakai gambar PNG/JPG agar efek cahaya & halation tetap hidup")
    add_socket(nt, "Exposure", "NodeSocketFloat", 0.0, -4.0, 4.0, parent=p01)
    add_socket(nt, "Warmth (-Cool / +Warm)", "NodeSocketFloat", 0.06, -1.0, 1.0, "FACTOR", parent=p01)
    add_socket(nt, "Tint (-Green / +Magenta)", "NodeSocketFloat", 0.0, -1.0, 1.0, "FACTOR", parent=p01)

    p02 = nt.interface.new_panel("02. Dreamy Glow (Pro-Mist)", default_closed=False)
    add_socket(nt, "02. Dreamy Glow (Pro-Mist)", "NodeSocketBool", True, parent=p02, is_toggle=True)
    add_socket(nt, "Dreamy Strength", "NodeSocketFloat", 0.20, 0.0, 2.0, parent=p02)
    add_socket(nt, "Dreamy Threshold", "NodeSocketFloat", 0.85, 0.0, 10.0, parent=p02)
    add_socket(nt, "Dreamy Size", "NodeSocketFloat", 0.72, 0.0, 1.0, "FACTOR", parent=p02)
    add_socket(nt, "Dreamy Softness", "NodeSocketFloat", 0.35, 0.0, 1.0, "FACTOR", parent=p02)
    add_socket(nt, "Dreamy Tint", "NodeSocketColor", (1.0, 0.96, 0.90, 1.0), parent=p02)

    p03 = nt.interface.new_panel("03. Highlight Bloom", default_closed=True)
    add_socket(nt, "03. Highlight Bloom", "NodeSocketBool", True, parent=p03, is_toggle=True)
    add_socket(nt, "Bloom Strength", "NodeSocketFloat", 0.16, 0.0, 2.0, parent=p03)
    add_socket(nt, "Bloom Threshold", "NodeSocketFloat", 1.20, 0.0, 15.0, parent=p03)
    add_socket(nt, "Bloom Size", "NodeSocketFloat", 0.42, 0.0, 1.0, "FACTOR", parent=p03)
    add_socket(nt, "Bloom Tint", "NodeSocketColor", (1.0, 0.97, 0.92, 1.0), parent=p03)

    p04 = nt.interface.new_panel("04. Optical Aperture Kernel", default_closed=True)
    add_socket(nt, "04. Optical Aperture Kernel", "NodeSocketBool", False, parent=p04, is_toggle=True)
    add_socket(nt, "Aperture Strength", "NodeSocketFloat", 0.14, 0.0, 2.0, parent=p04, description="Bloom bentuk bilah aperture lensa asli (Blender 5.x Kernel Glare)")
    add_socket(nt, "Aperture Threshold", "NodeSocketFloat", 1.35, 0.0, 15.0, parent=p04)
    add_socket(nt, "Aperture Size", "NodeSocketFloat", 0.48, 0.0, 1.0, "FACTOR", parent=p04)
    add_socket(nt, "Aperture Blades", "NodeSocketInt", 6, 3, 12, parent=p04)
    add_socket(nt, "Aperture Roundness", "NodeSocketFloat", 0.25, 0.0, 1.0, "FACTOR", parent=p04)
    add_socket(nt, "Aperture Angle", "NodeSocketFloat", 0.0, -math.pi, math.pi, "ANGLE", parent=p04)
    add_socket(nt, "Aperture Ring", "NodeSocketFloat", 0.0, 0.0, 0.9, "FACTOR", parent=p04)
    add_socket(nt, "Aperture Chroma", "NodeSocketFloat", 0.15, 0.0, 1.0, "FACTOR", parent=p04)
    add_socket(nt, "Aperture Tint", "NodeSocketColor", (1.0, 0.95, 0.88, 1.0), parent=p04)

    p05 = nt.interface.new_panel("05. Anamorphic & Star Streaks", default_closed=True)
    add_socket(nt, "05. Anamorphic & Star Streaks", "NodeSocketBool", True, parent=p05, is_toggle=True)
    add_socket(nt, "Streaks Strength", "NodeSocketFloat", 0.15, 0.0, 2.0, parent=p05)
    add_socket(nt, "Streaks Threshold", "NodeSocketFloat", 1.35, 0.0, 15.0, parent=p05)
    add_socket(nt, "Streaks Count", "NodeSocketInt", 2, 2, 16, parent=p05)
    add_socket(nt, "Streaks Angle", "NodeSocketFloat", 0.0, -math.pi, math.pi, "ANGLE", parent=p05)
    add_socket(nt, "Streaks Fade", "NodeSocketFloat", 0.88, 0.75, 0.99, "FACTOR", parent=p05)
    add_socket(nt, "Streaks Color Mod", "NodeSocketFloat", 0.25, 0.0, 1.0, "FACTOR", parent=p05)
    add_socket(nt, "Streaks Tint", "NodeSocketColor", (0.92, 0.96, 1.0, 1.0), parent=p05)

    p06 = nt.interface.new_panel("06. 35mm Film Halation", default_closed=True)
    add_socket(nt, "06. 35mm Film Halation", "NodeSocketBool", True, parent=p06, is_toggle=True)
    add_socket(nt, "Halation Strength", "NodeSocketFloat", 0.16, 0.0, 2.0, parent=p06)
    add_socket(nt, "Halation Threshold", "NodeSocketFloat", 1.05, 0.0, 15.0, parent=p06)
    add_socket(nt, "Halation Spread", "NodeSocketFloat", 0.28, 0.0, 1.0, "FACTOR", parent=p06)
    add_socket(nt, "Halation Color", "NodeSocketColor", (1.0, 0.20, 0.04, 1.0), parent=p06)

    p07 = nt.interface.new_panel("07. Lens Ghosts & Dirt", default_closed=True)
    add_socket(nt, "07. Lens Ghosts & Dirt", "NodeSocketBool", False, parent=p07, is_toggle=True)
    add_socket(nt, "Ghosts Strength", "NodeSocketFloat", 0.08, 0.0, 1.5, parent=p07)
    add_socket(nt, "Ghosts Threshold", "NodeSocketFloat", 1.80, 0.0, 15.0, parent=p07)
    add_socket(nt, "Ghosts Color Mod", "NodeSocketFloat", 0.35, 0.0, 1.0, "FACTOR", parent=p07)
    add_socket(nt, "Lens Dirt Strength", "NodeSocketFloat", 0.25, 0.0, 2.0, parent=p07, description="Debu lensa halus yang hanya berpendar saat tersorot cahaya terang")
    add_socket(nt, "Lens Dirt Scale", "NodeSocketFloat", 1.0, 0.25, 4.0, parent=p07)

    p08 = nt.interface.new_panel("08. Camera Lens Optics", default_closed=True)
    add_socket(nt, "08. Camera Lens Optics", "NodeSocketBool", True, parent=p08, is_toggle=True)
    add_socket(nt, "Lens Softness (px)", "NodeSocketFloat", 0.32, 0.0, 8.0, parent=p08)
    add_socket(nt, "Lens Distortion", "NodeSocketFloat", -0.008, -0.15, 0.15, parent=p08)
    add_socket(nt, "Chromatic Aberration", "NodeSocketFloat", 0.005, 0.0, 0.10, parent=p08)

    p09 = nt.interface.new_panel("09. Log Film Color & Density", default_closed=False)
    add_socket(nt, "09. Log Film Color & Density", "NodeSocketBool", True, parent=p09, is_toggle=True)
    add_socket(nt, "Use AgX Log Space", "NodeSocketBool", True, parent=p09, description="Olah warna di ruang logaritmik AgX Log agar roll-off gelap/terang halus ala film bioskop")
    add_socket(nt, "Film Density (Subtractive)", "NodeSocketFloat", 0.22, 0.0, 1.0, "FACTOR", parent=p09, description="Kepadatan tinta film CMY: warna pekat jadi lebih dalam & kaya, tidak seperti neon digital")
    add_socket(nt, "Split Tone Strength", "NodeSocketFloat", 0.55, 0.0, 1.0, "FACTOR", parent=p09)
    add_socket(nt, "Shadows Tint", "NodeSocketColor", (0.955, 0.985, 1.0, 1.0), parent=p09)
    add_socket(nt, "Midtones Tint", "NodeSocketColor", (1.0, 0.992, 0.978, 1.0), parent=p09)
    add_socket(nt, "Highlights Tint", "NodeSocketColor", (1.0, 0.980, 0.940, 1.0), parent=p09)
    add_socket(nt, "Filmic Contrast", "NodeSocketFloat", 0.28, 0.0, 1.0, "FACTOR", parent=p09)
    add_socket(nt, "Shadow Lift (Matte Black)", "NodeSocketFloat", 0.14, 0.0, 1.0, "FACTOR", parent=p09)
    add_socket(nt, "Saturation", "NodeSocketFloat", 1.05, 0.0, 2.0, parent=p09)
    add_socket(nt, "Gamma", "NodeSocketFloat", 1.0, 0.5, 1.8, parent=p09)

    p10 = nt.interface.new_panel("10. Custom 3D LUT (.cube)", default_closed=True)
    add_socket(nt, "10. Custom 3D LUT (.cube)", "NodeSocketBool", False, parent=p10, is_toggle=True)
    add_socket(nt, "LUT Strength", "NodeSocketFloat", 0.0, 0.0, 1.0, "FACTOR", parent=p10)
    add_socket(nt, "LUT Size", "NodeSocketFloat", 17.0, 2.0, 128.0, parent=p10)
    add_socket(nt, "LUT Log Space (AgX Log)", "NodeSocketBool", True, parent=p10)

    p11 = nt.interface.new_panel("11. Optical Vignette", default_closed=False)
    add_socket(nt, "11. Optical Vignette", "NodeSocketBool", True, parent=p11, is_toggle=True)
    add_socket(nt, "Vignette Strength", "NodeSocketFloat", 0.34, 0.0, 1.0, "FACTOR", parent=p11)
    add_socket(nt, "Vignette Radius", "NodeSocketFloat", 0.58, 0.05, 1.4, parent=p11)
    add_socket(nt, "Vignette Softness", "NodeSocketFloat", 0.85, 0.10, 2.5, parent=p11)
    add_socket(nt, "Vignette Roundness", "NodeSocketFloat", 0.35, 0.0, 1.0, "FACTOR", parent=p11)
    add_socket(nt, "Vignette Color", "NodeSocketColor", (0.0, 0.0, 0.0, 1.0), parent=p11)

    p12 = nt.interface.new_panel("12. 35mm Grain & Gate Motion", default_closed=True)
    add_socket(nt, "12. 35mm Grain & Gate Motion", "NodeSocketBool", True, parent=p12, is_toggle=True)
    add_socket(nt, "Grain Strength", "NodeSocketFloat", 0.22, 0.0, 1.5, parent=p12)
    add_socket(nt, "Grain Size", "NodeSocketFloat", 1.0, 0.25, 4.0, parent=p12)
    add_socket(nt, "Grain Color (Mono/RGB)", "NodeSocketFloat", 0.25, 0.0, 1.0, "FACTOR", parent=p12)
    add_socket(nt, "Animate Grain", "NodeSocketBool", True, parent=p12)
    add_socket(nt, "Grain Seed", "NodeSocketFloat", 1.0, 0.0, 1000.0, parent=p12)
    add_socket(nt, "Gate Weave", "NodeSocketFloat", 0.0, 0.0, 1.0, "FACTOR", parent=p12, description="Goyangan mikro proyektor film antar frame (untuk video)")
    add_socket(nt, "Film Breath (Flicker)", "NodeSocketFloat", 0.0, 0.0, 1.0, "FACTOR", parent=p12, description="Fluktuasi terang-gelap organik halus ala pita seluloid")

    p13 = nt.interface.new_panel("13. Micro Sharpen & Letterbox", default_closed=False)
    add_socket(nt, "Micro Sharpen", "NodeSocketFloat", 0.12, 0.0, 1.0, "FACTOR", parent=p13)
    add_socket(nt, "Cinema Letterbox", "NodeSocketFloat", 0.0, 0.0, 1.0, "FACTOR", parent=p13, description="Bar hitam sinema (0.45 ~ 1.85:1, 0.85 ~ 2.39:1 Cinemascope)")

    p14 = nt.interface.new_panel("14. Master Mix, Wipe & False Color", default_closed=False)
    add_socket(nt, "Master Mix (Before/After)", "NodeSocketFloat", 1.0, 0.0, 1.0, "FACTOR", parent=p14)
    add_socket(nt, "Split Wipe Enable", "NodeSocketBool", False, parent=p14)
    add_socket(nt, "Wipe Position", "NodeSocketFloat", 0.5, 0.0, 1.0, "FACTOR", parent=p14)
    add_socket(nt, "Wipe Angle", "NodeSocketFloat", math.pi * 0.5, -math.pi, math.pi, "ANGLE", parent=p14)
    add_socket(nt, "False Color Check", "NodeSocketBool", False, parent=p14, description="Peta warna pengukur eksposur ala kamera bioskop ARRI")

    # -----------------------------------------------------------------------
    # Group Input, Output, Shared Coordinates & Native SceneTime
    # -----------------------------------------------------------------------
    gin = nt.nodes.new("NodeGroupInput")
    gin.location = (-2550, 0)

    gout = nt.nodes.new("NodeGroupOutput")
    gout.location = (4500, 300)

    f_shared = add_frame(nt, "Shared Coordinates & SceneTime (Zero Driver)", (0.18, 0.18, 0.18))
    img_coords = nt.nodes.new("CompositorNodeImageCoordinates")
    img_coords.parent = f_shared
    img_coords.location = (-2200, -900)
    nt.links.new(gin.outputs["Image"], img_coords.inputs["Image"])

    scene_time = nt.nodes.new("CompositorNodeSceneTime")
    scene_time.parent = f_shared
    scene_time.location = (-2200, -1120)

    # -----------------------------------------------------------------------
    # STAGE 01: Exposure, White Balance & LDR Highlight Knee
    # -----------------------------------------------------------------------
    f01 = add_frame(nt, "01. Exposure & White Balance", (0.18, 0.22, 0.28))

    exp_node = nt.nodes.new("CompositorNodeExposure")
    exp_node.parent = f01
    exp_node.location = (-2150, 120)
    nt.links.new(gin.outputs["Image"], exp_node.inputs["Image"])
    nt.links.new(gin.outputs["Exposure"], exp_node.inputs["Exposure"])

    map_warmth = add_map_range(nt, -1.0, 1.0, 9500.0, 3500.0, label="Warmth->Kelvin", frame=f01, loc=(-2150, -80))
    nt.links.new(gin.outputs["Warmth (-Cool / +Warm)"], map_warmth.inputs[0])

    map_tint = add_map_range(nt, -1.0, 1.0, -30.0, 50.0, label="Tint->Offset", frame=f01, loc=(-2150, -280))
    nt.links.new(gin.outputs["Tint (-Green / +Magenta)"], map_tint.inputs[0])

    wb_node = nt.nodes.new("CompositorNodeColorBalance")
    wb_node.parent = f01
    wb_node.location = (-1880, 60)
    wb_node.inputs["Type"].default_value = "White Point"
    get_socket(wb_node, "Input Temperature").default_value = 6500.0
    get_socket(wb_node, "Input Tint").default_value = 10.0
    nt.links.new(exp_node.outputs["Image"], wb_node.inputs["Image"])
    nt.links.new(map_warmth.outputs[0], get_socket(wb_node, "Output Temperature"))
    nt.links.new(map_tint.outputs[0], get_socket(wb_node, "Output Tint"))

    sw01 = add_switch(nt, label="Enable Exp/WB", frame=f01, loc=(-1620, 60))
    nt.links.new(gin.outputs["01. Exposure & White Balance"], sw01.inputs["Switch"])
    nt.links.new(gin.outputs["Image"], sw01.inputs["Off"])
    nt.links.new(wb_node.outputs["Image"], sw01.inputs["On"])
    stage1_out = sw01.outputs["Image"]

    luma_ldr = nt.nodes.new("CompositorNodeRGBToBW")
    luma_ldr.parent = f01
    luma_ldr.location = (-1620, -180)
    nt.links.new(stage1_out, luma_ldr.inputs["Image"])

    ldr_knee = add_map_range(nt, 0.42, 0.95, 0.0, 1.55, interp="SMOOTHERSTEP", clamp=True, label="LDR Knee", frame=f01, loc=(-1440, -180))
    nt.links.new(luma_ldr.outputs["Val"], ldr_knee.inputs[0])

    ldr_boost = add_math(nt, "ADD", val0=1.0, label="LDR Boost", frame=f01, loc=(-1260, -180))
    nt.links.new(ldr_knee.outputs[0], ldr_boost.inputs[1])

    ldr_scaled = add_vmath(nt, "SCALE", label="LDR Glare Expand", frame=f01, loc=(-1260, -360))
    nt.links.new(stage1_out, ldr_scaled.inputs[0])
    nt.links.new(ldr_boost.outputs[0], ldr_scaled.inputs[3])

    sw_ldr = add_switch(nt, label="LDR Glare Source", frame=f01, loc=(-1260, -20))
    nt.links.new(gin.outputs["LDR Image Mode (PNG/JPG)"], sw_ldr.inputs["Switch"])
    nt.links.new(stage1_out, sw_ldr.inputs["Off"])
    nt.links.new(ldr_scaled.outputs["Vector"], sw_ldr.inputs["On"])
    glare_source = sw_ldr.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGES 02-07: Parallel Optical Glare, Kernel Aperture, Dual-Layer Halation & Lens Dirt
    # -----------------------------------------------------------------------
    f_glare = add_frame(nt, "02-07. Optical Glare & Emulsion Bank", (0.28, 0.22, 0.14))

    g_dreamy = add_glare_branch(
        nt, glare_source, gin.outputs["02. Dreamy Glow (Pro-Mist)"],
        "Fog Glow", "Dreamy Pro-Mist", f_glare, 1300,
        threshold_socket=gin.outputs["Dreamy Threshold"],
        strength_socket=gin.outputs["Dreamy Strength"],
        size_socket=gin.outputs["Dreamy Size"],
        tint_socket=gin.outputs["Dreamy Tint"],
        smoothness_socket=gin.outputs["Dreamy Softness"],
    )

    g_bloom = add_glare_branch(
        nt, glare_source, gin.outputs["03. Highlight Bloom"],
        "Bloom", "Highlight Bloom", f_glare, 900,
        threshold_socket=gin.outputs["Bloom Threshold"],
        strength_socket=gin.outputs["Bloom Strength"],
        size_socket=gin.outputs["Bloom Size"],
        tint_socket=gin.outputs["Bloom Tint"],
        smoothness_val=0.20,
    )

    # Stage 04: Blender 5.x Optical Aperture Kernel (BokehImage -> Glare Kernel)
    bokeh_img = nt.nodes.new("CompositorNodeBokehImage")
    bokeh_img.parent = f_glare
    bokeh_img.location = (-1040, 500)
    nt.links.new(gin.outputs["Aperture Blades"], bokeh_img.inputs["Flaps"])
    nt.links.new(gin.outputs["Aperture Angle"], bokeh_img.inputs["Angle"])
    nt.links.new(gin.outputs["Aperture Roundness"], bokeh_img.inputs["Roundness"])
    nt.links.new(gin.outputs["Aperture Ring"], bokeh_img.inputs["Catadioptric Size"])
    nt.links.new(gin.outputs["Aperture Chroma"], bokeh_img.inputs["Color Shift"])

    g_aperture = add_glare_branch(
        nt, glare_source, gin.outputs["04. Optical Aperture Kernel"],
        "Kernel", "Optical Aperture Kernel", f_glare, 500,
        threshold_socket=gin.outputs["Aperture Threshold"],
        strength_socket=gin.outputs["Aperture Strength"],
        size_socket=gin.outputs["Aperture Size"],
        tint_socket=gin.outputs["Aperture Tint"],
        kernel_color_socket=bokeh_img.outputs["Image"],
        smoothness_val=0.20,
    )

    # Stage 05: Anamorphic & Star Streaks
    g_streaks = add_glare_branch(
        nt, glare_source, gin.outputs["05. Anamorphic & Star Streaks"],
        "Streaks", "Anamorphic Streaks", f_glare, 100,
        threshold_socket=gin.outputs["Streaks Threshold"],
        strength_socket=gin.outputs["Streaks Strength"],
        tint_socket=gin.outputs["Streaks Tint"],
        smoothness_val=0.15,
        streaks_count_socket=gin.outputs["Streaks Count"],
        streaks_angle_socket=gin.outputs["Streaks Angle"],
        streaks_fade_socket=gin.outputs["Streaks Fade"],
        color_mod_socket=gin.outputs["Streaks Color Mod"],
        iterations=4,
    )

    # Stage 06: Upgraded Dual-Layer 35mm Film Halation (Inner Orange Core + Outer Deep Red Bounce)
    hal_inner_sz = add_math(nt, "MULTIPLY", val1=0.55, label="Inner Halation Size", frame=f_glare, loc=(-1040, -280))
    nt.links.new(gin.outputs["Halation Spread"], hal_inner_sz.inputs[0])

    gl_hal_inner = nt.nodes.new("CompositorNodeGlare")
    gl_hal_inner.label = "Halation Inner Core"
    gl_hal_inner.parent = f_glare
    gl_hal_inner.location = (-800, -260)
    gl_hal_inner.inputs["Type"].default_value = "Bloom"
    gl_hal_inner.inputs["Quality"].default_value = "High"
    gl_hal_inner.inputs["Clamp"].default_value = True
    gl_hal_inner.inputs["Maximum"].default_value = 15.0
    gl_hal_inner.inputs["Smoothness"].default_value = 0.20
    gl_hal_inner.inputs["Saturation"].default_value = 0.75
    nt.links.new(glare_source, gl_hal_inner.inputs["Image"])
    nt.links.new(gin.outputs["Halation Threshold"], gl_hal_inner.inputs["Threshold"])
    nt.links.new(gin.outputs["Halation Strength"], gl_hal_inner.inputs["Strength"])
    nt.links.new(hal_inner_sz.outputs[0], gl_hal_inner.inputs["Size"])
    nt.links.new(gin.outputs["Halation Color"], gl_hal_inner.inputs["Tint"])

    # Outer deep crimson emulsion scatter weighted toward Red highlights
    sep_hal = nt.nodes.new("CompositorNodeSeparateColor")
    sep_hal.parent = f_glare
    sep_hal.location = (-1320, -560)
    nt.links.new(glare_source, sep_hal.inputs["Image"])

    hal_w_r = add_math(nt, "MULTIPLY", val1=0.78, label="Red Scatter W", frame=f_glare, loc=(-1160, -520))
    nt.links.new(sep_hal.outputs["Red"], hal_w_r.inputs[0])
    hal_w_g = add_math(nt, "MULTIPLY", val1=0.22, label="Green Scatter W", frame=f_glare, loc=(-1160, -640))
    nt.links.new(sep_hal.outputs["Green"], hal_w_g.inputs[0])
    hal_energy = add_math(nt, "ADD", label="Emulsion Energy", frame=f_glare, loc=(-1000, -580))
    nt.links.new(hal_w_r.outputs[0], hal_energy.inputs[0])
    nt.links.new(hal_w_g.outputs[0], hal_energy.inputs[1])

    cmb_hal_red = nt.nodes.new("CompositorNodeCombineColor")
    cmb_hal_red.parent = f_glare
    cmb_hal_red.location = (-840, -580)
    nt.links.new(hal_energy.outputs[0], cmb_hal_red.inputs["Red"])
    cmb_hal_red.inputs["Green"].default_value = 0.0
    cmb_hal_red.inputs["Blue"].default_value = 0.0

    hal_outer_str = add_math(nt, "MULTIPLY", val1=0.70, label="Outer Hal Strength", frame=f_glare, loc=(-1000, -760))
    nt.links.new(gin.outputs["Halation Strength"], hal_outer_str.inputs[0])
    hal_outer_thr = add_math(nt, "MULTIPLY", val1=0.88, label="Outer Hal Thresh", frame=f_glare, loc=(-1000, -880))
    nt.links.new(gin.outputs["Halation Threshold"], hal_outer_thr.inputs[0])

    gl_hal_outer = nt.nodes.new("CompositorNodeGlare")
    gl_hal_outer.label = "Halation Outer Crimson"
    gl_hal_outer.parent = f_glare
    gl_hal_outer.location = (-660, -580)
    gl_hal_outer.inputs["Type"].default_value = "Bloom"
    gl_hal_outer.inputs["Quality"].default_value = "High"
    gl_hal_outer.inputs["Clamp"].default_value = True
    gl_hal_outer.inputs["Maximum"].default_value = 15.0
    gl_hal_outer.inputs["Smoothness"].default_value = 0.15
    gl_hal_outer.inputs["Tint"].default_value = (1.0, 0.06, 0.01, 1.0)
    nt.links.new(cmb_hal_red.outputs["Image"], gl_hal_outer.inputs["Image"])
    nt.links.new(hal_outer_thr.outputs[0], gl_hal_outer.inputs["Threshold"])
    nt.links.new(hal_outer_str.outputs[0], gl_hal_outer.inputs["Strength"])
    nt.links.new(gin.outputs["Halation Spread"], gl_hal_outer.inputs["Size"])

    hal_sum = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label="Sum Dual Halation", frame=f_glare, loc=(-460, -400))
    nt.links.new(gl_hal_inner.outputs["Glare"], get_socket(hal_sum, "A_Color"))
    nt.links.new(gl_hal_outer.outputs["Glare"], get_socket(hal_sum, "B_Color"))

    sw_hal = add_switch(nt, label="Enable Halation", frame=f_glare, loc=(-280, -400))
    sw_hal.inputs["Off"].default_value = (0.0, 0.0, 0.0, 0.0)
    nt.links.new(gin.outputs["06. 35mm Film Halation"], sw_hal.inputs["Switch"])
    nt.links.new(get_socket(hal_sum, "Result_Color", is_output=True), sw_hal.inputs["On"])
    g_halation = sw_hal.outputs["Image"]

    # Stage 07: Lens Ghosts + Highlight-Masked Procedural Lens Dirt
    gl_ghosts = nt.nodes.new("CompositorNodeGlare")
    gl_ghosts.label = "Lens Ghosts"
    gl_ghosts.parent = f_glare
    gl_ghosts.location = (-800, -1040)
    gl_ghosts.inputs["Type"].default_value = "Ghosts"
    gl_ghosts.inputs["Quality"].default_value = "High"
    gl_ghosts.inputs["Clamp"].default_value = True
    gl_ghosts.inputs["Maximum"].default_value = 12.0
    gl_ghosts.inputs["Smoothness"].default_value = 0.25
    gl_ghosts.inputs["Iterations"].default_value = 3
    nt.links.new(glare_source, gl_ghosts.inputs["Image"])
    nt.links.new(gin.outputs["Ghosts Threshold"], gl_ghosts.inputs["Threshold"])
    nt.links.new(gin.outputs["Ghosts Strength"], gl_ghosts.inputs["Strength"])
    nt.links.new(gin.outputs["Ghosts Color Mod"], gl_ghosts.inputs["Color Modulation"])

    # Highlight glow carrier for Lens Dirt
    dirt_light = nt.nodes.new("CompositorNodeGlare")
    dirt_light.label = "Dirt Light Mask"
    dirt_light.parent = f_glare
    dirt_light.location = (-1040, -1320)
    dirt_light.inputs["Type"].default_value = "Fog Glow"
    dirt_light.inputs["Quality"].default_value = "Medium"
    dirt_light.inputs["Threshold"].default_value = 0.85
    dirt_light.inputs["Size"].default_value = 0.65
    dirt_light.inputs["Strength"].default_value = 1.0
    nt.links.new(glare_source, dirt_light.inputs["Image"])

    dirt_sz_safe = add_math(nt, "MAXIMUM", val1=0.2, label="Safe Dirt Scale", frame=f_glare, loc=(-1460, -1520))
    nt.links.new(gin.outputs["Lens Dirt Scale"], dirt_sz_safe.inputs[0])
    dirt_v_scale = add_math(nt, "DIVIDE", val0=28.0, label="Voronoi Scale", frame=f_glare, loc=(-1280, -1500))
    nt.links.new(dirt_sz_safe.outputs[0], dirt_v_scale.inputs[1])
    dirt_n_scale = add_math(nt, "DIVIDE", val0=9.0, label="Smudge Scale", frame=f_glare, loc=(-1280, -1660))
    nt.links.new(dirt_sz_safe.outputs[0], dirt_n_scale.inputs[1])

    vor_dirt = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_dirt.feature = "F1"
    vor_dirt.voronoi_dimensions = "3D"
    vor_dirt.parent = f_glare
    vor_dirt.location = (-1080, -1520)
    nt.links.new(img_coords.outputs["Uniform"], vor_dirt.inputs["Vector"])
    nt.links.new(dirt_v_scale.outputs[0], vor_dirt.inputs["Scale"])

    bokeh_specks = add_map_range(nt, 0.0, 0.14, 1.0, 0.0, interp="SMOOTHERSTEP", clamp=True, label="Dust Bokehs", frame=f_glare, loc=(-900, -1520))
    nt.links.new(vor_dirt.outputs["Distance"], bokeh_specks.inputs[0])

    noise_smudge = nt.nodes.new("ShaderNodeTexNoise")
    noise_smudge.noise_dimensions = "3D"
    noise_smudge.inputs["Detail"].default_value = 3.0
    noise_smudge.inputs["Roughness"].default_value = 0.6
    noise_smudge.parent = f_glare
    noise_smudge.location = (-1080, -1720)
    nt.links.new(img_coords.outputs["Uniform"], noise_smudge.inputs["Vector"])
    nt.links.new(dirt_n_scale.outputs[0], noise_smudge.inputs["Scale"])

    dirt_smudge_mask = add_map_range(nt, 0.42, 0.72, 0.15, 1.0, interp="SMOOTHSTEP", clamp=True, label="Smudge Mask", frame=f_glare, loc=(-900, -1720))
    nt.links.new(noise_smudge.outputs["Factor"], dirt_smudge_mask.inputs[0])

    dirt_pattern = add_math(nt, "MULTIPLY", label="Dirt Pattern", frame=f_glare, loc=(-720, -1600))
    nt.links.new(bokeh_specks.outputs[0], dirt_pattern.inputs[0])
    nt.links.new(dirt_smudge_mask.outputs[0], dirt_pattern.inputs[1])

    dirt_str_scaled = add_math(nt, "MULTIPLY", val1=0.65, label="Dirt Amp", frame=f_glare, loc=(-720, -1760))
    nt.links.new(gin.outputs["Lens Dirt Strength"], dirt_str_scaled.inputs[0])

    dirt_final_fac = add_math(nt, "MULTIPLY", label="Dirt Weight", frame=f_glare, loc=(-560, -1660))
    nt.links.new(dirt_pattern.outputs[0], dirt_final_fac.inputs[0])
    nt.links.new(dirt_str_scaled.outputs[0], dirt_final_fac.inputs[1])

    dirt_lit = add_vmath(nt, "SCALE", label="Lit Lens Dirt", frame=f_glare, loc=(-400, -1400))
    nt.links.new(dirt_light.outputs["Glare"], dirt_lit.inputs[0])
    nt.links.new(dirt_final_fac.outputs[0], dirt_lit.inputs[3])

    ghosts_plus_dirt = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label="Ghosts + Dirt", frame=f_glare, loc=(-240, -1180))
    nt.links.new(gl_ghosts.outputs["Glare"], get_socket(ghosts_plus_dirt, "A_Color"))
    nt.links.new(dirt_lit.outputs["Vector"], get_socket(ghosts_plus_dirt, "B_Color"))

    sw_ghosts = add_switch(nt, label="Enable Ghosts & Dirt", frame=f_glare, loc=(-60, -1180))
    sw_ghosts.inputs["Off"].default_value = (0.0, 0.0, 0.0, 0.0)
    nt.links.new(gin.outputs["07. Lens Ghosts & Dirt"], sw_ghosts.inputs["Switch"])
    nt.links.new(get_socket(ghosts_plus_dirt, "Result_Color", is_output=True), sw_ghosts.inputs["On"])
    g_ghosts_dirt = sw_ghosts.outputs["Image"]

    # Sum all 6 parallel optical passes onto stage1_out
    glare_passes = [
        ("Add Dreamy", g_dreamy, 900),
        ("Add Bloom", g_bloom, 640),
        ("Add Aperture", g_aperture, 380),
        ("Add Streaks", g_streaks, 120),
        ("Add Halation", g_halation, -140),
        ("Add Ghosts/Dirt", g_ghosts_dirt, -400),
    ]
    cur_sig = stage1_out
    for idx, (lbl, g_sock, y_pos) in enumerate(glare_passes):
        add_n = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label=lbl, frame=f_glare, loc=(-120 + idx * 170, y_pos))
        nt.links.new(cur_sig, get_socket(add_n, "A_Color"))
        nt.links.new(g_sock, get_socket(add_n, "B_Color"))
        cur_sig = get_socket(add_n, "Result_Color", is_output=True)
    stage_glare_out = cur_sig

    # -----------------------------------------------------------------------
    # STAGE 08: Camera Lens Optics
    # -----------------------------------------------------------------------
    f08 = add_frame(nt, "08. Camera Lens Optics", (0.16, 0.25, 0.24))

    cmb_blur = nt.nodes.new("ShaderNodeCombineXYZ")
    cmb_blur.parent = f08
    cmb_blur.location = (980, -180)
    nt.links.new(gin.outputs["Lens Softness (px)"], cmb_blur.inputs["X"])
    nt.links.new(gin.outputs["Lens Softness (px)"], cmb_blur.inputs["Y"])

    blur_node = nt.nodes.new("CompositorNodeBlur")
    blur_node.parent = f08
    blur_node.location = (1160, 0)
    blur_node.inputs["Type"].default_value = "Gaussian"
    blur_node.inputs["Extend Bounds"].default_value = True
    nt.links.new(stage_glare_out, blur_node.inputs["Image"])
    nt.links.new(cmb_blur.outputs["Vector"], blur_node.inputs["Size"])

    lens_node = nt.nodes.new("CompositorNodeLensdist")
    lens_node.parent = f08
    lens_node.location = (1360, 0)
    lens_node.inputs["Type"].default_value = "Radial"
    lens_node.inputs["Fit"].default_value = True
    nt.links.new(blur_node.outputs["Image"], lens_node.inputs["Image"])
    nt.links.new(gin.outputs["Lens Distortion"], lens_node.inputs["Distortion"])
    nt.links.new(gin.outputs["Chromatic Aberration"], lens_node.inputs["Dispersion"])

    sw08 = add_switch(nt, label="Enable Lens Optics", frame=f08, loc=(1560, 0))
    nt.links.new(gin.outputs["08. Camera Lens Optics"], sw08.inputs["Switch"])
    nt.links.new(stage_glare_out, sw08.inputs["Off"])
    nt.links.new(lens_node.outputs["Image"], sw08.inputs["On"])
    stage8_out = sw08.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 09: Log-Space Film Color & Subtractive Density
    # -----------------------------------------------------------------------
    f09 = add_frame(nt, "09. Log-Space Film Color & Density", (0.26, 0.18, 0.24))

    to_agx_log = nt.nodes.new("CompositorNodeConvertColorSpace")
    to_agx_log.from_color_space = "Linear Rec.709"
    to_agx_log.to_color_space = "AgX Log"
    to_agx_log.parent = f09
    to_agx_log.location = (1760, 120)
    nt.links.new(stage8_out, to_agx_log.inputs["Image"])

    sw_log_in = add_switch(nt, label="Enter Log Space", frame=f09, loc=(1940, 120))
    nt.links.new(gin.outputs["Use AgX Log Space"], sw_log_in.inputs["Switch"])
    nt.links.new(stage8_out, sw_log_in.inputs["Off"])
    nt.links.new(to_agx_log.outputs["Image"], sw_log_in.inputs["On"])
    grade_in = sw_log_in.outputs["Image"]

    # Subtractive CMY Film Density: rich chroma darkens organically while grays stay untouched
    sep_den = nt.nodes.new("CompositorNodeSeparateColor")
    sep_den.parent = f09
    sep_den.location = (1940, -180)
    nt.links.new(grade_in, sep_den.inputs["Image"])

    max_rg = add_math(nt, "MAXIMUM", frame=f09, loc=(2100, -120))
    nt.links.new(sep_den.outputs["Red"], max_rg.inputs[0])
    nt.links.new(sep_den.outputs["Green"], max_rg.inputs[1])
    max_rgb = add_math(nt, "MAXIMUM", frame=f09, loc=(2240, -120))
    nt.links.new(max_rg.outputs[0], max_rgb.inputs[0])
    nt.links.new(sep_den.outputs["Blue"], max_rgb.inputs[1])

    min_rg = add_math(nt, "MINIMUM", frame=f09, loc=(2100, -280))
    nt.links.new(sep_den.outputs["Red"], min_rg.inputs[0])
    nt.links.new(sep_den.outputs["Green"], min_rg.inputs[1])
    min_rgb = add_math(nt, "MINIMUM", frame=f09, loc=(2240, -280))
    nt.links.new(min_rg.outputs[0], min_rgb.inputs[0])
    nt.links.new(sep_den.outputs["Blue"], min_rgb.inputs[1])

    chroma_val = add_math(nt, "SUBTRACT", use_clamp=True, label="Chroma", frame=f09, loc=(2400, -200))
    nt.links.new(max_rgb.outputs[0], chroma_val.inputs[0])
    nt.links.new(min_rgb.outputs[0], chroma_val.inputs[1])

    den_strength = add_math(nt, "MULTIPLY", val1=0.45, label="Density Gain", frame=f09, loc=(2400, -360))
    nt.links.new(gin.outputs["Film Density (Subtractive)"], den_strength.inputs[0])

    den_atten = add_math(nt, "MULTIPLY", use_clamp=True, label="Chroma Atten", frame=f09, loc=(2560, -280))
    nt.links.new(chroma_val.outputs[0], den_atten.inputs[0])
    nt.links.new(den_strength.outputs[0], den_atten.inputs[1])

    den_mult = add_math(nt, "SUBTRACT", val0=1.0, use_clamp=True, label="Density Scale", frame=f09, loc=(2720, -280))
    nt.links.new(den_atten.outputs[0], den_mult.inputs[1])

    den_applied = add_vmath(nt, "SCALE", label="Apply Subtractive Density", frame=f09, loc=(2240, 120))
    nt.links.new(grade_in, den_applied.inputs[0])
    nt.links.new(den_mult.outputs[0], den_applied.inputs[3])

    cb_lgg = nt.nodes.new("CompositorNodeColorBalance")
    cb_lgg.parent = f09
    cb_lgg.location = (2440, 120)
    cb_lgg.inputs["Type"].default_value = "Lift/Gamma/Gain"
    nt.links.new(den_applied.outputs["Vector"], cb_lgg.inputs["Image"])
    nt.links.new(gin.outputs["Split Tone Strength"], get_socket(cb_lgg, "Fac"))
    nt.links.new(gin.outputs["Shadows Tint"], get_socket(cb_lgg, "Color Lift"))
    nt.links.new(gin.outputs["Midtones Tint"], get_socket(cb_lgg, "Color Gamma"))
    nt.links.new(gin.outputs["Highlights Tint"], get_socket(cb_lgg, "Color Gain"))

    curve_node = nt.nodes.new("CompositorNodeCurveRGB")
    curve_node.parent = f09
    curve_node.location = (2660, 120)
    c_comb = curve_node.mapping.curves[3]
    c_comb.points.new(0.22, 0.185)
    c_comb.points.new(0.50, 0.505)
    c_comb.points.new(0.78, 0.815)
    curve_node.mapping.update()
    nt.links.new(cb_lgg.outputs["Image"], curve_node.inputs["Image"])
    nt.links.new(gin.outputs["Filmic Contrast"], curve_node.inputs["Factor"])

    luma_toe = nt.nodes.new("CompositorNodeRGBToBW")
    luma_toe.parent = f09
    luma_toe.location = (2840, -160)
    nt.links.new(curve_node.outputs["Image"], luma_toe.inputs["Image"])

    toe_mask = add_map_range(nt, 0.0, 0.34, 1.0, 0.0, interp="SMOOTHERSTEP", clamp=True, label="Shadow Toe Mask", frame=f09, loc=(2980, -160))
    nt.links.new(luma_toe.outputs["Val"], toe_mask.inputs[0])

    toe_scale = add_math(nt, "MULTIPLY", val1=0.028, label="Max Toe Lift", frame=f09, loc=(2980, -340))
    nt.links.new(gin.outputs["Shadow Lift (Matte Black)"], toe_scale.inputs[0])

    toe_amt = add_math(nt, "MULTIPLY", label="Toe Lift Amt", frame=f09, loc=(3140, -240))
    nt.links.new(toe_mask.outputs[0], toe_amt.inputs[0])
    nt.links.new(toe_scale.outputs[0], toe_amt.inputs[1])

    toe_rgb = nt.nodes.new("CompositorNodeCombineColor")
    toe_rgb.parent = f09
    toe_rgb.location = (3300, -240)
    nt.links.new(toe_amt.outputs[0], toe_rgb.inputs["Red"])
    nt.links.new(toe_amt.outputs[0], toe_rgb.inputs["Green"])
    nt.links.new(toe_amt.outputs[0], toe_rgb.inputs["Blue"])

    add_toe = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label="Apply Matte Toe", frame=f09, loc=(2880, 120))
    nt.links.new(curve_node.outputs["Image"], get_socket(add_toe, "A_Color"))
    nt.links.new(toe_rgb.outputs["Image"], get_socket(add_toe, "B_Color"))

    huesat = nt.nodes.new("CompositorNodeHueSat")
    huesat.parent = f09
    huesat.location = (3060, 120)
    huesat.inputs["Hue"].default_value = 0.5
    huesat.inputs["Value"].default_value = 1.0
    huesat.inputs["Factor"].default_value = 1.0
    nt.links.new(get_socket(add_toe, "Result_Color", is_output=True), huesat.inputs["Image"])
    nt.links.new(gin.outputs["Saturation"], huesat.inputs["Saturation"])

    gamma_node = nt.nodes.new("ShaderNodeGamma")
    gamma_node.parent = f09
    gamma_node.location = (3240, 120)
    nt.links.new(huesat.outputs["Image"], gamma_node.inputs["Color"])
    nt.links.new(gin.outputs["Gamma"], gamma_node.inputs["Gamma"])

    from_agx_log = nt.nodes.new("CompositorNodeConvertColorSpace")
    from_agx_log.from_color_space = "AgX Log"
    from_agx_log.to_color_space = "Linear Rec.709"
    from_agx_log.parent = f09
    from_agx_log.location = (3420, 220)
    nt.links.new(gamma_node.outputs["Color"], from_agx_log.inputs["Image"])

    sw_log_out = add_switch(nt, label="Exit Log Space", frame=f09, loc=(3580, 120))
    nt.links.new(gin.outputs["Use AgX Log Space"], sw_log_out.inputs["Switch"])
    nt.links.new(gamma_node.outputs["Color"], sw_log_out.inputs["Off"])
    nt.links.new(from_agx_log.outputs["Image"], sw_log_out.inputs["On"])

    sw09 = add_switch(nt, label="Enable Color Grade", frame=f09, loc=(3740, 120))
    nt.links.new(gin.outputs["09. Log Film Color & Density"], sw09.inputs["Switch"])
    nt.links.new(stage8_out, sw09.inputs["Off"])
    nt.links.new(sw_log_out.outputs["Image"], sw09.inputs["On"])
    stage9_out = sw09.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 10: Custom 3D LUT (.cube)
    # -----------------------------------------------------------------------
    f10 = add_frame(nt, "10. Custom 3D LUT (.cube)", (0.16, 0.24, 0.30))
    lut_node = nt.nodes.new("CompositorNodeGroup")
    lut_node.name = "CineFilm_LUT_Node"
    lut_node.label = "CineFilm 3D LUT (.cube)"
    lut_node.node_tree = lut_nt
    lut_node.parent = f10
    lut_node.location = (3400, -480)
    nt.links.new(stage9_out, lut_node.inputs["Image"])
    nt.links.new(gin.outputs["LUT Strength"], lut_node.inputs["LUT Strength"])
    nt.links.new(gin.outputs["LUT Size"], lut_node.inputs["LUT Size"])
    nt.links.new(gin.outputs["LUT Log Space (AgX Log)"], lut_node.inputs["LUT Log Space (AgX Log)"])

    sw10 = add_switch(nt, label="Enable 3D LUT", frame=f10, loc=(3640, -480))
    nt.links.new(gin.outputs["10. Custom 3D LUT (.cube)"], sw10.inputs["Switch"])
    nt.links.new(stage9_out, sw10.inputs["Off"])
    nt.links.new(lut_node.outputs["Image"], sw10.inputs["On"])
    stage10_out = sw10.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 11: Optical Vignette (Resolution & Aspect Independent)
    # -----------------------------------------------------------------------
    f11 = add_frame(nt, "11. Optical Vignette", (0.16, 0.16, 0.24))

    sub_center = add_vmath(nt, "SUBTRACT", v1=(0.5, 0.5, 0.0), label="Center Normalized", frame=f11, loc=(2200, -760))
    nt.links.new(img_coords.outputs["Normalized"], sub_center.inputs[0])

    ellip_coords = add_vmath(nt, "SCALE", scale=2.0, label="Elliptical [-1..1]", frame=f11, loc=(2380, -760))
    nt.links.new(sub_center.outputs["Vector"], ellip_coords.inputs[0])

    blend_round = add_mix_vec(nt, label="Elliptical/Circular", frame=f11, loc=(2560, -800))
    nt.links.new(gin.outputs["Vignette Roundness"], get_socket(blend_round, "Factor_Float"))
    nt.links.new(ellip_coords.outputs["Vector"], get_socket(blend_round, "A_Vector"))
    nt.links.new(img_coords.outputs["Uniform"], get_socket(blend_round, "B_Vector"))

    vig_len = add_vmath(nt, "LENGTH", label="Radial Dist", frame=f11, loc=(2740, -800))
    nt.links.new(get_socket(blend_round, "Result_Vector", is_output=True), vig_len.inputs[0])

    vig_outer = add_math(nt, "ADD", label="Outer Radius", frame=f11, loc=(2740, -980))
    nt.links.new(gin.outputs["Vignette Radius"], vig_outer.inputs[0])
    nt.links.new(gin.outputs["Vignette Softness"], vig_outer.inputs[1])

    vig_falloff = add_map_range(nt, 0.5, 1.4, 0.0, 1.0, interp="SMOOTHERSTEP", clamp=True, label="Vignette Falloff", frame=f11, loc=(2920, -840))
    nt.links.new(vig_len.outputs["Value"], vig_falloff.inputs[0])
    nt.links.new(gin.outputs["Vignette Radius"], vig_falloff.inputs[1])
    nt.links.new(vig_outer.outputs[0], vig_falloff.inputs[2])

    vig_fac = add_math(nt, "MULTIPLY", use_clamp=True, label="Vignette Factor", frame=f11, loc=(3100, -840))
    nt.links.new(vig_falloff.outputs[0], vig_fac.inputs[0])
    nt.links.new(gin.outputs["Vignette Strength"], vig_fac.inputs[1])

    vig_mix = add_mix_rgba(nt, "MIX", clamp_result=False, clamp_factor=True, label="Apply Vignette", frame=f11, loc=(3280, -760))
    nt.links.new(vig_fac.outputs[0], get_socket(vig_mix, "Factor_Float"))
    nt.links.new(stage10_out, get_socket(vig_mix, "A_Color"))
    nt.links.new(gin.outputs["Vignette Color"], get_socket(vig_mix, "B_Color"))

    sw11 = add_switch(nt, label="Enable Vignette", frame=f11, loc=(3480, -760))
    nt.links.new(gin.outputs["11. Optical Vignette"], sw11.inputs["Switch"])
    nt.links.new(stage10_out, sw11.inputs["Off"])
    nt.links.new(get_socket(vig_mix, "Result_Color", is_output=True), sw11.inputs["On"])
    stage11_out = sw11.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 12: Multi-Scale 35mm Film Grain, Gate Weave & Film Breath (SceneTime!)
    # -----------------------------------------------------------------------
    f12 = add_frame(nt, "12. 35mm Grain & Gate Motion (Native SceneTime)", (0.24, 0.22, 0.16))

    grain_sz_safe = add_math(nt, "MAXIMUM", val1=0.15, label="Safe Grain Size", frame=f12, loc=(1800, -1240))
    nt.links.new(gin.outputs["Grain Size"], grain_sz_safe.inputs[0])

    grain_fine_scale = add_math(nt, "DIVIDE", val0=320.0, label="Fine Scale", frame=f12, loc=(1980, -1180))
    nt.links.new(grain_sz_safe.outputs[0], grain_fine_scale.inputs[1])
    grain_clump_scale = add_math(nt, "DIVIDE", val0=115.0, label="Clump Scale", frame=f12, loc=(1980, -1340))
    nt.links.new(grain_sz_safe.outputs[0], grain_clump_scale.inputs[1])

    # Native SceneTime animation (ZERO Python drivers -> never blocked!)
    frame_step = add_math(nt, "MULTIPLY", val1=0.371, label="Frame * 0.371", frame=f12, loc=(1800, -1520))
    nt.links.new(scene_time.outputs["Frame"], frame_step.inputs[0])

    anim_mul = add_math(nt, "MULTIPLY", label="Animate Toggle", frame=f12, loc=(1980, -1520))
    nt.links.new(frame_step.outputs[0], anim_mul.inputs[0])
    nt.links.new(gin.outputs["Animate Grain"], anim_mul.inputs[1])

    w_seed = add_math(nt, "ADD", label="Grain W Seed", frame=f12, loc=(2160, -1520))
    nt.links.new(anim_mul.outputs[0], w_seed.inputs[0])
    nt.links.new(gin.outputs["Grain Seed"], w_seed.inputs[1])

    w_clump = add_math(nt, "ADD", val1=17.31, label="Clump W Offset", frame=f12, loc=(2160, -1680))
    nt.links.new(w_seed.outputs[0], w_clump.inputs[0])

    noise_fine = nt.nodes.new("ShaderNodeTexNoise")
    noise_fine.parent = f12
    noise_fine.location = (2340, -1220)
    noise_fine.noise_dimensions = "4D"
    noise_fine.noise_type = "FBM"
    noise_fine.inputs["Detail"].default_value = 2.0
    noise_fine.inputs["Roughness"].default_value = 0.65
    nt.links.new(img_coords.outputs["Uniform"], noise_fine.inputs["Vector"])
    nt.links.new(w_seed.outputs[0], noise_fine.inputs["W"])
    nt.links.new(grain_fine_scale.outputs[0], noise_fine.inputs["Scale"])

    noise_clump = nt.nodes.new("ShaderNodeTexNoise")
    noise_clump.parent = f12
    noise_clump.location = (2340, -1480)
    noise_clump.noise_dimensions = "4D"
    noise_clump.noise_type = "FBM"
    noise_clump.inputs["Detail"].default_value = 1.5
    noise_clump.inputs["Roughness"].default_value = 0.55
    nt.links.new(img_coords.outputs["Uniform"], noise_clump.inputs["Vector"])
    nt.links.new(w_clump.outputs[0], noise_clump.inputs["W"])
    nt.links.new(grain_clump_scale.outputs[0], noise_clump.inputs["Scale"])

    # Combine fine (72%) + coarse clump (28%) for Mono & RGB
    mono_blend = add_math(nt, "ADD", frame=f12, loc=(2560, -1180))
    m_f = add_math(nt, "MULTIPLY", val1=0.72, frame=f12, loc=(2460, -1120))
    nt.links.new(noise_fine.outputs["Factor"], m_f.inputs[0])
    m_c = add_math(nt, "MULTIPLY", val1=0.28, frame=f12, loc=(2460, -1240))
    nt.links.new(noise_clump.outputs["Factor"], m_c.inputs[0])
    nt.links.new(m_f.outputs[0], mono_blend.inputs[0])
    nt.links.new(m_c.outputs[0], mono_blend.inputs[1])

    mono_rgb = nt.nodes.new("CompositorNodeCombineColor")
    mono_rgb.parent = f12
    mono_rgb.location = (2740, -1180)
    nt.links.new(mono_blend.outputs[0], mono_rgb.inputs["Red"])
    nt.links.new(mono_blend.outputs[0], mono_rgb.inputs["Green"])
    nt.links.new(mono_blend.outputs[0], mono_rgb.inputs["Blue"])

    rgb_blend = add_mix_rgba(nt, "MIX", clamp_result=False, factor=0.28, label="RGB Clump Mix", frame=f12, loc=(2560, -1460))
    nt.links.new(noise_fine.outputs["Color"], get_socket(rgb_blend, "A_Color"))
    nt.links.new(noise_clump.outputs["Color"], get_socket(rgb_blend, "B_Color"))

    grain_chroma_mix = add_mix_rgba(nt, "MIX", clamp_result=False, label="Mono vs RGB Grain", frame=f12, loc=(2920, -1260))
    nt.links.new(gin.outputs["Grain Color (Mono/RGB)"], get_socket(grain_chroma_mix, "Factor_Float"))
    nt.links.new(mono_rgb.outputs["Image"], get_socket(grain_chroma_mix, "A_Color"))
    nt.links.new(get_socket(rgb_blend, "Result_Color", is_output=True), get_socket(grain_chroma_mix, "B_Color"))

    grain_sub = add_vmath(nt, "SUBTRACT", v1=(0.5, 0.5, 0.5), label="Center Grain", frame=f12, loc=(3100, -1260))
    nt.links.new(get_socket(grain_chroma_mix, "Result_Color", is_output=True), grain_sub.inputs[0])
    grain_centered = add_vmath(nt, "SCALE", scale=2.0, label="Range [-1..1]", frame=f12, loc=(3260, -1260))
    nt.links.new(grain_sub.outputs["Vector"], grain_centered.inputs[0])

    luma_gr = nt.nodes.new("CompositorNodeRGBToBW")
    luma_gr.parent = f12
    luma_gr.location = (2740, -1620)
    nt.links.new(stage11_out, luma_gr.inputs["Image"])

    env_sh = add_map_range(nt, 0.0, 0.08, 0.45, 1.0, interp="SMOOTHSTEP", clamp=True, label="Shadow Env", frame=f12, loc=(2920, -1580))
    nt.links.new(luma_gr.outputs["Val"], env_sh.inputs[0])
    env_hi = add_map_range(nt, 0.65, 2.0, 1.0, 0.15, interp="SMOOTHSTEP", clamp=True, label="Highlight Env", frame=f12, loc=(2920, -1740))
    nt.links.new(luma_gr.outputs["Val"], env_hi.inputs[0])

    luma_env = add_math(nt, "MULTIPLY", label="Luma Grain Mask", frame=f12, loc=(3100, -1640))
    nt.links.new(env_sh.outputs[0], luma_env.inputs[0])
    nt.links.new(env_hi.outputs[0], luma_env.inputs[1])

    gr_str = add_math(nt, "MULTIPLY", val1=0.18, label="Grain Scale 0.18", frame=f12, loc=(3100, -1480))
    nt.links.new(gin.outputs["Grain Strength"], gr_str.inputs[0])
    gr_amp = add_math(nt, "MULTIPLY", label="Final Grain Amp", frame=f12, loc=(3260, -1540))
    nt.links.new(gr_str.outputs[0], gr_amp.inputs[0])
    nt.links.new(luma_env.outputs[0], gr_amp.inputs[1])

    grain_delta = add_vmath(nt, "SCALE", label="Grain Delta", frame=f12, loc=(3420, -1320))
    nt.links.new(grain_centered.outputs["Vector"], grain_delta.inputs[0])
    nt.links.new(gr_amp.outputs[0], grain_delta.inputs[3])

    grain_mult_vec = add_vmath(nt, "ADD", v1=(1.0, 1.0, 1.0), label="1 + Grain", frame=f12, loc=(3580, -1320))
    nt.links.new(grain_delta.outputs["Vector"], grain_mult_vec.inputs[0])

    grain_mult = add_mix_rgba(nt, "MULTIPLY", clamp_result=False, factor=1.0, label="Multiply Grain", frame=f12, loc=(3420, -1040))
    nt.links.new(stage11_out, get_socket(grain_mult, "A_Color"))
    nt.links.new(grain_mult_vec.outputs["Vector"], get_socket(grain_mult, "B_Color"))

    shadow_grain = add_vmath(nt, "SCALE", scale=0.025, label="Shadow Floor", frame=f12, loc=(3580, -1500))
    nt.links.new(grain_delta.outputs["Vector"], shadow_grain.inputs[0])

    grain_add = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label="Add Shadow Grain", frame=f12, loc=(3580, -1040))
    nt.links.new(get_socket(grain_mult, "Result_Color", is_output=True), get_socket(grain_add, "A_Color"))
    nt.links.new(shadow_grain.outputs["Vector"], get_socket(grain_add, "B_Color"))

    clamp_neg = add_vmath(nt, "MAXIMUM", v1=(0.0, 0.0, 0.0), label="Clamp Negative", frame=f12, loc=(3740, -1040))
    nt.links.new(get_socket(grain_add, "Result_Color", is_output=True), clamp_neg.inputs[0])

    # Film Breath (subtle per-frame luminance flutter)
    breath_w = add_math(nt, "MULTIPLY", val1=0.31, label="Breath W", frame=f12, loc=(3100, -1920))
    nt.links.new(scene_time.outputs["Frame"], breath_w.inputs[0])
    n_breath = nt.nodes.new("ShaderNodeTexNoise")
    n_breath.noise_dimensions = "1D"
    n_breath.inputs["Scale"].default_value = 1.0
    n_breath.inputs["Detail"].default_value = 2.0
    n_breath.parent = f12
    n_breath.location = (3260, -1920)
    nt.links.new(breath_w.outputs[0], n_breath.inputs["W"])

    breath_delta = add_map_range(nt, 0.25, 0.75, -0.035, 0.035, clamp=True, label="Breath Range", frame=f12, loc=(3420, -1920))
    nt.links.new(n_breath.outputs["Factor"], breath_delta.inputs[0])
    breath_scaled = add_math(nt, "MULTIPLY", label="Breath Scaled", frame=f12, loc=(3580, -1920))
    nt.links.new(breath_delta.outputs[0], breath_scaled.inputs[0])
    nt.links.new(gin.outputs["Film Breath (Flicker)"], breath_scaled.inputs[1])
    breath_fac = add_math(nt, "ADD", val0=1.0, label="Breath Mult", frame=f12, loc=(3740, -1920))
    nt.links.new(breath_scaled.outputs[0], breath_fac.inputs[1])

    breath_apply = add_vmath(nt, "SCALE", label="Apply Film Breath", frame=f12, loc=(3900, -1040))
    nt.links.new(clamp_neg.outputs["Vector"], breath_apply.inputs[0])
    nt.links.new(breath_fac.outputs[0], breath_apply.inputs[3])

    # Gate Weave (micro frame X/Y/Angle jitter, cleanly bypassed when Gate Weave == 0)
    gw_w_x = add_math(nt, "MULTIPLY", val1=0.23, frame=f12, loc=(2920, -2140))
    nt.links.new(scene_time.outputs["Frame"], gw_w_x.inputs[0])
    gw_w_y = add_math(nt, "ADD", val1=37.1, frame=f12, loc=(3080, -2280))
    nt.links.new(gw_w_x.outputs[0], gw_w_y.inputs[0])
    gw_w_a = add_math(nt, "ADD", val1=71.7, frame=f12, loc=(3080, -2420))
    nt.links.new(gw_w_x.outputs[0], gw_w_a.inputs[0])

    def _weave_axis(w_sock, amp, y_loc):
        nn = nt.nodes.new("ShaderNodeTexNoise")
        nn.noise_dimensions = "1D"
        nn.inputs["Scale"].default_value = 1.0
        nn.inputs["Detail"].default_value = 2.0
        nn.parent = f12
        nn.location = (3260, y_loc)
        nt.links.new(w_sock, nn.inputs["W"])
        mr = add_map_range(nt, 0.25, 0.75, -amp, amp, clamp=True, frame=f12, loc=(3420, y_loc))
        nt.links.new(nn.outputs["Factor"], mr.inputs[0])
        sc = add_math(nt, "MULTIPLY", frame=f12, loc=(3580, y_loc))
        nt.links.new(mr.outputs[0], sc.inputs[0])
        nt.links.new(gin.outputs["Gate Weave"], sc.inputs[1])
        return sc.outputs[0]

    gw_x = _weave_axis(gw_w_x.outputs[0], 2.2, -2140)
    gw_y = _weave_axis(gw_w_y.outputs[0], 1.8, -2300)
    gw_a = _weave_axis(gw_w_a.outputs[0], 0.0022, -2460)

    tr_weave = nt.nodes.new("CompositorNodeTransform")
    tr_weave.parent = f12
    tr_weave.location = (3900, -1340)
    tr_weave.inputs["Interpolation"].default_value = "Bicubic"
    tr_weave.inputs["Extension X"].default_value = "Extend"
    tr_weave.inputs["Extension Y"].default_value = "Extend"
    nt.links.new(breath_apply.outputs["Vector"], tr_weave.inputs["Image"])
    nt.links.new(gw_x, tr_weave.inputs["X"])
    nt.links.new(gw_y, tr_weave.inputs["Y"])
    nt.links.new(gw_a, tr_weave.inputs["Angle"])

    gw_on = add_math(nt, "GREATER_THAN", val1=0.0005, label="Weave Active?", frame=f12, loc=(3740, -2140))
    nt.links.new(gin.outputs["Gate Weave"], gw_on.inputs[0])

    sw_weave = add_switch(nt, label="Gate Weave Bypass", frame=f12, loc=(4080, -1120))
    nt.links.new(gw_on.outputs[0], sw_weave.inputs["Switch"])
    nt.links.new(breath_apply.outputs["Vector"], sw_weave.inputs["Off"])
    nt.links.new(tr_weave.outputs["Image"], sw_weave.inputs["On"])

    sw12 = add_switch(nt, label="Enable Grain & Motion", frame=f12, loc=(4260, -1040))
    nt.links.new(gin.outputs["12. 35mm Grain & Gate Motion"], sw12.inputs["Switch"])
    nt.links.new(stage11_out, sw12.inputs["Off"])
    nt.links.new(sw_weave.outputs["Image"], sw12.inputs["On"])
    stage12_out = sw12.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 13: Micro Sharpen & Cinema Letterbox
    # -----------------------------------------------------------------------
    f13 = add_frame(nt, "13. Micro Sharpen & Cinema Letterbox", (0.20, 0.26, 0.18))

    sharp_scale = add_math(nt, "MULTIPLY", val1=0.35, label="Sharpen Scale", frame=f13, loc=(3600, 520))
    nt.links.new(gin.outputs["Micro Sharpen"], sharp_scale.inputs[0])

    sharp_node = nt.nodes.new("CompositorNodeFilter")
    sharp_node.parent = f13
    sharp_node.location = (3760, 520)
    sharp_node.inputs["Type"].default_value = "Diamond Sharpen"
    nt.links.new(stage12_out, sharp_node.inputs["Image"])
    nt.links.new(sharp_scale.outputs[0], sharp_node.inputs["Factor"])

    # Cinema Letterbox: 0.0=Off, 0.45~1.85:1, 0.85~2.39:1
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_uv.parent = f13
    sep_uv.location = (3400, 820)
    nt.links.new(img_coords.outputs["Normalized"], sep_uv.inputs["Vector"])

    one_m_y = add_math(nt, "SUBTRACT", val0=1.0, frame=f13, loc=(3560, 740))
    nt.links.new(sep_uv.outputs["Y"], one_m_y.inputs[1])
    edge_y = add_math(nt, "MINIMUM", label="Edge Dist Y", frame=f13, loc=(3720, 800))
    nt.links.new(sep_uv.outputs["Y"], edge_y.inputs[0])
    nt.links.new(one_m_y.outputs[0], edge_y.inputs[1])

    bar_h = add_math(nt, "MULTIPLY", val1=0.135, label="Bar Height", frame=f13, loc=(3560, 960))
    nt.links.new(gin.outputs["Cinema Letterbox"], bar_h.inputs[0])
    bar_lo = add_math(nt, "SUBTRACT", val1=0.0015, frame=f13, loc=(3720, 940))
    nt.links.new(bar_h.outputs[0], bar_lo.inputs[0])
    bar_hi = add_math(nt, "ADD", val1=0.0015, frame=f13, loc=(3720, 1080))
    nt.links.new(bar_h.outputs[0], bar_hi.inputs[0])

    lb_mask = add_map_range(nt, 0.0, 0.01, 0.0, 1.0, interp="LINEAR", clamp=True, label="Letterbox Mask", frame=f13, loc=(3880, 880))
    nt.links.new(edge_y.outputs[0], lb_mask.inputs[0])
    nt.links.new(bar_lo.outputs[0], lb_mask.inputs[1])
    nt.links.new(bar_hi.outputs[0], lb_mask.inputs[2])

    lb_applied = add_vmath(nt, "SCALE", label="Apply Letterbox", frame=f13, loc=(4040, 700))
    nt.links.new(sharp_node.outputs["Image"], lb_applied.inputs[0])
    nt.links.new(lb_mask.outputs[0], lb_applied.inputs[3])

    lb_on = add_math(nt, "GREATER_THAN", val1=0.001, frame=f13, loc=(3880, 1080))
    nt.links.new(gin.outputs["Cinema Letterbox"], lb_on.inputs[0])

    sw13_lb = add_switch(nt, label="Letterbox Enable", frame=f13, loc=(4180, 560))
    nt.links.new(lb_on.outputs[0], sw13_lb.inputs["Switch"])
    nt.links.new(sharp_node.outputs["Image"], sw13_lb.inputs["Off"])
    nt.links.new(lb_applied.outputs["Vector"], sw13_lb.inputs["On"])
    stage13_out = sw13_lb.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 14: Master Mix, Split-Screen Wipe, False Color & Alpha Preservation
    # -----------------------------------------------------------------------
    f14 = add_frame(nt, "14. Master Mix, Wipe & False Color", (0.26, 0.22, 0.16))

    master_mix = add_mix_rgba(nt, "MIX", clamp_result=False, clamp_factor=True, label="Master A/B Mix", frame=f14, loc=(4080, 260))
    nt.links.new(gin.outputs["Master Mix (Before/After)"], get_socket(master_mix, "Factor_Float"))
    nt.links.new(gin.outputs["Image"], get_socket(master_mix, "A_Color"))
    nt.links.new(stage13_out, get_socket(master_mix, "B_Color"))
    graded_mixed = get_socket(master_mix, "Result_Color", is_output=True)

    # Interactive Split-Screen Wipe (CompositorNodeSplit)
    wipe_pos = nt.nodes.new("ShaderNodeCombineXYZ")
    wipe_pos.parent = f14
    wipe_pos.location = (3920, -40)
    wipe_pos.inputs["Y"].default_value = 0.5
    nt.links.new(gin.outputs["Wipe Position"], wipe_pos.inputs["X"])

    split_node = nt.nodes.new("CompositorNodeSplit")
    split_node.parent = f14
    split_node.location = (4120, -40)
    nt.links.new(wipe_pos.outputs["Vector"], split_node.inputs["Position"])
    nt.links.new(gin.outputs["Wipe Angle"], split_node.inputs["Rotation"])
    nt.links.new(gin.outputs["Image"], get_socket(split_node, "Image"))
    nt.links.new(graded_mixed, get_socket(split_node, "Image_001"))

    sw_wipe = add_switch(nt, label="Split Wipe Switch", frame=f14, loc=(4300, 140))
    nt.links.new(gin.outputs["Split Wipe Enable"], sw_wipe.inputs["Switch"])
    nt.links.new(graded_mixed, sw_wipe.inputs["Off"])
    nt.links.new(split_node.outputs["Image"], sw_wipe.inputs["On"])
    pre_fc_out = sw_wipe.outputs["Image"]

    # ARRI-Style False Color Exposure Monitor
    fc_log = nt.nodes.new("CompositorNodeConvertColorSpace")
    fc_log.from_color_space = "Linear Rec.709"
    fc_log.to_color_space = "AgX Log"
    fc_log.parent = f14
    fc_log.location = (4000, -320)
    nt.links.new(pre_fc_out, fc_log.inputs["Image"])

    fc_luma = nt.nodes.new("CompositorNodeRGBToBW")
    fc_luma.parent = f14
    fc_luma.location = (4160, -320)
    nt.links.new(fc_log.outputs["Image"], fc_luma.inputs["Image"])

    fc_ramp = nt.nodes.new("ShaderNodeValToRGB")
    fc_ramp.label = "ARRI False Color Scale"
    fc_ramp.parent = f14
    fc_ramp.location = (4260, -320)
    cr = fc_ramp.color_ramp
    cr.interpolation = "LINEAR"
    cr.elements[0].position = 0.05
    cr.elements[0].color = (0.28, 0.00, 0.55, 1.0)
    cr.elements[1].position = 0.93
    cr.elements[1].color = (1.00, 0.02, 0.02, 1.0)
    stops = [
        (0.18, (0.01, 0.14, 0.90, 1.0)),
        (0.31, (0.00, 0.58, 0.68, 1.0)),
        (0.45, (0.40, 0.40, 0.40, 1.0)),
        (0.55, (0.10, 0.72, 0.20, 1.0)),
        (0.66, (0.98, 0.36, 0.58, 1.0)),
        (0.80, (0.98, 0.80, 0.04, 1.0)),
    ]
    for pos, col in stops:
        el = cr.elements.new(pos)
        el.color = col
    nt.links.new(fc_luma.outputs["Val"], fc_ramp.inputs["Fac"])

    fc_to_lin = nt.nodes.new("CompositorNodeConvertColorSpace")
    fc_to_lin.from_color_space = "sRGB"
    fc_to_lin.to_color_space = "Linear Rec.709"
    fc_to_lin.parent = f14
    fc_to_lin.location = (4420, -320)
    nt.links.new(fc_ramp.outputs["Color"], fc_to_lin.inputs["Image"])

    sw_fc = add_switch(nt, label="False Color Switch", frame=f14, loc=(4560, 100))
    nt.links.new(gin.outputs["False Color Check"], sw_fc.inputs["Switch"])
    nt.links.new(pre_fc_out, sw_fc.inputs["Off"])
    nt.links.new(fc_to_lin.outputs["Image"], sw_fc.inputs["On"])

    sep_alpha = nt.nodes.new("CompositorNodeSeparateColor")
    sep_alpha.parent = f14
    sep_alpha.location = (4480, 340)
    nt.links.new(gin.outputs["Image"], sep_alpha.inputs["Image"])

    set_alpha = nt.nodes.new("CompositorNodeSetAlpha")
    set_alpha.parent = f14
    set_alpha.location = (4640, 200)
    set_alpha.inputs["Type"].default_value = "Replace Alpha"
    nt.links.new(sw_fc.outputs["Image"], set_alpha.inputs["Image"])
    nt.links.new(sep_alpha.outputs["Alpha"], set_alpha.inputs["Alpha"])

    gout.location = (4840, 200)
    nt.links.new(set_alpha.outputs["Image"], gout.inputs["Image"])

    return nt


# ---------------------------------------------------------------------------
# Scene Attachment, Performance Mode, Color Management & Image Loader
# ---------------------------------------------------------------------------

def get_scene_comp_tree(scene):
    if hasattr(scene, "compositor_effects"):
        eff = scene.compositor_effects.get(EFFECT_NAME)
        if eff and eff.node_group:
            return eff.node_group
        active = scene.compositor_effects.active
        if active and active.node_group:
            return active.node_group
    if hasattr(scene, "compositing_node_group") and scene.compositing_node_group:
        return scene.compositing_node_group
    return None


def attach_comp_tree_to_scene(scene, comp_tree):
    scene.render.use_compositing = True
    if bpy.app.background and hasattr(scene.render, "compositor_device"):
        scene.render.compositor_device = "CPU"

    if hasattr(scene, "compositor_effects"):
        eff = scene.compositor_effects.get(EFFECT_NAME)
        if eff is None:
            eff = scene.compositor_effects.new(EFFECT_NAME)
        eff.node_group = comp_tree
        eff.enable_for_render = True
        eff.enable_for_preview = True
        eff.show_expanded = True
        scene.compositor_effects.active = eff
    else:
        scene.use_nodes = True
        scene.compositing_node_group = comp_tree


def find_master_group_node(scene):
    comp_tree = get_scene_comp_tree(scene)
    if not comp_tree:
        return None
    for node in comp_tree.nodes:
        if node.bl_idname == "CompositorNodeGroup" and node.node_tree and node.node_tree.name == MASTER_GROUP_NAME:
            return node
    return None


def set_performance_mode(scene, mode="FINAL"):
    """Switch all Glare nodes in CineFilm_Realism_Master between Low (DRAFT) and High (FINAL) quality."""
    master_nt = bpy.data.node_groups.get(MASTER_GROUP_NAME)
    if master_nt is None:
        return 0
    target_q = "Low" if mode == "DRAFT" else "High"
    changed = 0
    for node in master_nt.nodes:
        if node.bl_idname == "CompositorNodeGlare" and "Quality" in node.inputs:
            node.inputs["Quality"].default_value = target_q
            changed += 1
    if hasattr(scene, "cinefilm_perf_mode"):
        scene.cinefilm_perf_mode = mode
    return changed


def set_color_management_mode(scene, mode="AGX"):
    vs = scene.view_settings
    vs.exposure = 0.0
    if mode in ("IMAGE_LDR", "STANDARD"):
        vs.view_transform = "Standard"
        vs.look = "None"
    elif mode == "ACES2":
        try:
            vs.view_transform = "ACES 2.0"
        except Exception:
            vs.view_transform = "AgX"
        vs.look = "None"
    elif mode == "PBR_NEUTRAL":
        try:
            vs.view_transform = "Khronos PBR Neutral"
        except Exception:
            vs.view_transform = "Standard"
        vs.look = "None"
    else:
        # Default 3D_HDR / AGX
        vs.view_transform = "AgX"
        try:
            vs.look = "AgX - Medium High Contrast"
        except Exception:
            vs.look = "AgX - Base Contrast"


def _insert_into_existing_tree(scene, master_nt):
    """Non-destructively insert CineFilm_Realism_Master right before NodeGroupOutput."""
    comp_tree = get_scene_comp_tree(scene)
    if comp_tree is None:
        return None

    existing_master = find_master_group_node(scene)
    if existing_master is not None:
        existing_master.node_tree = master_nt
        return comp_tree

    out_node = None
    for n in comp_tree.nodes:
        if n.bl_idname == "NodeGroupOutput":
            out_node = n
            break
    if out_node is None:
        return None

    in_sock = out_node.inputs.get("Image")
    upstream_sock = in_sock.links[0].from_socket if (in_sock and in_sock.is_linked) else None

    master_node = comp_tree.nodes.new("CompositorNodeGroup")
    master_node.name = "CineFilm_Realism_Master"
    master_node.label = "CineFilm Realism Master (v2.0)"
    master_node.node_tree = master_nt
    master_node.width = 340
    master_node.use_custom_color = True
    master_node.color = (0.24, 0.20, 0.14)
    master_node.location = (out_node.location.x - 380, out_node.location.y)

    if upstream_sock is not None:
        for lk in list(in_sock.links):
            comp_tree.links.remove(lk)
        comp_tree.links.new(upstream_sock, master_node.inputs["Image"])
    comp_tree.links.new(master_node.outputs["Image"], out_node.inputs["Image"])

    for n in comp_tree.nodes:
        if n.bl_idname == "CompositorNodeViewer" and n.inputs.get("Image"):
            comp_tree.links.new(master_node.outputs["Image"], n.inputs["Image"])

    return comp_tree


def setup_cinefilm_compositor(
    scene=None,
    preset="kodak_cinema",
    apply_color_management=True,
    rebuild=True,
    insert_mode=False,
):
    from . import presets

    if bpy.app.version < (5, 0, 0):
        raise RuntimeError(f"CineFilm Realism Compositor membutuhkan Blender 5.0+, versi saat ini: {bpy.app.version_string}")
    if scene is None:
        scene = bpy.context.scene

    master_nt = build_master_group(rebuild=rebuild)

    comp_tree = None
    if insert_mode:
        comp_tree = _insert_into_existing_tree(scene, master_nt)

    if comp_tree is None:
        comp_tree = bpy.data.node_groups.get(COMP_TREE_NAME)
        if comp_tree is None:
            comp_tree = bpy.data.node_groups.new(COMP_TREE_NAME, "CompositorNodeTree")
        else:
            comp_tree.nodes.clear()
            comp_tree.interface.clear()

        comp_tree.use_fake_user = True
        comp_tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

        rl = comp_tree.nodes.new("CompositorNodeRLayers")
        rl.label = "3D Scene Render"
        rl.location = (-620, 140)

        ext_img = comp_tree.nodes.new("CompositorNodeImage")
        ext_img.name = "External_Image"
        ext_img.label = "External Image (PNG/JPG/EXR)"
        ext_img.location = (-620, -180)

        src_sw = comp_tree.nodes.new("CompositorNodeSwitch")
        src_sw.name = "Input_Source_Switch"
        src_sw.label = "Use External Image (Off=3D / On=Image)"
        src_sw.inputs["Switch"].default_value = False
        src_sw.location = (-300, 40)

        master_node = comp_tree.nodes.new("CompositorNodeGroup")
        master_node.name = "CineFilm_Realism_Master"
        master_node.label = "CineFilm Realism Master (v2.0)"
        master_node.node_tree = master_nt
        master_node.width = 340
        master_node.use_custom_color = True
        master_node.color = (0.24, 0.20, 0.14)
        master_node.location = (40, 120)

        viewer = comp_tree.nodes.new("CompositorNodeViewer")
        viewer.location = (540, -100)

        out_node = comp_tree.nodes.new("NodeGroupOutput")
        out_node.location = (540, 120)

        comp_tree.links.new(rl.outputs["Image"], src_sw.inputs["Off"])
        comp_tree.links.new(ext_img.outputs["Image"], src_sw.inputs["On"])
        comp_tree.links.new(src_sw.outputs["Image"], master_node.inputs["Image"])
        comp_tree.links.new(master_node.outputs["Image"], out_node.inputs["Image"])
        comp_tree.links.new(master_node.outputs["Image"], viewer.inputs["Image"])

        attach_comp_tree_to_scene(scene, comp_tree)

    if preset:
        presets.apply_preset(scene, preset)

    if apply_color_management:
        set_color_management_mode(scene, "AGX")

    if bpy.context and bpy.context.window_manager:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type == "NODE_EDITOR":
                    for space in area.spaces:
                        if space.type == "NODE_EDITOR" and space.tree_type == "CompositorNodeTree":
                            space.show_backdrop = True

    return comp_tree


def load_external_image_into_compositor(scene, filepath, match_resolution=True, auto_color_management=True):
    comp_tree = get_scene_comp_tree(scene)
    if comp_tree is None or find_master_group_node(scene) is None:
        comp_tree = setup_cinefilm_compositor(scene, apply_color_management=False)

    img = bpy.data.images.load(filepath, check_existing=True)
    ext_node = comp_tree.nodes.get("External_Image")
    src_sw = comp_tree.nodes.get("Input_Source_Switch")

    if ext_node is None or src_sw is None:
        # If tree was built via insert_mode without External_Image, rebuild standard wrapper
        comp_tree = setup_cinefilm_compositor(scene, apply_color_management=False)
        ext_node = comp_tree.nodes.get("External_Image")
        src_sw = comp_tree.nodes.get("Input_Source_Switch")

    ext_node.image = img
    src_sw.inputs["Switch"].default_value = True

    if match_resolution and img.size[0] > 0 and img.size[1] > 0:
        scene.render.resolution_x = img.size[0]
        scene.render.resolution_y = img.size[1]
        scene.render.resolution_percentage = 100

    is_hdr_file = os.path.splitext(filepath)[1].lower() in (".exr", ".hdr")
    gnode = find_master_group_node(scene)
    if gnode and "LDR Image Mode (PNG/JPG)" in gnode.inputs:
        gnode.inputs["LDR Image Mode (PNG/JPG)"].default_value = not is_hdr_file

    if auto_color_management:
        set_color_management_mode(scene, "AGX" if is_hdr_file else "IMAGE_LDR")

    return img
