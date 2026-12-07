bl_info = {
    "name": "CineFilm Realism Compositor",
    "author": "Antigravity Studio",
    "version": (1, 1, 0),
    "blender": (5, 0, 0),
    "location": "3D Viewport / Compositor / Image Editor > N-Panel > CineFilm",
    "description": (
        "Full-control cinematic film look compositor for Blender 5.x+: "
        "Exposure & White Balance, Pro-Mist Dreamy Glow, Bloom, Anamorphic/Star Streaks, "
        "35mm Halation, Lens Ghosts, Lens Optics, Film Color Grade, Vignette, Animated 35mm Grain, and 6 Presets."
    ),
    "category": "Compositing",
}

import math
import os
import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import Operator, Panel

MASTER_GROUP_NAME = "CineFilm_Realism_Master"
COMP_TREE_NAME = "CineFilm_Compositor"
EFFECT_NAME = "CineFilm Compositor"

# ---------------------------------------------------------------------------
# Curated Cinema Presets (every preset sets ALL sockets cleanly)
# ---------------------------------------------------------------------------

PRESET_ITEMS = [
    ("kodak_cinema", "Kodak 2383 Warm Cinema", "Seimbang ala film layar lebar: hangat natural, grain halus, halation tipis"),
    ("dreamy_gold", "Dreamy Golden Commercial", "Mewah & dreamy (Pro-Mist + Bloom emas + 4-point star streaks)"),
    ("moody_teal_orange", "Moody Teal & Orange", "Shadow biru-teal dalam, highlight hangat, anamorphic streak lebar"),
    ("anamorphic_glow", "Anamorphic Night & Glow", "Streak horizontal anamorphic kuat, lens ghost, dan halation malam"),
    ("clean_photoreal", "Clean Photoreal Studio", "Realis optik kamera bersih tanpa mengubah warna asli brand/produk"),
    ("soft_pastel_dream", "Soft Pastel Film Dream", "Lembut berembun, hitam matte halus, nuansa film analog pastel"),
]

PRESETS = {
    "kodak_cinema": {
        # 01. Exposure & White Balance
        "01. Exposure & White Balance": True,
        "Exposure": 0.0,
        "Warmth (-Cool / +Warm)": 0.06,
        "Tint (-Green / +Magenta)": 0.0,
        # 02. Dreamy Glow (Pro-Mist)
        "02. Dreamy Glow (Pro-Mist)": True,
        "Dreamy Strength": 0.22,
        "Dreamy Threshold": 0.85,
        "Dreamy Size": 0.72,
        "Dreamy Softness": 0.35,
        "Dreamy Tint": (1.0, 0.96, 0.90, 1.0),
        # 03. Highlight Bloom
        "03. Highlight Bloom": True,
        "Bloom Strength": 0.18,
        "Bloom Threshold": 1.20,
        "Bloom Size": 0.42,
        "Bloom Tint": (1.0, 0.97, 0.92, 1.0),
        # 04. Anamorphic & Star Streaks
        "04. Anamorphic & Star Streaks": True,
        "Streaks Strength": 0.16,
        "Streaks Threshold": 1.35,
        "Streaks Count": 2,
        "Streaks Angle": 0.0,
        "Streaks Fade": 0.88,
        "Streaks Color Mod": 0.25,
        "Streaks Tint": (0.92, 0.96, 1.0, 1.0),
        # 05. 35mm Film Halation
        "05. 35mm Film Halation": True,
        "Halation Strength": 0.14,
        "Halation Threshold": 1.05,
        "Halation Spread": 0.24,
        "Halation Color": (1.0, 0.16, 0.04, 1.0),
        # 06. Lens Ghosts
        "06. Lens Ghosts": False,
        "Ghosts Strength": 0.08,
        "Ghosts Threshold": 1.80,
        "Ghosts Color Mod": 0.35,
        # 07. Camera Lens Optics
        "07. Camera Lens Optics": True,
        "Lens Softness (px)": 0.35,
        "Lens Distortion": -0.008,
        "Chromatic Aberration": 0.005,
        # 08. Film Color Grade
        "08. Film Color Grade": True,
        "Split Tone Strength": 0.55,
        "Shadows Tint": (0.955, 0.985, 1.0, 1.0),
        "Midtones Tint": (1.0, 0.992, 0.978, 1.0),
        "Highlights Tint": (1.0, 0.980, 0.940, 1.0),
        "Filmic Contrast": 0.30,
        "Shadow Lift (Matte Black)": 0.14,
        "Saturation": 1.06,
        "Gamma": 1.0,
        # 09. Optical Vignette
        "09. Optical Vignette": True,
        "Vignette Strength": 0.34,
        "Vignette Radius": 0.58,
        "Vignette Softness": 0.85,
        "Vignette Roundness": 0.35,
        "Vignette Color": (0.0, 0.0, 0.0, 1.0),
        # 10. 35mm Film Grain
        "10. 35mm Film Grain": True,
        "Grain Strength": 0.22,
        "Grain Size": 1.0,
        "Grain Color (Mono/RGB)": 0.25,
        "Animate Grain": True,
        "Grain Seed": 1.0,
        # 11. Micro Sharpen & Master
        "Micro Sharpen": 0.12,
        "Master Mix (Before/After)": 1.0,
    },
    "dreamy_gold": {
        "01. Exposure & White Balance": True,
        "Exposure": 0.05,
        "Warmth (-Cool / +Warm)": 0.14,
        "Tint (-Green / +Magenta)": 0.02,
        "02. Dreamy Glow (Pro-Mist)": True,
        "Dreamy Strength": 0.38,
        "Dreamy Threshold": 0.65,
        "Dreamy Size": 0.82,
        "Dreamy Softness": 0.48,
        "Dreamy Tint": (1.0, 0.94, 0.84, 1.0),
        "03. Highlight Bloom": True,
        "Bloom Strength": 0.32,
        "Bloom Threshold": 0.95,
        "Bloom Size": 0.52,
        "Bloom Tint": (1.0, 0.92, 0.78, 1.0),
        "04. Anamorphic & Star Streaks": True,
        "Streaks Strength": 0.26,
        "Streaks Threshold": 1.15,
        "Streaks Count": 4,
        "Streaks Angle": math.radians(22.5),
        "Streaks Fade": 0.89,
        "Streaks Color Mod": 0.30,
        "Streaks Tint": (1.0, 0.93, 0.80, 1.0),
        "05. 35mm Film Halation": True,
        "Halation Strength": 0.18,
        "Halation Threshold": 1.00,
        "Halation Spread": 0.28,
        "Halation Color": (1.0, 0.22, 0.06, 1.0),
        "06. Lens Ghosts": True,
        "Ghosts Strength": 0.10,
        "Ghosts Threshold": 1.65,
        "Ghosts Color Mod": 0.40,
        "07. Camera Lens Optics": True,
        "Lens Softness (px)": 0.45,
        "Lens Distortion": -0.005,
        "Chromatic Aberration": 0.004,
        "08. Film Color Grade": True,
        "Split Tone Strength": 0.50,
        "Shadows Tint": (0.975, 0.978, 1.0, 1.0),
        "Midtones Tint": (1.0, 0.992, 0.968, 1.0),
        "Highlights Tint": (1.0, 0.975, 0.915, 1.0),
        "Filmic Contrast": 0.24,
        "Shadow Lift (Matte Black)": 0.18,
        "Saturation": 1.08,
        "Gamma": 1.02,
        "09. Optical Vignette": True,
        "Vignette Strength": 0.30,
        "Vignette Radius": 0.62,
        "Vignette Softness": 0.90,
        "Vignette Roundness": 0.40,
        "Vignette Color": (0.015, 0.008, 0.0, 1.0),
        "10. 35mm Film Grain": True,
        "Grain Strength": 0.16,
        "Grain Size": 0.90,
        "Grain Color (Mono/RGB)": 0.20,
        "Animate Grain": True,
        "Grain Seed": 1.0,
        "Micro Sharpen": 0.10,
        "Master Mix (Before/After)": 1.0,
    },
    "moody_teal_orange": {
        "01. Exposure & White Balance": True,
        "Exposure": -0.05,
        "Warmth (-Cool / +Warm)": 0.02,
        "Tint (-Green / +Magenta)": -0.04,
        "02. Dreamy Glow (Pro-Mist)": True,
        "Dreamy Strength": 0.18,
        "Dreamy Threshold": 0.95,
        "Dreamy Size": 0.68,
        "Dreamy Softness": 0.30,
        "Dreamy Tint": (0.96, 0.98, 1.0, 1.0),
        "03. Highlight Bloom": True,
        "Bloom Strength": 0.22,
        "Bloom Threshold": 1.10,
        "Bloom Size": 0.40,
        "Bloom Tint": (1.0, 0.93, 0.85, 1.0),
        "04. Anamorphic & Star Streaks": True,
        "Streaks Strength": 0.28,
        "Streaks Threshold": 1.25,
        "Streaks Count": 2,
        "Streaks Angle": 0.0,
        "Streaks Fade": 0.91,
        "Streaks Color Mod": 0.35,
        "Streaks Tint": (0.72, 0.90, 1.0, 1.0),
        "05. 35mm Film Halation": True,
        "Halation Strength": 0.22,
        "Halation Threshold": 0.95,
        "Halation Spread": 0.26,
        "Halation Color": (1.0, 0.14, 0.03, 1.0),
        "06. Lens Ghosts": False,
        "Ghosts Strength": 0.08,
        "Ghosts Threshold": 1.80,
        "Ghosts Color Mod": 0.35,
        "07. Camera Lens Optics": True,
        "Lens Softness (px)": 0.30,
        "Lens Distortion": -0.012,
        "Chromatic Aberration": 0.008,
        "08. Film Color Grade": True,
        "Split Tone Strength": 0.78,
        "Shadows Tint": (0.915, 0.985, 1.0, 1.0),
        "Midtones Tint": (0.985, 0.992, 0.990, 1.0),
        "Highlights Tint": (1.0, 0.955, 0.895, 1.0),
        "Filmic Contrast": 0.42,
        "Shadow Lift (Matte Black)": 0.10,
        "Saturation": 1.08,
        "Gamma": 0.98,
        "09. Optical Vignette": True,
        "Vignette Strength": 0.44,
        "Vignette Radius": 0.52,
        "Vignette Softness": 0.82,
        "Vignette Roundness": 0.25,
        "Vignette Color": (0.0, 0.012, 0.018, 1.0),
        "10. 35mm Film Grain": True,
        "Grain Strength": 0.26,
        "Grain Size": 1.05,
        "Grain Color (Mono/RGB)": 0.30,
        "Animate Grain": True,
        "Grain Seed": 1.0,
        "Micro Sharpen": 0.16,
        "Master Mix (Before/After)": 1.0,
    },
    "anamorphic_glow": {
        "01. Exposure & White Balance": True,
        "Exposure": 0.0,
        "Warmth (-Cool / +Warm)": -0.04,
        "Tint (-Green / +Magenta)": 0.02,
        "02. Dreamy Glow (Pro-Mist)": True,
        "Dreamy Strength": 0.30,
        "Dreamy Threshold": 0.75,
        "Dreamy Size": 0.78,
        "Dreamy Softness": 0.42,
        "Dreamy Tint": (0.94, 0.97, 1.0, 1.0),
        "03. Highlight Bloom": True,
        "Bloom Strength": 0.26,
        "Bloom Threshold": 1.00,
        "Bloom Size": 0.48,
        "Bloom Tint": (0.92, 0.96, 1.0, 1.0),
        "04. Anamorphic & Star Streaks": True,
        "Streaks Strength": 0.42,
        "Streaks Threshold": 1.05,
        "Streaks Count": 2,
        "Streaks Angle": 0.0,
        "Streaks Fade": 0.93,
        "Streaks Color Mod": 0.40,
        "Streaks Tint": (0.68, 0.88, 1.0, 1.0),
        "05. 35mm Film Halation": True,
        "Halation Strength": 0.24,
        "Halation Threshold": 0.95,
        "Halation Spread": 0.30,
        "Halation Color": (1.0, 0.15, 0.04, 1.0),
        "06. Lens Ghosts": True,
        "Ghosts Strength": 0.18,
        "Ghosts Threshold": 1.45,
        "Ghosts Color Mod": 0.45,
        "07. Camera Lens Optics": True,
        "Lens Softness (px)": 0.35,
        "Lens Distortion": -0.015,
        "Chromatic Aberration": 0.009,
        "08. Film Color Grade": True,
        "Split Tone Strength": 0.62,
        "Shadows Tint": (0.935, 0.975, 1.0, 1.0),
        "Midtones Tint": (0.992, 0.995, 1.0, 1.0),
        "Highlights Tint": (1.0, 0.975, 0.945, 1.0),
        "Filmic Contrast": 0.35,
        "Shadow Lift (Matte Black)": 0.12,
        "Saturation": 1.05,
        "Gamma": 0.99,
        "09. Optical Vignette": True,
        "Vignette Strength": 0.42,
        "Vignette Radius": 0.54,
        "Vignette Softness": 0.85,
        "Vignette Roundness": 0.20,
        "Vignette Color": (0.0, 0.005, 0.015, 1.0),
        "10. 35mm Film Grain": True,
        "Grain Strength": 0.24,
        "Grain Size": 1.0,
        "Grain Color (Mono/RGB)": 0.28,
        "Animate Grain": True,
        "Grain Seed": 1.0,
        "Micro Sharpen": 0.14,
        "Master Mix (Before/After)": 1.0,
    },
    "clean_photoreal": {
        "01. Exposure & White Balance": True,
        "Exposure": 0.0,
        "Warmth (-Cool / +Warm)": 0.0,
        "Tint (-Green / +Magenta)": 0.0,
        "02. Dreamy Glow (Pro-Mist)": True,
        "Dreamy Strength": 0.10,
        "Dreamy Threshold": 1.15,
        "Dreamy Size": 0.60,
        "Dreamy Softness": 0.28,
        "Dreamy Tint": (1.0, 1.0, 1.0, 1.0),
        "03. Highlight Bloom": True,
        "Bloom Strength": 0.12,
        "Bloom Threshold": 1.35,
        "Bloom Size": 0.35,
        "Bloom Tint": (1.0, 0.99, 0.98, 1.0),
        "04. Anamorphic & Star Streaks": False,
        "Streaks Strength": 0.08,
        "Streaks Threshold": 1.80,
        "Streaks Count": 2,
        "Streaks Angle": 0.0,
        "Streaks Fade": 0.86,
        "Streaks Color Mod": 0.20,
        "Streaks Tint": (1.0, 1.0, 1.0, 1.0),
        "05. 35mm Film Halation": False,
        "Halation Strength": 0.06,
        "Halation Threshold": 1.40,
        "Halation Spread": 0.20,
        "Halation Color": (1.0, 0.18, 0.05, 1.0),
        "06. Lens Ghosts": False,
        "Ghosts Strength": 0.05,
        "Ghosts Threshold": 2.00,
        "Ghosts Color Mod": 0.30,
        "07. Camera Lens Optics": True,
        "Lens Softness (px)": 0.20,
        "Lens Distortion": -0.004,
        "Chromatic Aberration": 0.003,
        "08. Film Color Grade": True,
        "Split Tone Strength": 0.20,
        "Shadows Tint": (0.988, 0.995, 1.0, 1.0),
        "Midtones Tint": (1.0, 1.0, 1.0, 1.0),
        "Highlights Tint": (1.0, 0.996, 0.988, 1.0),
        "Filmic Contrast": 0.18,
        "Shadow Lift (Matte Black)": 0.04,
        "Saturation": 1.02,
        "Gamma": 1.0,
        "09. Optical Vignette": True,
        "Vignette Strength": 0.22,
        "Vignette Radius": 0.65,
        "Vignette Softness": 0.90,
        "Vignette Roundness": 0.45,
        "Vignette Color": (0.0, 0.0, 0.0, 1.0),
        "10. 35mm Film Grain": True,
        "Grain Strength": 0.10,
        "Grain Size": 0.85,
        "Grain Color (Mono/RGB)": 0.15,
        "Animate Grain": True,
        "Grain Seed": 1.0,
        "Micro Sharpen": 0.14,
        "Master Mix (Before/After)": 1.0,
    },
    "soft_pastel_dream": {
        "01. Exposure & White Balance": True,
        "Exposure": 0.08,
        "Warmth (-Cool / +Warm)": 0.10,
        "Tint (-Green / +Magenta)": 0.05,
        "02. Dreamy Glow (Pro-Mist)": True,
        "Dreamy Strength": 0.42,
        "Dreamy Threshold": 0.55,
        "Dreamy Size": 0.85,
        "Dreamy Softness": 0.55,
        "Dreamy Tint": (1.0, 0.95, 0.92, 1.0),
        "03. Highlight Bloom": True,
        "Bloom Strength": 0.28,
        "Bloom Threshold": 0.90,
        "Bloom Size": 0.55,
        "Bloom Tint": (1.0, 0.95, 0.90, 1.0),
        "04. Anamorphic & Star Streaks": True,
        "Streaks Strength": 0.16,
        "Streaks Threshold": 1.25,
        "Streaks Count": 4,
        "Streaks Angle": math.radians(45.0),
        "Streaks Fade": 0.87,
        "Streaks Color Mod": 0.25,
        "Streaks Tint": (1.0, 0.95, 0.92, 1.0),
        "05. 35mm Film Halation": True,
        "Halation Strength": 0.14,
        "Halation Threshold": 1.00,
        "Halation Spread": 0.26,
        "Halation Color": (1.0, 0.24, 0.10, 1.0),
        "06. Lens Ghosts": False,
        "Ghosts Strength": 0.06,
        "Ghosts Threshold": 1.80,
        "Ghosts Color Mod": 0.30,
        "07. Camera Lens Optics": True,
        "Lens Softness (px)": 0.65,
        "Lens Distortion": -0.005,
        "Chromatic Aberration": 0.004,
        "08. Film Color Grade": True,
        "Split Tone Strength": 0.45,
        "Shadows Tint": (0.980, 0.975, 1.0, 1.0),
        "Midtones Tint": (1.0, 0.992, 0.985, 1.0),
        "Highlights Tint": (1.0, 0.982, 0.955, 1.0),
        "Filmic Contrast": 0.16,
        "Shadow Lift (Matte Black)": 0.28,
        "Saturation": 0.96,
        "Gamma": 1.03,
        "09. Optical Vignette": True,
        "Vignette Strength": 0.28,
        "Vignette Radius": 0.62,
        "Vignette Softness": 0.95,
        "Vignette Roundness": 0.45,
        "Vignette Color": (0.02, 0.015, 0.02, 1.0),
        "10. 35mm Film Grain": True,
        "Grain Strength": 0.18,
        "Grain Size": 0.95,
        "Grain Color (Mono/RGB)": 0.22,
        "Animate Grain": True,
        "Grain Seed": 1.0,
        "Micro Sharpen": 0.06,
        "Master Mix (Before/After)": 1.0,
    },
}

# ---------------------------------------------------------------------------
# Low-level Node & Interface Helpers (Verified on Blender 5.3.0)
# ---------------------------------------------------------------------------

def get_socket(node, ident_or_name, is_output=False):
    sockets = node.outputs if is_output else node.inputs
    for s in sockets:
        if s.identifier == ident_or_name:
            return s
    for s in sockets:
        if s.name == ident_or_name:
            return s
    avail = [f"{s.name}({s.identifier})" for s in sockets]
    raise KeyError(f"Socket '{ident_or_name}' not found on {node.name} ({node.bl_idname}). Available: {avail}")


def add_frame(nt, label, color=(0.18, 0.18, 0.22)):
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
    node.clamp_factor = clamp_factor
    node.clamp_result = clamp_result
    get_socket(node, "Factor_Float").default_value = factor
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_mix_vec(nt, factor=0.5, label="", frame=None, loc=(0, 0)):
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "VECTOR"
    node.clamp_factor = True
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
    if len(node.inputs) > 1:
        node.inputs[1].default_value = v1
    if len(node.inputs) > 3:
        node.inputs[3].default_value = scale
    if label:
        node.label = label
    if frame is not None:
        node.parent = frame
    node.location = loc
    return node


def add_map_range(nt, from_min, from_max, to_min, to_max, interp="LINEAR", clamp=True, label="", frame=None, loc=(0, 0)):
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
    iterations=3,
):
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.label = label
    glare.parent = frame
    glare.location = (-800, y_offset)
    glare.inputs["Type"].default_value = glare_type
    glare.inputs["Quality"].default_value = "High"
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

    sw = add_switch(nt, label=f"Enable {label}", frame=frame, loc=(-520, y_offset))
    sw.inputs["Off"].default_value = (0.0, 0.0, 0.0, 0.0)
    nt.links.new(toggle_socket, sw.inputs["Switch"])
    nt.links.new(glare.outputs["Glare"], sw.inputs["On"])
    return sw.outputs["Image"]


# ---------------------------------------------------------------------------
# Master Reusable Node Group Builder
# ---------------------------------------------------------------------------

def build_master_group(rebuild=True):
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

    # Top-level Image In/Out
    nt.interface.new_socket(name="Image", in_out="INPUT", socket_type="NodeSocketColor")
    nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    # -----------------------------------------------------------------------
    # Define 11 Organized Panels & Inputs
    # CRITICAL: Panel toggle socket name MUST match panel name for clean lookup
    # -----------------------------------------------------------------------
    p01 = nt.interface.new_panel("01. Exposure & White Balance", default_closed=False)
    add_socket(nt, "01. Exposure & White Balance", "NodeSocketBool", True, parent=p01, is_toggle=True)
    add_socket(nt, "LDR Image Mode (PNG/JPG)", "NodeSocketBool", False, parent=p01, description="Nyalakan saat pakai gambar PNG/JPG agar Bloom, Streaks & Halation tetap menyala indah")
    add_socket(nt, "Exposure", "NodeSocketFloat", 0.0, -4.0, 4.0, parent=p01, description="Stop pencahayaan sebelum efek optik")
    add_socket(nt, "Warmth (-Cool / +Warm)", "NodeSocketFloat", 0.06, -1.0, 1.0, "FACTOR", parent=p01, description="Geser kiri untuk sejuk/biru, kanan untuk hangat/emas")
    add_socket(nt, "Tint (-Green / +Magenta)", "NodeSocketFloat", 0.0, -1.0, 1.0, "FACTOR", parent=p01, description="Koreksi hijau vs magenta")

    p02 = nt.interface.new_panel("02. Dreamy Glow (Pro-Mist)", default_closed=False)
    add_socket(nt, "02. Dreamy Glow (Pro-Mist)", "NodeSocketBool", True, parent=p02, is_toggle=True)
    add_socket(nt, "Dreamy Strength", "NodeSocketFloat", 0.22, 0.0, 2.0, parent=p02, description="Pendaran lembut ala filter kamera Black Pro-Mist")
    add_socket(nt, "Dreamy Threshold", "NodeSocketFloat", 0.85, 0.0, 10.0, parent=p02)
    add_socket(nt, "Dreamy Size", "NodeSocketFloat", 0.72, 0.0, 1.0, "FACTOR", parent=p02)
    add_socket(nt, "Dreamy Softness", "NodeSocketFloat", 0.35, 0.0, 1.0, "FACTOR", parent=p02)
    add_socket(nt, "Dreamy Tint", "NodeSocketColor", (1.0, 0.96, 0.90, 1.0), parent=p02)

    p03 = nt.interface.new_panel("03. Highlight Bloom", default_closed=True)
    add_socket(nt, "03. Highlight Bloom", "NodeSocketBool", True, parent=p03, is_toggle=True)
    add_socket(nt, "Bloom Strength", "NodeSocketFloat", 0.18, 0.0, 2.0, parent=p03)
    add_socket(nt, "Bloom Threshold", "NodeSocketFloat", 1.20, 0.0, 15.0, parent=p03)
    add_socket(nt, "Bloom Size", "NodeSocketFloat", 0.42, 0.0, 1.0, "FACTOR", parent=p03)
    add_socket(nt, "Bloom Tint", "NodeSocketColor", (1.0, 0.97, 0.92, 1.0), parent=p03)

    p04 = nt.interface.new_panel("04. Anamorphic & Star Streaks", default_closed=True)
    add_socket(nt, "04. Anamorphic & Star Streaks", "NodeSocketBool", True, parent=p04, is_toggle=True)
    add_socket(nt, "Streaks Strength", "NodeSocketFloat", 0.16, 0.0, 2.0, parent=p04)
    add_socket(nt, "Streaks Threshold", "NodeSocketFloat", 1.35, 0.0, 15.0, parent=p04)
    add_socket(nt, "Streaks Count", "NodeSocketInt", 2, 2, 16, parent=p04, description="2 = garis anamorphic bioskop, 4-8 = bintang")
    add_socket(nt, "Streaks Angle", "NodeSocketFloat", 0.0, -math.pi, math.pi, "ANGLE", parent=p04)
    add_socket(nt, "Streaks Fade", "NodeSocketFloat", 0.88, 0.75, 0.99, "FACTOR", parent=p04)
    add_socket(nt, "Streaks Color Mod", "NodeSocketFloat", 0.25, 0.0, 1.0, "FACTOR", parent=p04)
    add_socket(nt, "Streaks Tint", "NodeSocketColor", (0.92, 0.96, 1.0, 1.0), parent=p04)

    p05 = nt.interface.new_panel("05. 35mm Film Halation", default_closed=True)
    add_socket(nt, "05. 35mm Film Halation", "NodeSocketBool", True, parent=p05, is_toggle=True)
    add_socket(nt, "Halation Strength", "NodeSocketFloat", 0.14, 0.0, 2.0, parent=p05, description="Aura merah-oranye khas roll film 35mm di tepi highlight")
    add_socket(nt, "Halation Threshold", "NodeSocketFloat", 1.05, 0.0, 15.0, parent=p05)
    add_socket(nt, "Halation Spread", "NodeSocketFloat", 0.24, 0.0, 1.0, "FACTOR", parent=p05)
    add_socket(nt, "Halation Color", "NodeSocketColor", (1.0, 0.16, 0.04, 1.0), parent=p05)

    p06 = nt.interface.new_panel("06. Lens Ghosts", default_closed=True)
    add_socket(nt, "06. Lens Ghosts", "NodeSocketBool", False, parent=p06, is_toggle=True)
    add_socket(nt, "Ghosts Strength", "NodeSocketFloat", 0.08, 0.0, 1.5, parent=p06)
    add_socket(nt, "Ghosts Threshold", "NodeSocketFloat", 1.80, 0.0, 15.0, parent=p06)
    add_socket(nt, "Ghosts Color Mod", "NodeSocketFloat", 0.35, 0.0, 1.0, "FACTOR", parent=p06)

    p07 = nt.interface.new_panel("07. Camera Lens Optics", default_closed=True)
    add_socket(nt, "07. Camera Lens Optics", "NodeSocketBool", True, parent=p07, is_toggle=True)
    add_socket(nt, "Lens Softness (px)", "NodeSocketFloat", 0.35, 0.0, 8.0, parent=p07, description="Kelembutan optik lensa (0 = tajam murni)")
    add_socket(nt, "Lens Distortion", "NodeSocketFloat", -0.008, -0.15, 0.15, parent=p07)
    add_socket(nt, "Chromatic Aberration", "NodeSocketFloat", 0.005, 0.0, 0.10, parent=p07, description="Geseran tipis RGB di pinggir frame seperti lensa asli")

    p08 = nt.interface.new_panel("08. Film Color Grade", default_closed=False)
    add_socket(nt, "08. Film Color Grade", "NodeSocketBool", True, parent=p08, is_toggle=True)
    add_socket(nt, "Split Tone Strength", "NodeSocketFloat", 0.55, 0.0, 1.0, "FACTOR", parent=p08)
    add_socket(nt, "Shadows Tint", "NodeSocketColor", (0.955, 0.985, 1.0, 1.0), parent=p08)
    add_socket(nt, "Midtones Tint", "NodeSocketColor", (1.0, 0.992, 0.978, 1.0), parent=p08)
    add_socket(nt, "Highlights Tint", "NodeSocketColor", (1.0, 0.980, 0.940, 1.0), parent=p08)
    add_socket(nt, "Filmic Contrast", "NodeSocketFloat", 0.30, 0.0, 1.0, "FACTOR", parent=p08, description="Kurva S halus ala cetak film bioskop")
    add_socket(nt, "Shadow Lift (Matte Black)", "NodeSocketFloat", 0.14, 0.0, 1.0, "FACTOR", parent=p08, description="Angkat hitam pekat jadi matte film tanpa memudarkan warna terang")
    add_socket(nt, "Saturation", "NodeSocketFloat", 1.06, 0.0, 2.0, parent=p08)
    add_socket(nt, "Gamma", "NodeSocketFloat", 1.0, 0.5, 1.8, parent=p08)

    p09 = nt.interface.new_panel("09. Optical Vignette", default_closed=False)
    add_socket(nt, "09. Optical Vignette", "NodeSocketBool", True, parent=p09, is_toggle=True)
    add_socket(nt, "Vignette Strength", "NodeSocketFloat", 0.34, 0.0, 1.0, "FACTOR", parent=p09)
    add_socket(nt, "Vignette Radius", "NodeSocketFloat", 0.58, 0.05, 1.4, parent=p09)
    add_socket(nt, "Vignette Softness", "NodeSocketFloat", 0.85, 0.10, 2.5, parent=p09)
    add_socket(nt, "Vignette Roundness", "NodeSocketFloat", 0.35, 0.0, 1.0, "FACTOR", parent=p09, description="0 = ikut rasio layar, 1 = bulat sempurna")
    add_socket(nt, "Vignette Color", "NodeSocketColor", (0.0, 0.0, 0.0, 1.0), parent=p09)

    p10 = nt.interface.new_panel("10. 35mm Film Grain", default_closed=True)
    add_socket(nt, "10. 35mm Film Grain", "NodeSocketBool", True, parent=p10, is_toggle=True)
    add_socket(nt, "Grain Strength", "NodeSocketFloat", 0.22, 0.0, 1.5, parent=p10)
    add_socket(nt, "Grain Size", "NodeSocketFloat", 1.0, 0.25, 4.0, parent=p10)
    add_socket(nt, "Grain Color (Mono/RGB)", "NodeSocketFloat", 0.25, 0.0, 1.0, "FACTOR", parent=p10, description="0 = grain hitam-putih, 1 = grain warna film")
    add_socket(nt, "Animate Grain", "NodeSocketBool", True, parent=p10, description="Grain bergerak acak setiap frame saat render video")
    add_socket(nt, "Grain Seed", "NodeSocketFloat", 1.0, 0.0, 1000.0, parent=p10)

    p11 = nt.interface.new_panel("11. Micro Sharpen & Master", default_closed=False)
    add_socket(nt, "Micro Sharpen", "NodeSocketFloat", 0.12, 0.0, 1.0, "FACTOR", parent=p11, description="Ketajaman mikro halus agar detail tetap renyah")
    add_socket(nt, "Master Mix (Before/After)", "NodeSocketFloat", 1.0, 0.0, 1.0, "FACTOR", parent=p11, description="0 = gambar asli mentah, 1 = efek film penuh")

    # -----------------------------------------------------------------------
    # Group Input & Output Nodes
    # -----------------------------------------------------------------------
    gin = nt.nodes.new("NodeGroupInput")
    gin.location = (-2300, 0)

    gout = nt.nodes.new("NodeGroupOutput")
    gout.location = (2750, 0)

    # -----------------------------------------------------------------------
    # STAGE 01: Exposure & White Balance
    # -----------------------------------------------------------------------
    f01 = add_frame(nt, "01. Exposure & White Balance", (0.18, 0.22, 0.28))

    exp_node = nt.nodes.new("CompositorNodeExposure")
    exp_node.parent = f01
    exp_node.location = (-1950, 100)
    nt.links.new(gin.outputs["Image"], exp_node.inputs["Image"])
    nt.links.new(gin.outputs["Exposure"], exp_node.inputs["Exposure"])

    # Warmth (-1..1 -> 9500K..3500K, 0 -> 6500K neutral)
    map_warmth = add_map_range(nt, -1.0, 1.0, 9500.0, 3500.0, label="Warmth->Kelvin", frame=f01, loc=(-1950, -100))
    nt.links.new(gin.outputs["Warmth (-Cool / +Warm)"], map_warmth.inputs[0])

    # Tint (-1..1 -> -30..50, 0 -> 10 neutral)
    map_tint = add_map_range(nt, -1.0, 1.0, -30.0, 50.0, label="Tint->Offset", frame=f01, loc=(-1950, -300))
    nt.links.new(gin.outputs["Tint (-Green / +Magenta)"], map_tint.inputs[0])

    wb_node = nt.nodes.new("CompositorNodeColorBalance")
    wb_node.parent = f01
    wb_node.location = (-1680, 40)
    wb_node.inputs["Type"].default_value = "White Point"
    get_socket(wb_node, "Input Temperature").default_value = 6500.0
    get_socket(wb_node, "Input Tint").default_value = 10.0
    nt.links.new(exp_node.outputs["Image"], wb_node.inputs["Image"])
    nt.links.new(map_warmth.outputs[0], get_socket(wb_node, "Output Temperature"))
    nt.links.new(map_tint.outputs[0], get_socket(wb_node, "Output Tint"))

    sw01 = add_switch(nt, label="Enable Exp/WB", frame=f01, loc=(-1400, 40))
    nt.links.new(gin.outputs["01. Exposure & White Balance"], sw01.inputs["Switch"])
    nt.links.new(gin.outputs["Image"], sw01.inputs["Off"])
    nt.links.new(wb_node.outputs["Image"], sw01.inputs["On"])
    stage1_out = sw01.outputs["Image"]

    # Highlight-knee expansion ONLY for glare tap when LDR Image Mode (PNG/JPG) is enabled
    luma_ldr = nt.nodes.new("CompositorNodeRGBToBW")
    luma_ldr.label = "LDR Glare Luma"
    luma_ldr.parent = f01
    luma_ldr.location = (-1400, -200)
    nt.links.new(stage1_out, luma_ldr.inputs["Image"])

    ldr_knee = add_map_range(nt, 0.42, 0.95, 0.0, 1.55, interp="SMOOTHERSTEP", clamp=True, label="LDR Highlight Knee", frame=f01, loc=(-1220, -200))
    nt.links.new(luma_ldr.outputs["Val"], ldr_knee.inputs[0])

    ldr_boost = add_math(nt, "ADD", val0=1.0, label="LDR Boost Factor", frame=f01, loc=(-1040, -200))
    nt.links.new(ldr_knee.outputs[0], ldr_boost.inputs[1])

    ldr_scaled = add_vmath(nt, "SCALE", label="LDR Highlight Expand", frame=f01, loc=(-1040, -380))
    nt.links.new(stage1_out, ldr_scaled.inputs[0])
    nt.links.new(ldr_boost.outputs[0], ldr_scaled.inputs[3])

    sw_ldr = add_switch(nt, label="LDR Glare Source", frame=f01, loc=(-1040, -40))
    nt.links.new(gin.outputs["LDR Image Mode (PNG/JPG)"], sw_ldr.inputs["Switch"])
    nt.links.new(stage1_out, sw_ldr.inputs["Off"])
    nt.links.new(ldr_scaled.outputs["Vector"], sw_ldr.inputs["On"])
    glare_source = sw_ldr.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGES 02-06: Parallel Optical Glare Bank (taps glare_source in parallel)
    # -----------------------------------------------------------------------
    f_glare = add_frame(nt, "02-06. Optical Glare Bank (Dreamy / Bloom / Streaks / Halation / Ghosts)", (0.28, 0.22, 0.14))

    g_dreamy = add_glare_branch(
        nt, glare_source, gin.outputs["02. Dreamy Glow (Pro-Mist)"],
        "Fog Glow", "Dreamy Pro-Mist", f_glare, 950,
        threshold_socket=gin.outputs["Dreamy Threshold"],
        strength_socket=gin.outputs["Dreamy Strength"],
        size_socket=gin.outputs["Dreamy Size"],
        tint_socket=gin.outputs["Dreamy Tint"],
        smoothness_socket=gin.outputs["Dreamy Softness"],
    )

    g_bloom = add_glare_branch(
        nt, glare_source, gin.outputs["03. Highlight Bloom"],
        "Bloom", "Highlight Bloom", f_glare, 550,
        threshold_socket=gin.outputs["Bloom Threshold"],
        strength_socket=gin.outputs["Bloom Strength"],
        size_socket=gin.outputs["Bloom Size"],
        tint_socket=gin.outputs["Bloom Tint"],
        smoothness_val=0.20,
    )

    g_streaks = add_glare_branch(
        nt, glare_source, gin.outputs["04. Anamorphic & Star Streaks"],
        "Streaks", "Anamorphic Streaks", f_glare, 150,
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

    g_halation = add_glare_branch(
        nt, glare_source, gin.outputs["05. 35mm Film Halation"],
        "Bloom", "35mm Halation", f_glare, -300,
        threshold_socket=gin.outputs["Halation Threshold"],
        strength_socket=gin.outputs["Halation Strength"],
        size_socket=gin.outputs["Halation Spread"],
        tint_socket=gin.outputs["Halation Color"],
        smoothness_val=0.15,
        saturation_val=0.55,
    )

    g_ghosts = add_glare_branch(
        nt, glare_source, gin.outputs["06. Lens Ghosts"],
        "Ghosts", "Lens Ghosts", f_glare, -700,
        threshold_socket=gin.outputs["Ghosts Threshold"],
        strength_socket=gin.outputs["Ghosts Strength"],
        smoothness_val=0.25,
        color_mod_socket=gin.outputs["Ghosts Color Mod"],
        iterations=3,
    )

    # Sum all active glare passes onto stage1_out cleanly in linear HDR
    glare_passes = [
        ("Add Dreamy", g_dreamy, 650),
        ("Add Bloom", g_bloom, 420),
        ("Add Streaks", g_streaks, 190),
        ("Add Halation", g_halation, -40),
        ("Add Ghosts", g_ghosts, -270),
    ]
    cur_sig = stage1_out
    for idx, (lbl, g_sock, y_pos) in enumerate(glare_passes):
        add_n = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label=lbl, frame=f_glare, loc=(-240 + idx * 170, y_pos))
        nt.links.new(cur_sig, get_socket(add_n, "A_Color"))
        nt.links.new(g_sock, get_socket(add_n, "B_Color"))
        cur_sig = get_socket(add_n, "Result_Color", is_output=True)

    stage_glare_out = cur_sig

    # -----------------------------------------------------------------------
    # STAGE 07: Camera Lens Optics (Softness + Radial Distortion + Chromatic Aberration)
    # -----------------------------------------------------------------------
    f07 = add_frame(nt, "07. Camera Lens Optics", (0.16, 0.25, 0.24))

    cmb_blur = nt.nodes.new("ShaderNodeCombineXYZ")
    cmb_blur.parent = f07
    cmb_blur.location = (650, -180)
    nt.links.new(gin.outputs["Lens Softness (px)"], cmb_blur.inputs["X"])
    nt.links.new(gin.outputs["Lens Softness (px)"], cmb_blur.inputs["Y"])

    blur_node = nt.nodes.new("CompositorNodeBlur")
    blur_node.parent = f07
    blur_node.location = (830, 0)
    blur_node.inputs["Type"].default_value = "Gaussian"
    blur_node.inputs["Extend Bounds"].default_value = True
    nt.links.new(stage_glare_out, blur_node.inputs["Image"])
    nt.links.new(cmb_blur.outputs["Vector"], blur_node.inputs["Size"])

    lens_node = nt.nodes.new("CompositorNodeLensdist")
    lens_node.parent = f07
    lens_node.location = (1030, 0)
    lens_node.inputs["Type"].default_value = "Radial"
    lens_node.inputs["Fit"].default_value = True
    nt.links.new(blur_node.outputs["Image"], lens_node.inputs["Image"])
    nt.links.new(gin.outputs["Lens Distortion"], lens_node.inputs["Distortion"])
    nt.links.new(gin.outputs["Chromatic Aberration"], lens_node.inputs["Dispersion"])

    sw07 = add_switch(nt, label="Enable Lens Optics", frame=f07, loc=(1230, 0))
    nt.links.new(gin.outputs["07. Camera Lens Optics"], sw07.inputs["Switch"])
    nt.links.new(stage_glare_out, sw07.inputs["Off"])
    nt.links.new(lens_node.outputs["Image"], sw07.inputs["On"])
    stage7_out = sw07.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 08: Film Color Grade (Split-Tone LGG + S-Curve + True Shadow Toe Lift + Sat/Gamma)
    # -----------------------------------------------------------------------
    f08 = add_frame(nt, "08. Film Color Grade", (0.26, 0.18, 0.24))

    cb_lgg = nt.nodes.new("CompositorNodeColorBalance")
    cb_lgg.parent = f08
    cb_lgg.location = (1450, 120)
    cb_lgg.inputs["Type"].default_value = "Lift/Gamma/Gain"
    nt.links.new(stage7_out, cb_lgg.inputs["Image"])
    nt.links.new(gin.outputs["Split Tone Strength"], get_socket(cb_lgg, "Fac"))
    nt.links.new(gin.outputs["Shadows Tint"], get_socket(cb_lgg, "Color Lift"))
    nt.links.new(gin.outputs["Midtones Tint"], get_socket(cb_lgg, "Color Gamma"))
    nt.links.new(gin.outputs["Highlights Tint"], get_socket(cb_lgg, "Color Gain"))

    curve_node = nt.nodes.new("CompositorNodeCurveRGB")
    curve_node.parent = f08
    curve_node.location = (1680, 120)
    c_comb = curve_node.mapping.curves[3]
    c_comb.points.new(0.22, 0.185)
    c_comb.points.new(0.50, 0.505)
    c_comb.points.new(0.78, 0.815)
    curve_node.mapping.update()
    nt.links.new(cb_lgg.outputs["Image"], curve_node.inputs["Image"])
    nt.links.new(gin.outputs["Filmic Contrast"], curve_node.inputs["Factor"])

    # True Film Toe Shadow Lift (only lifts near-black shadows so highlights/midtones stay rich)
    luma_toe = nt.nodes.new("CompositorNodeRGBToBW")
    luma_toe.parent = f08
    luma_toe.location = (1680, -160)
    nt.links.new(curve_node.outputs["Image"], luma_toe.inputs["Image"])

    toe_mask = add_map_range(nt, 0.0, 0.32, 1.0, 0.0, interp="SMOOTHERSTEP", clamp=True, label="Shadow Toe Mask", frame=f08, loc=(1860, -160))
    nt.links.new(luma_toe.outputs["Val"], toe_mask.inputs[0])

    toe_scale = add_math(nt, "MULTIPLY", val1=0.022, label="Max Lift 0.022", frame=f08, loc=(1860, -340))
    nt.links.new(gin.outputs["Shadow Lift (Matte Black)"], toe_scale.inputs[0])

    toe_amt = add_math(nt, "MULTIPLY", label="Toe Lift Amount", frame=f08, loc=(2040, -240))
    nt.links.new(toe_mask.outputs[0], toe_amt.inputs[0])
    nt.links.new(toe_scale.outputs[0], toe_amt.inputs[1])

    toe_rgb = nt.nodes.new("CompositorNodeCombineColor")
    toe_rgb.parent = f08
    toe_rgb.location = (2200, -240)
    nt.links.new(toe_amt.outputs[0], toe_rgb.inputs["Red"])
    nt.links.new(toe_amt.outputs[0], toe_rgb.inputs["Green"])
    nt.links.new(toe_amt.outputs[0], toe_rgb.inputs["Blue"])

    add_toe = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label="Apply Matte Black Lift", frame=f08, loc=(1920, 120))
    nt.links.new(curve_node.outputs["Image"], get_socket(add_toe, "A_Color"))
    nt.links.new(toe_rgb.outputs["Image"], get_socket(add_toe, "B_Color"))

    huesat = nt.nodes.new("CompositorNodeHueSat")
    huesat.parent = f08
    huesat.location = (2120, 120)
    huesat.inputs["Hue"].default_value = 0.5
    huesat.inputs["Value"].default_value = 1.0
    huesat.inputs["Factor"].default_value = 1.0
    nt.links.new(get_socket(add_toe, "Result_Color", is_output=True), huesat.inputs["Image"])
    nt.links.new(gin.outputs["Saturation"], huesat.inputs["Saturation"])

    gamma_node = nt.nodes.new("ShaderNodeGamma")
    gamma_node.parent = f08
    gamma_node.location = (2320, 120)
    nt.links.new(huesat.outputs["Image"], gamma_node.inputs["Color"])
    nt.links.new(gin.outputs["Gamma"], gamma_node.inputs["Gamma"])

    sw08 = add_switch(nt, label="Enable Color Grade", frame=f08, loc=(2500, 120))
    nt.links.new(gin.outputs["08. Film Color Grade"], sw08.inputs["Switch"])
    nt.links.new(stage7_out, sw08.inputs["Off"])
    nt.links.new(gamma_node.outputs["Color"], sw08.inputs["On"])
    stage8_out = sw08.outputs["Image"]

    # -----------------------------------------------------------------------
    # Shared Image Coordinates (for Vignette & Aspect-Independent 35mm Grain)
    # -----------------------------------------------------------------------
    f_coords = add_frame(nt, "Resolution-Independent Coordinates", (0.20, 0.20, 0.20))
    img_coords = nt.nodes.new("CompositorNodeImageCoordinates")
    img_coords.parent = f_coords
    img_coords.location = (1450, -680)
    nt.links.new(stage8_out, img_coords.inputs["Image"])

    # -----------------------------------------------------------------------
    # STAGE 09: Optical Vignette (Resolution & Aspect Ratio Independent)
    # -----------------------------------------------------------------------
    f09 = add_frame(nt, "09. Optical Vignette", (0.16, 0.16, 0.24))

    sub_center = add_vmath(nt, "SUBTRACT", v1=(0.5, 0.5, 0.0), label="Center Normalized", frame=f09, loc=(1680, -580))
    nt.links.new(img_coords.outputs["Normalized"], sub_center.inputs[0])

    ellip_coords = add_vmath(nt, "SCALE", scale=2.0, label="Elliptical [-1..1]", frame=f09, loc=(1860, -580))
    nt.links.new(sub_center.outputs["Vector"], ellip_coords.inputs[0])

    blend_round = add_mix_vec(nt, label="Blend Elliptical/Circular", frame=f09, loc=(2040, -620))
    nt.links.new(gin.outputs["Vignette Roundness"], get_socket(blend_round, "Factor_Float"))
    nt.links.new(ellip_coords.outputs["Vector"], get_socket(blend_round, "A_Vector"))
    nt.links.new(img_coords.outputs["Uniform"], get_socket(blend_round, "B_Vector"))

    vig_len = add_vmath(nt, "LENGTH", label="Radial Distance", frame=f09, loc=(2220, -620))
    nt.links.new(get_socket(blend_round, "Result_Vector", is_output=True), vig_len.inputs[0])

    vig_outer = add_math(nt, "ADD", label="Outer Radius", frame=f09, loc=(2220, -820))
    nt.links.new(gin.outputs["Vignette Radius"], vig_outer.inputs[0])
    nt.links.new(gin.outputs["Vignette Softness"], vig_outer.inputs[1])

    vig_falloff = add_map_range(nt, 0.5, 1.4, 0.0, 1.0, interp="SMOOTHERSTEP", clamp=True, label="Vignette Falloff", frame=f09, loc=(2400, -680))
    nt.links.new(vig_len.outputs["Value"], vig_falloff.inputs[0])
    nt.links.new(gin.outputs["Vignette Radius"], vig_falloff.inputs[1])
    nt.links.new(vig_outer.outputs[0], vig_falloff.inputs[2])

    vig_fac = add_math(nt, "MULTIPLY", use_clamp=True, label="Vignette Factor", frame=f09, loc=(2580, -680))
    nt.links.new(vig_falloff.outputs[0], vig_fac.inputs[0])
    nt.links.new(gin.outputs["Vignette Strength"], vig_fac.inputs[1])

    vig_mix = add_mix_rgba(nt, "MIX", clamp_result=False, clamp_factor=True, label="Apply Vignette", frame=f09, loc=(2580, -420))
    nt.links.new(vig_fac.outputs[0], get_socket(vig_mix, "Factor_Float"))
    nt.links.new(stage8_out, get_socket(vig_mix, "A_Color"))
    nt.links.new(gin.outputs["Vignette Color"], get_socket(vig_mix, "B_Color"))

    sw09 = add_switch(nt, label="Enable Vignette", frame=f09, loc=(2760, -420))
    nt.links.new(gin.outputs["09. Optical Vignette"], sw09.inputs["Switch"])
    nt.links.new(stage8_out, sw09.inputs["Off"])
    nt.links.new(get_socket(vig_mix, "Result_Color", is_output=True), sw09.inputs["On"])
    stage9_out = sw09.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 10: Animated 35mm Film Grain (Luminance-Weighted, Linear-HDR Safe)
    # -----------------------------------------------------------------------
    f10 = add_frame(nt, "10. 35mm Film Grain", (0.24, 0.22, 0.16))

    # Grain scale: 300 / max(Grain Size, 0.15) produces organic 35mm emulsion texture
    grain_sz_safe = add_math(nt, "MAXIMUM", val1=0.15, label="Safe Grain Size", frame=f10, loc=(1680, -1080))
    nt.links.new(gin.outputs["Grain Size"], grain_sz_safe.inputs[0])

    grain_scale = add_math(nt, "DIVIDE", val0=300.0, label="Grain Scale", frame=f10, loc=(1860, -1080))
    nt.links.new(grain_sz_safe.outputs[0], grain_scale.inputs[1])

    # Frame-animated W offset with simple expression driver
    frame_val = nt.nodes.new("ShaderNodeValue")
    frame_val.label = "Frame Seed Driver"
    frame_val.parent = f10
    frame_val.location = (1450, -1280)
    drv = frame_val.outputs["Value"].driver_add("default_value").driver
    drv.type = "SCRIPTED"
    drv.expression = "frame * 0.371"

    anim_mul = add_math(nt, "MULTIPLY", label="Animate Toggle", frame=f10, loc=(1680, -1280))
    nt.links.new(frame_val.outputs["Value"], anim_mul.inputs[0])
    nt.links.new(gin.outputs["Animate Grain"], anim_mul.inputs[1])

    w_seed = add_math(nt, "ADD", label="Grain W Seed", frame=f10, loc=(1860, -1280))
    nt.links.new(anim_mul.outputs[0], w_seed.inputs[0])
    nt.links.new(gin.outputs["Grain Seed"], w_seed.inputs[1])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.parent = f10
    noise.location = (2050, -1160)
    noise.noise_dimensions = "4D"
    noise.noise_type = "FBM"
    noise.inputs["Detail"].default_value = 2.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(img_coords.outputs["Uniform"], noise.inputs["Vector"])
    nt.links.new(w_seed.outputs[0], noise.inputs["W"])
    nt.links.new(grain_scale.outputs[0], noise.inputs["Scale"])

    # Mix Monochrome Factor (broadcast to RGB) with Color Grain
    mono_rgb = nt.nodes.new("CompositorNodeCombineColor")
    mono_rgb.parent = f10
    mono_rgb.location = (2230, -1080)
    nt.links.new(noise.outputs["Factor"], mono_rgb.inputs["Red"])
    nt.links.new(noise.outputs["Factor"], mono_rgb.inputs["Green"])
    nt.links.new(noise.outputs["Factor"], mono_rgb.inputs["Blue"])

    grain_chroma_mix = add_mix_rgba(nt, "MIX", clamp_result=False, label="Mono vs Color Grain", frame=f10, loc=(2410, -1140))
    nt.links.new(gin.outputs["Grain Color (Mono/RGB)"], get_socket(grain_chroma_mix, "Factor_Float"))
    nt.links.new(mono_rgb.outputs["Image"], get_socket(grain_chroma_mix, "A_Color"))
    nt.links.new(noise.outputs["Color"], get_socket(grain_chroma_mix, "B_Color"))

    # Center noise to [-1, +1]
    grain_sub = add_vmath(nt, "SUBTRACT", v1=(0.5, 0.5, 0.5), label="Center Grain", frame=f10, loc=(2590, -1140))
    nt.links.new(get_socket(grain_chroma_mix, "Result_Color", is_output=True), grain_sub.inputs[0])

    grain_centered = add_vmath(nt, "SCALE", scale=2.0, label="Range [-1..1]", frame=f10, loc=(2760, -1140))
    nt.links.new(grain_sub.outputs["Vector"], grain_centered.inputs[0])

    # Luminance protection envelope: strongest in midtones, gentle in deep shadows & hot highlights
    luma_gr = nt.nodes.new("CompositorNodeRGBToBW")
    luma_gr.parent = f10
    luma_gr.location = (2230, -1400)
    nt.links.new(stage9_out, luma_gr.inputs["Image"])

    env_sh = add_map_range(nt, 0.0, 0.08, 0.45, 1.0, interp="SMOOTHSTEP", clamp=True, label="Shadow Env", frame=f10, loc=(2410, -1380))
    nt.links.new(luma_gr.outputs["Val"], env_sh.inputs[0])

    env_hi = add_map_range(nt, 0.65, 2.0, 1.0, 0.15, interp="SMOOTHSTEP", clamp=True, label="Highlight Env", frame=f10, loc=(2410, -1560))
    nt.links.new(luma_gr.outputs["Val"], env_hi.inputs[0])

    luma_env = add_math(nt, "MULTIPLY", label="Luma Grain Mask", frame=f10, loc=(2590, -1440))
    nt.links.new(env_sh.outputs[0], luma_env.inputs[0])
    nt.links.new(env_hi.outputs[0], luma_env.inputs[1])

    gr_str = add_math(nt, "MULTIPLY", val1=0.18, label="Grain Scale 0.18", frame=f10, loc=(2590, -1280))
    nt.links.new(gin.outputs["Grain Strength"], gr_str.inputs[0])

    gr_amp = add_math(nt, "MULTIPLY", label="Final Grain Amp", frame=f10, loc=(2760, -1340))
    nt.links.new(gr_str.outputs[0], gr_amp.inputs[0])
    nt.links.new(luma_env.outputs[0], gr_amp.inputs[1])

    grain_delta = add_vmath(nt, "SCALE", label="Grain Delta", frame=f10, loc=(2940, -1180))
    nt.links.new(grain_centered.outputs["Vector"], grain_delta.inputs[0])
    nt.links.new(gr_amp.outputs[0], grain_delta.inputs[3])

    grain_mult_vec = add_vmath(nt, "ADD", v1=(1.0, 1.0, 1.0), label="1 + Grain Delta", frame=f10, loc=(3120, -1180))
    nt.links.new(grain_delta.outputs["Vector"], grain_mult_vec.inputs[0])

    grain_mult = add_mix_rgba(nt, "MULTIPLY", clamp_result=False, factor=1.0, label="Multiply Grain", frame=f10, loc=(2940, -880))
    nt.links.new(stage9_out, get_socket(grain_mult, "A_Color"))
    nt.links.new(grain_mult_vec.outputs["Vector"], get_socket(grain_mult, "B_Color"))

    # Tiny additive floor for deep shadows (0.025 * delta)
    shadow_grain = add_vmath(nt, "SCALE", scale=0.025, label="Shadow Floor Grain", frame=f10, loc=(3120, -1360))
    nt.links.new(grain_delta.outputs["Vector"], shadow_grain.inputs[0])

    grain_add = add_mix_rgba(nt, "ADD", clamp_result=False, factor=1.0, label="Add Shadow Grain", frame=f10, loc=(3120, -880))
    nt.links.new(get_socket(grain_mult, "Result_Color", is_output=True), get_socket(grain_add, "A_Color"))
    nt.links.new(shadow_grain.outputs["Vector"], get_socket(grain_add, "B_Color"))

    # Clamp only negative RGB (< 0.0) while preserving HDR > 1.0
    clamp_neg = add_vmath(nt, "MAXIMUM", v1=(0.0, 0.0, 0.0), label="Clamp Negative Only", frame=f10, loc=(3300, -880))
    nt.links.new(get_socket(grain_add, "Result_Color", is_output=True), clamp_neg.inputs[0])

    sw10 = add_switch(nt, label="Enable Film Grain", frame=f10, loc=(3480, -880))
    nt.links.new(gin.outputs["10. 35mm Film Grain"], sw10.inputs["Switch"])
    nt.links.new(stage9_out, sw10.inputs["Off"])
    nt.links.new(clamp_neg.outputs["Vector"], sw10.inputs["On"])
    stage10_out = sw10.outputs["Image"]

    # -----------------------------------------------------------------------
    # STAGE 11: Micro Sharpen, Master A/B Mix & Alpha Preservation
    # -----------------------------------------------------------------------
    f11 = add_frame(nt, "11. Micro Sharpen, Master Mix & Alpha", (0.20, 0.26, 0.18))

    sharp_scale = add_math(nt, "MULTIPLY", val1=0.35, label="Subtle Sharpen", frame=f11, loc=(2100, 520))
    nt.links.new(gin.outputs["Micro Sharpen"], sharp_scale.inputs[0])

    sharp_node = nt.nodes.new("CompositorNodeFilter")
    sharp_node.parent = f11
    sharp_node.location = (2280, 520)
    sharp_node.inputs["Type"].default_value = "Diamond Sharpen"
    nt.links.new(stage10_out, sharp_node.inputs["Image"])
    nt.links.new(sharp_scale.outputs[0], sharp_node.inputs["Factor"])

    master_mix = add_mix_rgba(nt, "MIX", clamp_result=False, clamp_factor=True, label="Master A/B Mix", frame=f11, loc=(2480, 520))
    nt.links.new(gin.outputs["Master Mix (Before/After)"], get_socket(master_mix, "Factor_Float"))
    nt.links.new(gin.outputs["Image"], get_socket(master_mix, "A_Color"))
    nt.links.new(sharp_node.outputs["Image"], get_socket(master_mix, "B_Color"))

    sep_alpha = nt.nodes.new("CompositorNodeSeparateColor")
    sep_alpha.parent = f11
    sep_alpha.location = (2480, 740)
    nt.links.new(gin.outputs["Image"], sep_alpha.inputs["Image"])

    set_alpha = nt.nodes.new("CompositorNodeSetAlpha")
    set_alpha.parent = f11
    set_alpha.location = (2680, 520)
    set_alpha.inputs["Type"].default_value = "Replace Alpha"
    nt.links.new(get_socket(master_mix, "Result_Color", is_output=True), set_alpha.inputs["Image"])
    nt.links.new(sep_alpha.outputs["Alpha"], set_alpha.inputs["Alpha"])

    gout.location = (2920, 520)
    nt.links.new(set_alpha.outputs["Image"], gout.inputs["Image"])

    return nt


# ---------------------------------------------------------------------------
# Scene Compositor Attachment & Preset Management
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


def apply_preset(scene, preset_key="kodak_cinema"):
    if preset_key not in PRESETS:
        raise ValueError(f"Unknown preset '{preset_key}'. Valid: {list(PRESETS.keys())}")
    gnode = find_master_group_node(scene)
    if gnode is None:
        return False
    values = PRESETS[preset_key]
    for sock_name, val in values.items():
        if sock_name in gnode.inputs:
            gnode.inputs[sock_name].default_value = val
    return True


def set_color_management_mode(scene, mode="3D_HDR"):
    vs = scene.view_settings
    if mode == "IMAGE_LDR":
        vs.view_transform = "Standard"
        vs.look = "None"
        vs.exposure = 0.0
    else:
        vs.view_transform = "AgX"
        try:
            vs.look = "AgX - Medium High Contrast"
        except Exception:
            vs.look = "AgX - Base Contrast"
        vs.exposure = 0.0


def setup_cinefilm_compositor(scene=None, preset="kodak_cinema", apply_color_management=True, rebuild=True):
    if bpy.app.version < (5, 0, 0):
        raise RuntimeError(f"CineFilm Realism Compositor membutuhkan Blender 5.0+, versi saat ini: {bpy.app.version_string}")
    if scene is None:
        scene = bpy.context.scene

    master_nt = build_master_group(rebuild=rebuild)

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
    master_node.label = "CineFilm Realism Master (Full Control)"
    master_node.node_tree = master_nt
    master_node.width = 330
    master_node.use_custom_color = True
    master_node.color = (0.24, 0.20, 0.14)
    master_node.location = (40, 120)

    viewer = comp_tree.nodes.new("CompositorNodeViewer")
    viewer.location = (520, -100)

    out_node = comp_tree.nodes.new("NodeGroupOutput")
    out_node.location = (520, 120)

    comp_tree.links.new(rl.outputs["Image"], src_sw.inputs["Off"])
    comp_tree.links.new(ext_img.outputs["Image"], src_sw.inputs["On"])
    comp_tree.links.new(src_sw.outputs["Image"], master_node.inputs["Image"])
    comp_tree.links.new(master_node.outputs["Image"], out_node.inputs["Image"])
    comp_tree.links.new(master_node.outputs["Image"], viewer.inputs["Image"])

    attach_comp_tree_to_scene(scene, comp_tree)
    apply_preset(scene, preset)

    if apply_color_management:
        set_color_management_mode(scene, "3D_HDR")

    # Enable backdrop in any open Compositor Editor window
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
        raise RuntimeError("CineFilm_Compositor missing External_Image or Input_Source_Switch node.")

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
        if is_hdr_file:
            set_color_management_mode(scene, "3D_HDR")
        else:
            set_color_management_mode(scene, "IMAGE_LDR")

    return img


# ---------------------------------------------------------------------------
# Blender UI Operators & Compositor N-Panel ("CineFilm")
# ---------------------------------------------------------------------------

class CINEFILM_OT_build_compositor(Operator):
    bl_idname = "cinefilm.build_compositor"
    bl_label = "Build / Reset CineFilm Nodes"
    bl_description = "Buat atau reset susunan node CineFilm Realism Compositor di scene aktif"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        if bpy.app.version < (5, 0, 0):
            self.report({"ERROR"}, f"Membutuhkan Blender 5.0+ (terdeteksi {bpy.app.version_string})")
            return {"CANCELLED"}
        preset = getattr(context.scene, "cinefilm_preset", "kodak_cinema")
        setup_cinefilm_compositor(context.scene, preset=preset, apply_color_management=True, rebuild=True)
        self.report({"INFO"}, f"CineFilm Compositor siap ({preset})")
        return {"FINISHED"}


class CINEFILM_OT_apply_preset(Operator):
    bl_idname = "cinefilm.apply_preset"
    bl_label = "Apply CineFilm Preset"
    bl_description = "Terapkan preset warna dan optik film ke node CineFilm Master"
    bl_options = {"REGISTER", "UNDO"}

    preset_key: StringProperty(default="kodak_cinema")

    def execute(self, context):
        if find_master_group_node(context.scene) is None:
            setup_cinefilm_compositor(context.scene, preset=self.preset_key, apply_color_management=False, rebuild=True)
        else:
            apply_preset(context.scene, self.preset_key)
        context.scene.cinefilm_preset = self.preset_key
        self.report({"INFO"}, f"Preset diterapkan: {self.preset_key}")
        return {"FINISHED"}


class CINEFILM_OT_mode_3d_hdr(Operator):
    bl_idname = "cinefilm.mode_3d_hdr"
    bl_label = "Pakai Render 3D (AgX)"
    bl_description = "Ganti sumber ke Render Layers 3D langsung dan aktifkan AgX Color Management"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        comp_tree = get_scene_comp_tree(context.scene)
        if comp_tree is None or find_master_group_node(context.scene) is None:
            comp_tree = setup_cinefilm_compositor(context.scene, apply_color_management=True)
        sw = comp_tree.nodes.get("Input_Source_Switch")
        if sw:
            sw.inputs["Switch"].default_value = False
        gnode = find_master_group_node(context.scene)
        if gnode and "LDR Image Mode (PNG/JPG)" in gnode.inputs:
            gnode.inputs["LDR Image Mode (PNG/JPG)"].default_value = False
        set_color_management_mode(context.scene, "3D_HDR")
        self.report({"INFO"}, "Mode 3D Render HDR (AgX) aktif")
        return {"FINISHED"}


class CINEFILM_OT_load_image(Operator):
    bl_idname = "cinefilm.load_image"
    bl_label = "Load Image (PNG/JPG/EXR)"
    bl_description = "Pilih gambar hasil render (PNG/JPG/EXR) untuk di-grade dan atur resolusi otomatis"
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
        img = load_external_image_into_compositor(context.scene, self.filepath)
        self.report({"INFO"}, f"Gambar dimuat: {img.name} ({img.size[0]}x{img.size[1]})")
        return {"FINISHED"}


class CINEFILM_OT_toggle_ab(Operator):
    bl_idname = "cinefilm.toggle_ab"
    bl_label = "Toggle Before / After (A/B)"
    bl_description = "Bandingkan gambar asli (0.0) dengan hasil CineFilm (1.0)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        gnode = find_master_group_node(context.scene)
        if not gnode:
            self.report({"WARNING"}, "Node CineFilm belum dibuat.")
            return {"CANCELLED"}
        sock = gnode.inputs["Master Mix (Before/After)"]
        sock.default_value = 0.0 if sock.default_value > 0.5 else 1.0
        state = "AFTER (100%)" if sock.default_value > 0.5 else "BEFORE (Original)"
        self.report({"INFO"}, f"Preview: {state}")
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


def draw_cinefilm_ui(layout, context):
    scene = context.scene
    gnode = find_master_group_node(scene)
    comp_tree = get_scene_comp_tree(scene)

    # Setup / Mode box
    box = layout.box()
    box.label(text="1. Setup & Sumber Gambar", icon="NODETREE")
    box.operator("cinefilm.build_compositor", icon="FILE_REFRESH")

    row = box.row(align=True)
    row.operator("cinefilm.mode_3d_hdr", text="3D Render", icon="SCENE_DATA")
    row.operator("cinefilm.load_image", text="Load Image", icon="IMAGE_DATA")

    if comp_tree:
        sw = comp_tree.nodes.get("Input_Source_Switch")
        ext = comp_tree.nodes.get("External_Image")
        if sw and sw.inputs["Switch"].default_value:
            img_name = ext.image.name if (ext and ext.image) else "Belum ada gambar"
            box.label(text=f"Aktif: Image ({img_name})", icon="CHECKMARK")
        else:
            box.label(text="Aktif: Render Layers 3D", icon="CHECKMARK")

    # Presets box
    pbox = layout.box()
    pbox.label(text="2. Preset Film Cepat", icon="COLOR")
    col = pbox.column(align=True)
    for key, label, _desc in PRESET_ITEMS:
        op = col.operator("cinefilm.apply_preset", text=label, depress=(scene.cinefilm_preset == key))
        op.preset_key = key

    if gnode is None:
        layout.label(text="Klik 'Build / Reset CineFilm Nodes' di atas.", icon="INFO")
        return

    # Quick A/B & Viewport box
    qbox = layout.box()
    qbox.label(text="3. Kontrol Cepat", icon="RESTRICT_VIEW_OFF")
    row = qbox.row(align=True)
    sock_mix = gnode.inputs.get("Master Mix (Before/After)")
    ab_lbl = "Lihat BEFORE (Asli)" if (sock_mix and sock_mix.default_value > 0.5) else "Lihat AFTER (Film)"
    row.operator("cinefilm.toggle_ab", text=ab_lbl, icon="ARROW_LEFTRIGHT")
    if sock_mix:
        qbox.prop(sock_mix, "default_value", text="Master Mix")

    vrow = qbox.row(align=True)
    vrow.label(text="Live 3D:")
    op_cam = vrow.operator("cinefilm.toggle_viewport_comp", text="Cam")
    op_cam.mode = "CAMERA"
    op_all = vrow.operator("cinefilm.toggle_viewport_comp", text="All")
    op_all.mode = "ALWAYS"
    op_off = vrow.operator("cinefilm.toggle_viewport_comp", text="Off")
    op_off.mode = "DISABLED"

    # Full Parameter Inspector grouped cleanly by section
    sbox = layout.box()
    sbox.label(text="4. Full Control Sliders", icon="PREFERENCES")
    sbox.prop(scene, "cinefilm_show_all_controls", text="Tampilkan Semua Slider di Sidebar")

    if scene.cinefilm_show_all_controls:
        sections = [
            ("01. Exposure & White Balance", ["LDR Image Mode (PNG/JPG)", "Exposure", "Warmth (-Cool / +Warm)", "Tint (-Green / +Magenta)"]),
            ("02. Dreamy Glow (Pro-Mist)", ["Dreamy Strength", "Dreamy Threshold", "Dreamy Size", "Dreamy Softness", "Dreamy Tint"]),
            ("03. Highlight Bloom", ["Bloom Strength", "Bloom Threshold", "Bloom Size", "Bloom Tint"]),
            ("04. Anamorphic & Star Streaks", ["Streaks Strength", "Streaks Threshold", "Streaks Count", "Streaks Angle", "Streaks Fade", "Streaks Color Mod", "Streaks Tint"]),
            ("05. 35mm Film Halation", ["Halation Strength", "Halation Threshold", "Halation Spread", "Halation Color"]),
            ("06. Lens Ghosts", ["Ghosts Strength", "Ghosts Threshold", "Ghosts Color Mod"]),
            ("07. Camera Lens Optics", ["Lens Softness (px)", "Lens Distortion", "Chromatic Aberration"]),
            ("08. Film Color Grade", ["Split Tone Strength", "Shadows Tint", "Midtones Tint", "Highlights Tint", "Filmic Contrast", "Shadow Lift (Matte Black)", "Saturation", "Gamma"]),
            ("09. Optical Vignette", ["Vignette Strength", "Vignette Radius", "Vignette Softness", "Vignette Roundness", "Vignette Color"]),
            ("10. 35mm Film Grain", ["Grain Strength", "Grain Size", "Grain Color (Mono/RGB)", "Animate Grain", "Grain Seed"]),
            (None, ["Micro Sharpen"]),
        ]
        for toggle_name, params in sections:
            sec_box = sbox.box()
            if toggle_name and toggle_name in gnode.inputs:
                t_sock = gnode.inputs[toggle_name]
                sec_box.prop(t_sock, "default_value", text=toggle_name)
                active = bool(t_sock.default_value)
            else:
                sec_box.label(text="Detail & Ketajaman")
                active = True
            if active:
                sub = sec_box.column(align=True)
                for pname in params:
                    psock = gnode.inputs.get(pname)
                    if psock is not None:
                        sub.prop(psock, "default_value", text=pname)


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


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

CLASSES = (
    CINEFILM_OT_build_compositor,
    CINEFILM_OT_apply_preset,
    CINEFILM_OT_mode_3d_hdr,
    CINEFILM_OT_load_image,
    CINEFILM_OT_toggle_ab,
    CINEFILM_OT_toggle_viewport_comp,
    CINEFILM_PT_compositor,
    CINEFILM_PT_view3d,
    CINEFILM_PT_image_editor,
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

    bpy.types.Scene.cinefilm_preset = EnumProperty(
        name="CineFilm Preset",
        items=PRESET_ITEMS,
        default="kodak_cinema",
    )
    bpy.types.Scene.cinefilm_show_all_controls = BoolProperty(
        name="Show All Controls",
        default=False,
    )


def unregister():
    for cls in reversed(CLASSES):
        _safe_unregister_existing(cls)
    for attr in ("cinefilm_preset", "cinefilm_show_all_controls"):
        if hasattr(bpy.types.Scene, attr):
            delattr(bpy.types.Scene, attr)


if __name__ == "__main__":
    register()
    setup_cinefilm_compositor(bpy.context.scene, preset="kodak_cinema", apply_color_management=True, rebuild=True)
    print("[CineFilm] Master Film Compositor siap digunakan! Tekan N > CineFilm di 3D Viewport / Compositor / Image Editor.")
