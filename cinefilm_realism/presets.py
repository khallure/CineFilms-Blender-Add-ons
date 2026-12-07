"""10 Built-In Photochemical Film Presets & Persistent JSON User Presets."""

import json
import math
import os
import re
import bpy

from . import node_builder

PRESET_ITEMS = [
    ("kodak_cinema", "Kodak 2383 Warm Cinema", "Standar film bioskop: hangat natural, halation dua lapis, density CMY & grain 35mm"),
    ("dreamy_gold", "Dreamy Golden Commercial", "Iklan mewah & dreamy: Pro-Mist emas, bloom & bokeh aperture 6-bilah"),
    ("moody_teal_orange", "Moody Teal & Orange", "Shadow biru-teal dalam, highlight hangat, anamorphic streak lebar"),
    ("anamorphic_glow", "Anamorphic Night & Glow", "Streak horizontal anamorphic kuat, aperture bokeh, lens dirt & halation malam"),
    ("clean_photoreal", "Clean Photoreal Studio", "Realis optik kamera bersih tanpa mengubah warna asli brand/produk"),
    ("soft_pastel_dream", "Soft Pastel Film Dream", "Lembut berembun, hitam matte halus, nuansa film analog pastel"),
    ("fuji_3513_emerald", "Fujifilm 3513 Emerald Cinema", "Nada hijau-emerald sejuk di shadow, kulit natural & highlight lembut ala film Jepang"),
    ("cinestill_800t", "CineStill 800T Night Halation", "Film malam tungsten sejuk dengan halation merah-oranye kuat di sekitar lampu"),
    ("kodak_portra_400", "Kodak Portra 400 Editorial", "Kulit hangat keemasan, roll-off highlight sangat lembut & kontras editorial"),
    ("ilford_hp5_bw", "Ilford HP5 Classic B&W", "Monokrom hitam-putih klasik dengan kontras perak & grain 400-speed ekspresif"),
]


def _make_preset(
    *,
    exposure=0.0, warmth=0.06, tint=0.0,
    dreamy_on=True, dreamy_str=0.20, dreamy_thr=0.85, dreamy_sz=0.72, dreamy_soft=0.35, dreamy_tint=(1.0, 0.96, 0.90, 1.0),
    bloom_on=True, bloom_str=0.16, bloom_thr=1.20, bloom_sz=0.42, bloom_tint=(1.0, 0.97, 0.92, 1.0),
    ap_on=False, ap_str=0.14, ap_thr=1.35, ap_sz=0.48, ap_blades=6, ap_round=0.25, ap_ang=0.0, ap_ring=0.0, ap_chroma=0.15, ap_tint=(1.0, 0.95, 0.88, 1.0),
    st_on=True, st_str=0.15, st_thr=1.35, st_cnt=2, st_ang=0.0, st_fade=0.88, st_cmod=0.25, st_tint=(0.92, 0.96, 1.0, 1.0),
    hal_on=True, hal_str=0.16, hal_thr=1.05, hal_spr=0.28, hal_col=(1.0, 0.20, 0.04, 1.0),
    gh_on=False, gh_str=0.08, gh_thr=1.80, gh_cmod=0.35, dirt_str=0.0, dirt_scale=1.0,
    opt_on=True, soft_px=0.32, dist=-0.008, ca=0.005,
    log_space=True, density=0.22, split=0.55, sh_tint=(0.955, 0.985, 1.0, 1.0), mid_tint=(1.0, 0.992, 0.978, 1.0), hi_tint=(1.0, 0.980, 0.940, 1.0),
    contrast=0.28, toe=0.14, sat=1.05, gamma=1.0,
    vig_on=True, vig_str=0.34, vig_rad=0.58, vig_soft=0.85, vig_round=0.35, vig_col=(0.0, 0.0, 0.0, 1.0),
    gr_on=True, gr_str=0.22, gr_sz=1.0, gr_col=0.25, gr_anim=True, gr_seed=1.0, weave=0.0, breath=0.0,
    sharp=0.12, letterbox=0.0,
):
    return {
        "01. Exposure & White Balance": True,
        "Exposure": exposure,
        "Warmth (-Cool / +Warm)": warmth,
        "Tint (-Green / +Magenta)": tint,
        "02. Dreamy Glow (Pro-Mist)": dreamy_on,
        "Dreamy Strength": dreamy_str,
        "Dreamy Threshold": dreamy_thr,
        "Dreamy Size": dreamy_sz,
        "Dreamy Softness": dreamy_soft,
        "Dreamy Tint": dreamy_tint,
        "03. Highlight Bloom": bloom_on,
        "Bloom Strength": bloom_str,
        "Bloom Threshold": bloom_thr,
        "Bloom Size": bloom_sz,
        "Bloom Tint": bloom_tint,
        "04. Optical Aperture Kernel": ap_on,
        "Aperture Strength": ap_str,
        "Aperture Threshold": ap_thr,
        "Aperture Size": ap_sz,
        "Aperture Blades": ap_blades,
        "Aperture Roundness": ap_round,
        "Aperture Angle": ap_ang,
        "Aperture Ring": ap_ring,
        "Aperture Chroma": ap_chroma,
        "Aperture Tint": ap_tint,
        "05. Anamorphic & Star Streaks": st_on,
        "Streaks Strength": st_str,
        "Streaks Threshold": st_thr,
        "Streaks Count": st_cnt,
        "Streaks Angle": st_ang,
        "Streaks Fade": st_fade,
        "Streaks Color Mod": st_cmod,
        "Streaks Tint": st_tint,
        "06. 35mm Film Halation": hal_on,
        "Halation Strength": hal_str,
        "Halation Threshold": hal_thr,
        "Halation Spread": hal_spr,
        "Halation Color": hal_col,
        "07. Lens Ghosts & Dirt": gh_on,
        "Ghosts Strength": gh_str,
        "Ghosts Threshold": gh_thr,
        "Ghosts Color Mod": gh_cmod,
        "Lens Dirt Strength": dirt_str,
        "Lens Dirt Scale": dirt_scale,
        "08. Camera Lens Optics": opt_on,
        "Lens Softness (px)": soft_px,
        "Lens Distortion": dist,
        "Chromatic Aberration": ca,
        "09. Log Film Color & Density": True,
        "Use AgX Log Space": log_space,
        "Film Density (Subtractive)": density,
        "Split Tone Strength": split,
        "Shadows Tint": sh_tint,
        "Midtones Tint": mid_tint,
        "Highlights Tint": hi_tint,
        "Filmic Contrast": contrast,
        "Shadow Lift (Matte Black)": toe,
        "Saturation": sat,
        "Gamma": gamma,
        "11. Optical Vignette": vig_on,
        "Vignette Strength": vig_str,
        "Vignette Radius": vig_rad,
        "Vignette Softness": vig_soft,
        "Vignette Roundness": vig_round,
        "Vignette Color": vig_col,
        "12. 35mm Grain & Gate Motion": gr_on,
        "Grain Strength": gr_str,
        "Grain Size": gr_sz,
        "Grain Color (Mono/RGB)": gr_col,
        "Animate Grain": gr_anim,
        "Grain Seed": gr_seed,
        "Gate Weave": weave,
        "Film Breath (Flicker)": breath,
        "Micro Sharpen": sharp,
        "Cinema Letterbox": letterbox,
        "Master Mix (Before/After)": 1.0,
    }


PRESETS = {
    "kodak_cinema": _make_preset(),
    "dreamy_gold": _make_preset(
        exposure=0.06, warmth=0.10, tint=0.02,
        dreamy_str=0.40, dreamy_thr=0.68, dreamy_sz=0.82, dreamy_soft=0.52, dreamy_tint=(1.0, 0.93, 0.80, 1.0),
        bloom_str=0.26, bloom_thr=0.98, bloom_sz=0.54, bloom_tint=(1.0, 0.94, 0.82, 1.0),
        ap_on=True, ap_str=0.18, ap_thr=1.15, ap_sz=0.46, ap_blades=6, ap_round=0.35, ap_tint=(1.0, 0.93, 0.80, 1.0),
        st_str=0.20, st_thr=1.20, st_cnt=4, st_ang=math.radians(15.0), st_fade=0.86, st_cmod=0.30, st_tint=(1.0, 0.93, 0.78, 1.0),
        hal_str=0.14, hal_thr=0.95, hal_spr=0.26, hal_col=(1.0, 0.24, 0.05, 1.0),
        gh_on=True, gh_str=0.07, gh_thr=1.40, gh_cmod=0.45, dirt_str=0.10,
        soft_px=0.48, dist=-0.010, ca=0.006,
        density=0.20, split=0.48, sh_tint=(0.988, 0.986, 0.978, 1.0), mid_tint=(1.0, 0.995, 0.978, 1.0), hi_tint=(1.0, 0.978, 0.942, 1.0),
        contrast=0.24, toe=0.20, sat=1.06, gamma=1.02,
        vig_str=0.34, vig_rad=0.62, vig_soft=0.95, vig_round=0.40,
        gr_str=0.18, gr_sz=0.90, gr_col=0.20, sharp=0.10,
    ),
    "moody_teal_orange": _make_preset(
        exposure=-0.06, warmth=-0.03, tint=-0.01,
        dreamy_str=0.24, dreamy_thr=0.80, dreamy_sz=0.70, dreamy_soft=0.35, dreamy_tint=(0.90, 0.96, 1.0, 1.0),
        bloom_str=0.20, bloom_thr=1.05, bloom_sz=0.45, bloom_tint=(1.0, 0.88, 0.72, 1.0),
        st_str=0.28, st_thr=1.10, st_cnt=2, st_fade=0.91, st_cmod=0.22, st_tint=(0.74, 0.92, 1.0, 1.0),
        hal_str=0.18, hal_thr=0.95, hal_spr=0.30, hal_col=(1.0, 0.14, 0.03, 1.0),
        gh_on=True, gh_str=0.10, gh_thr=1.45, gh_cmod=0.50, dirt_str=0.12,
        soft_px=0.30, dist=-0.012, ca=0.007,
        density=0.28, split=0.62, sh_tint=(0.945, 0.988, 1.0, 1.0), mid_tint=(0.992, 0.996, 0.995, 1.0), hi_tint=(1.0, 0.972, 0.925, 1.0),
        contrast=0.38, toe=0.10, sat=1.08, gamma=0.99,
        vig_str=0.45, vig_rad=0.54, vig_soft=0.82, vig_round=0.25,
        gr_str=0.24, gr_sz=1.05, gr_col=0.30, sharp=0.16,
    ),
    "anamorphic_glow": _make_preset(
        exposure=-0.04, warmth=-0.10,
        dreamy_str=0.32, dreamy_thr=0.70, dreamy_sz=0.78, dreamy_soft=0.40, dreamy_tint=(0.86, 0.94, 1.0, 1.0),
        bloom_str=0.24, bloom_thr=0.95, bloom_sz=0.50, bloom_tint=(0.92, 0.97, 1.0, 1.0),
        ap_on=True, ap_str=0.22, ap_thr=1.10, ap_sz=0.52, ap_blades=8, ap_round=0.15, ap_chroma=0.25, ap_tint=(0.86, 0.94, 1.0, 1.0),
        st_str=0.48, st_thr=0.90, st_cnt=2, st_fade=0.93, st_cmod=0.38, st_tint=(0.68, 0.88, 1.0, 1.0),
        hal_str=0.16, hal_thr=0.95, hal_spr=0.28, hal_col=(1.0, 0.14, 0.03, 1.0),
        gh_on=True, gh_str=0.18, gh_thr=1.20, gh_cmod=0.55, dirt_str=0.28, dirt_scale=1.1,
        soft_px=0.35, dist=-0.018, ca=0.009,
        density=0.28, split=0.65, sh_tint=(0.925, 0.975, 1.0, 1.0), mid_tint=(0.985, 0.992, 1.0, 1.0), hi_tint=(1.0, 0.985, 0.960, 1.0),
        contrast=0.36, toe=0.12, sat=1.06, gamma=0.99,
        vig_str=0.44, vig_rad=0.56, vig_soft=0.82, vig_round=0.15,
        gr_str=0.25, gr_sz=1.10, gr_col=0.30, sharp=0.14, letterbox=0.85,
    ),
    "clean_photoreal": _make_preset(
        warmth=0.02,
        dreamy_str=0.10, dreamy_thr=1.10, dreamy_sz=0.60, dreamy_soft=0.25, dreamy_tint=(1.0, 0.98, 0.96, 1.0),
        bloom_str=0.10, bloom_thr=1.40, bloom_sz=0.34, bloom_tint=(1.0, 0.99, 0.98, 1.0),
        st_on=False, st_str=0.06, st_thr=1.80, st_fade=0.84, st_cmod=0.15, st_tint=(1.0, 1.0, 1.0, 1.0),
        hal_on=False, hal_str=0.05, hal_thr=1.50, hal_spr=0.16,
        soft_px=0.22, dist=-0.004, ca=0.003,
        density=0.10, split=0.22, sh_tint=(0.985, 0.992, 1.0, 1.0), mid_tint=(1.0, 0.998, 0.994, 1.0), hi_tint=(1.0, 0.995, 0.985, 1.0),
        contrast=0.18, toe=0.05, sat=1.02, gamma=1.0,
        vig_str=0.22, vig_rad=0.66, vig_soft=0.90, vig_round=0.30,
        gr_str=0.12, gr_sz=0.85, gr_col=0.10, sharp=0.16,
    ),
    "soft_pastel_dream": _make_preset(
        exposure=0.10, warmth=0.12, tint=0.06,
        dreamy_str=0.52, dreamy_thr=0.55, dreamy_sz=0.88, dreamy_soft=0.65, dreamy_tint=(1.0, 0.93, 0.95, 1.0),
        bloom_str=0.24, bloom_thr=0.90, bloom_sz=0.58, bloom_tint=(1.0, 0.95, 0.96, 1.0),
        st_on=False, st_str=0.10, st_thr=1.35, st_cnt=4, st_ang=math.radians(30.0), st_fade=0.84, st_cmod=0.20, st_tint=(1.0, 0.94, 0.96, 1.0),
        hal_str=0.12, hal_thr=1.05, hal_spr=0.26, hal_col=(1.0, 0.25, 0.14, 1.0),
        soft_px=0.65, dist=-0.006, ca=0.004,
        density=0.14, split=0.55, sh_tint=(0.975, 0.970, 0.995, 1.0), mid_tint=(1.0, 0.988, 0.978, 1.0), hi_tint=(1.0, 0.972, 0.950, 1.0),
        contrast=0.12, toe=0.38, sat=0.92, gamma=1.04,
        vig_str=0.26, vig_rad=0.64, vig_soft=1.10, vig_round=0.50,
        gr_str=0.16, gr_sz=0.95, gr_col=0.18, sharp=0.05,
    ),
    "fuji_3513_emerald": _make_preset(
        exposure=0.0, warmth=-0.03, tint=-0.03,
        dreamy_str=0.18, dreamy_thr=0.90, dreamy_sz=0.70, dreamy_soft=0.35, dreamy_tint=(0.95, 1.0, 0.96, 1.0),
        bloom_str=0.14, bloom_thr=1.25, bloom_sz=0.40, bloom_tint=(0.98, 1.0, 0.96, 1.0),
        st_str=0.14, st_thr=1.40, st_cnt=2, st_fade=0.87, st_tint=(0.88, 0.98, 0.96, 1.0),
        hal_str=0.14, hal_thr=1.10, hal_spr=0.24, hal_col=(1.0, 0.18, 0.05, 1.0),
        soft_px=0.30, dist=-0.006, ca=0.005,
        density=0.24, split=0.48, sh_tint=(0.970, 0.996, 0.986, 1.0), mid_tint=(0.994, 1.0, 0.992, 1.0), hi_tint=(1.0, 0.992, 0.972, 1.0),
        contrast=0.30, toe=0.12, sat=1.04, gamma=0.99,
        vig_str=0.32, vig_rad=0.58, vig_soft=0.85, vig_round=0.30,
        gr_str=0.20, gr_sz=0.95, gr_col=0.25, sharp=0.12,
    ),
    "cinestill_800t": _make_preset(
        exposure=-0.05, warmth=-0.22, tint=0.03,
        dreamy_str=0.28, dreamy_thr=0.72, dreamy_sz=0.75, dreamy_soft=0.40, dreamy_tint=(0.88, 0.95, 1.0, 1.0),
        bloom_str=0.22, bloom_thr=1.00, bloom_sz=0.46, bloom_tint=(1.0, 0.90, 0.85, 1.0),
        ap_on=True, ap_str=0.16, ap_thr=1.25, ap_sz=0.44, ap_blades=7, ap_round=0.20, ap_tint=(0.92, 0.96, 1.0, 1.0),
        st_str=0.24, st_thr=1.15, st_cnt=2, st_fade=0.90, st_cmod=0.30, st_tint=(0.78, 0.92, 1.0, 1.0),
        hal_str=0.38, hal_thr=0.78, hal_spr=0.42, hal_col=(1.0, 0.15, 0.02, 1.0),
        gh_on=True, gh_str=0.12, gh_thr=1.35, gh_cmod=0.45, dirt_str=0.18,
        soft_px=0.38, dist=-0.012, ca=0.008,
        density=0.26, split=0.70, sh_tint=(0.920, 0.975, 1.0, 1.0), mid_tint=(0.985, 0.995, 1.0, 1.0), hi_tint=(1.0, 0.975, 0.935, 1.0),
        contrast=0.34, toe=0.16, sat=1.08, gamma=0.99,
        vig_str=0.42, vig_rad=0.54, vig_soft=0.80, vig_round=0.25,
        gr_str=0.28, gr_sz=1.15, gr_col=0.35, sharp=0.11,
    ),
    "kodak_portra_400": _make_preset(
        exposure=0.06, warmth=0.14, tint=0.04,
        dreamy_str=0.26, dreamy_thr=0.80, dreamy_sz=0.76, dreamy_soft=0.45, dreamy_tint=(1.0, 0.95, 0.88, 1.0),
        bloom_str=0.16, bloom_thr=1.15, bloom_sz=0.44, bloom_tint=(1.0, 0.96, 0.90, 1.0),
        st_on=False, st_str=0.08, st_thr=1.50,
        hal_str=0.12, hal_thr=1.10, hal_spr=0.22, hal_col=(1.0, 0.24, 0.06, 1.0),
        soft_px=0.42, dist=-0.005, ca=0.004,
        density=0.20, split=0.58, sh_tint=(0.982, 0.982, 0.975, 1.0), mid_tint=(1.0, 0.990, 0.968, 1.0), hi_tint=(1.0, 0.975, 0.930, 1.0),
        contrast=0.20, toe=0.24, sat=1.03, gamma=1.02,
        vig_str=0.28, vig_rad=0.62, vig_soft=0.95, vig_round=0.40,
        gr_str=0.20, gr_sz=0.95, gr_col=0.22, sharp=0.08,
    ),
    "ilford_hp5_bw": _make_preset(
        exposure=0.02, warmth=0.0, tint=0.0,
        dreamy_str=0.22, dreamy_thr=0.82, dreamy_sz=0.72, dreamy_soft=0.40, dreamy_tint=(1.0, 1.0, 1.0, 1.0),
        bloom_str=0.18, bloom_thr=1.15, bloom_sz=0.44, bloom_tint=(1.0, 1.0, 1.0, 1.0),
        st_on=False, st_str=0.10, st_thr=1.40,
        hal_on=False, hal_str=0.0,
        soft_px=0.35, dist=-0.008, ca=0.0,
        density=0.0, split=0.20, sh_tint=(0.985, 0.985, 0.990, 1.0), mid_tint=(1.0, 1.0, 1.0, 1.0), hi_tint=(1.0, 0.995, 0.985, 1.0),
        contrast=0.46, toe=0.18, sat=0.0, gamma=0.98,
        vig_str=0.45, vig_rad=0.54, vig_soft=0.82, vig_round=0.30,
        gr_str=0.42, gr_sz=1.20, gr_col=0.0, sharp=0.16,
    ),
}

SKIP_SERIALIZE_SOCKETS = {
    "Image",
    "Split Wipe Enable",
    "Wipe Position",
    "Wipe Angle",
    "False Color Check",
}


def apply_preset(scene, preset_key="kodak_cinema"):
    if preset_key.startswith("user::"):
        return load_user_preset(scene, preset_key[6:])
    if preset_key not in PRESETS:
        raise ValueError(f"Unknown preset '{preset_key}'. Valid: {list(PRESETS.keys())}")
    gnode = node_builder.find_master_group_node(scene)
    if gnode is None:
        return False
    values = PRESETS[preset_key]
    for sock_name, val in values.items():
        if sock_name in gnode.inputs:
            gnode.inputs[sock_name].default_value = val
    return True


# ---------------------------------------------------------------------------
# Persistent User Presets (Saved in Blender CONFIG -> Survives Auto-Updates!)
# ---------------------------------------------------------------------------

def get_user_presets_dir():
    cfg = bpy.utils.user_resource("CONFIG")
    pdir = os.path.join(cfg, "cinefilm_realism", "presets")
    os.makedirs(pdir, exist_ok=True)
    return pdir


def _sanitize_preset_name(name):
    cleaned = re.sub(r"[^a-zA-Z0-9_\- ]+", "", str(name)).strip()
    return cleaned or "Custom_Preset"


def list_user_presets():
    pdir = get_user_presets_dir()
    names = []
    try:
        for fn in sorted(os.listdir(pdir)):
            if fn.lower().endswith(".json"):
                names.append(os.path.splitext(fn)[0])
    except OSError:
        pass
    return names


def save_user_preset(scene, name):
    gnode = node_builder.find_master_group_node(scene)
    if gnode is None:
        raise RuntimeError("Node CineFilm belum dibuat di scene.")

    safe_name = _sanitize_preset_name(name)
    filepath = os.path.join(get_user_presets_dir(), f"{safe_name}.json")
    params = {}
    for sock in gnode.inputs:
        if sock.name in SKIP_SERIALIZE_SOCKETS or sock.type == "SHADER":
            continue
        val = sock.default_value
        if sock.type == "RGBA" or hasattr(val, "__len__"):
            params[sock.name] = [float(x) for x in val]
        elif sock.type == "BOOLEAN":
            params[sock.name] = bool(val)
        elif sock.type == "INT":
            params[sock.name] = int(val)
        else:
            params[sock.name] = float(val)

    payload = {
        "schema": 2,
        "name": safe_name,
        "params": params,
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return safe_name, filepath


def load_user_preset(scene, name):
    safe_name = _sanitize_preset_name(name)
    filepath = os.path.join(get_user_presets_dir(), f"{safe_name}.json")
    if not os.path.isfile(filepath):
        return False
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except (json.JSONDecodeError, OSError):
        return False

    params = payload.get("params", {})
    gnode = node_builder.find_master_group_node(scene)
    if gnode is None:
        return False
    for sock_name, val in params.items():
        if sock_name in gnode.inputs:
            sock = gnode.inputs[sock_name]
            if isinstance(val, list):
                sock.default_value = tuple(val)
            else:
                sock.default_value = val
    return True


def delete_user_preset(name):
    safe_name = _sanitize_preset_name(name)
    filepath = os.path.join(get_user_presets_dir(), f"{safe_name}.json")
    if os.path.isfile(filepath):
        os.remove(filepath)
        return True
    return False
