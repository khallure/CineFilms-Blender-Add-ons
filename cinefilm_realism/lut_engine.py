"""Bit-exact GPU Trilinear 3D .cube LUT parser and Compositor sub-group engine."""

import os
import bpy
import numpy as np

LUT_GROUP_NAME = "CineFilm_3D_LUT"
LUT_IMAGE_NAME = "CineFilm_LUT_Texture"
LUT_NODE_NAME = "LUT_Texture_Node"


def parse_cube_lut(filepath):
    """Parse an Adobe .cube 3D (or 1D) LUT file into a packed float32 Hald CLUT array."""
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"File LUT tidak ditemukan: {filepath}")

    title = os.path.splitext(os.path.basename(filepath))[0]
    lut_3d_size = 0
    lut_1d_size = 0
    domain_min = [0.0, 0.0, 0.0]
    domain_max = [1.0, 1.0, 1.0]
    table = []

    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            upper = line.upper()
            if upper.startswith("TITLE"):
                rest = line[5:].strip().strip('"').strip("'")
                if rest:
                    title = rest
                continue
            if upper.startswith("DOMAIN_MIN"):
                parts = line.split()
                if len(parts) >= 4:
                    domain_min = [float(parts[1]), float(parts[2]), float(parts[3])]
                continue
            if upper.startswith("DOMAIN_MAX"):
                parts = line.split()
                if len(parts) >= 4:
                    domain_max = [float(parts[1]), float(parts[2]), float(parts[3])]
                continue
            if upper.startswith("LUT_3D_SIZE"):
                lut_3d_size = int(line.split()[1])
                continue
            if upper.startswith("LUT_1D_SIZE"):
                lut_1d_size = int(line.split()[1])
                continue
            if upper.startswith("LUT_1D_INPUT_RANGE") or upper.startswith("LUT_3D_INPUT_RANGE"):
                continue

            parts = line.split()
            if len(parts) >= 3:
                try:
                    table.append([float(parts[0]), float(parts[1]), float(parts[2])])
                except ValueError:
                    continue

    if lut_3d_size > 1:
        expected = lut_3d_size ** 3
        if len(table) != expected:
            raise ValueError(
                f"Jumlah data LUT tidak sesuai: butuh {expected} baris untuk ukuran {lut_3d_size}x{lut_3d_size}x{lut_3d_size}, "
                f"tetapi ditemukan {len(table)}."
            )
        lut_size = lut_3d_size
        arr3 = np.asarray(table, dtype=np.float32).reshape((lut_size, lut_size, lut_size, 3))
        # Adobe .cube ordering: Red fastest, then Green, then Blue -> shape (B, G, R, 3)
        # Hald CLUT texture layout: height = D (y = G), width = D*D (x = B * D + R)
        hald_rgb = np.transpose(arr3, (1, 0, 2, 3)).reshape((lut_size, lut_size * lut_size, 3))
    elif lut_1d_size > 1:
        if len(table) != lut_1d_size:
            raise ValueError(f"Jumlah data LUT 1D tidak sesuai: butuh {lut_1d_size}, ditemukan {len(table)}.")
        lut_size = 33
        arr1 = np.asarray(table, dtype=np.float32)
        xs_src = np.linspace(0.0, 1.0, lut_1d_size, dtype=np.float32)
        xs_dst = np.linspace(0.0, 1.0, lut_size, dtype=np.float32)
        r_curve = np.interp(xs_dst, xs_src, arr1[:, 0])
        g_curve = np.interp(xs_dst, xs_src, arr1[:, 1])
        b_curve = np.interp(xs_dst, xs_src, arr1[:, 2])
        hald_rgb = np.zeros((lut_size, lut_size * lut_size, 3), dtype=np.float32)
        for b_idx in range(lut_size):
            for g_idx in range(lut_size):
                hald_rgb[g_idx, b_idx * lut_size : (b_idx + 1) * lut_size, 0] = r_curve
                hald_rgb[g_idx, b_idx * lut_size : (b_idx + 1) * lut_size, 1] = g_curve[g_idx]
                hald_rgb[g_idx, b_idx * lut_size : (b_idx + 1) * lut_size, 2] = b_curve[b_idx]
    else:
        raise ValueError("Header LUT_3D_SIZE atau LUT_1D_SIZE tidak ditemukan di file .cube.")

    rgba = np.ones((lut_size, lut_size * lut_size, 4), dtype=np.float32)
    rgba[:, :, :3] = hald_rgb
    return rgba, lut_size, domain_min, domain_max, title


def _write_packed_lut_image(rgba_array, lut_size, image_name=LUT_IMAGE_NAME):
    """Create or replace a packed float32 Blender Image containing the 2D-packed 3D LUT."""
    target_w = lut_size * lut_size
    target_h = lut_size
    img = bpy.data.images.get(image_name)
    if img is not None and (img.size[0] != target_w or img.size[1] != target_h or not img.is_float):
        bpy.data.images.remove(img)
        img = None
    if img is None:
        img = bpy.data.images.new(image_name, width=target_w, height=target_h, alpha=True, float_buffer=True)

    img.use_fake_user = True
    img.pixels.foreach_set(np.ascontiguousarray(rgba_array, dtype=np.float32).ravel())
    # CRITICAL for Blender 5.3 CompositorNodeMapUV: generated float images must be packed & Non-Color
    img.pack()
    img.colorspace_settings.name = "Non-Color"
    return img


def build_identity_lut_image(size=17, image_name=LUT_IMAGE_NAME):
    """Build a neutral identity 3D LUT image so LUT Strength > 0 without a loaded file is a clean no-op."""
    existing = bpy.data.images.get(image_name)
    if existing is not None and existing.packed_file is not None and existing.size[0] > 0:
        existing.colorspace_settings.name = "Non-Color"
        return existing

    grid = np.linspace(0.0, 1.0, size, dtype=np.float32)
    rgba = np.ones((size, size * size, 4), dtype=np.float32)
    for b_idx in range(size):
        for g_idx in range(size):
            x0 = b_idx * size
            rgba[g_idx, x0 : x0 + size, 0] = grid
            rgba[g_idx, x0 : x0 + size, 1] = grid[g_idx]
            rgba[g_idx, x0 : x0 + size, 2] = grid[b_idx]
    return _write_packed_lut_image(rgba, size, image_name=image_name)


def load_cube_lut_into_image(filepath, image_name=LUT_IMAGE_NAME):
    """Load a .cube file into the packed LUT image data-block and update LUT nodes."""
    rgba, lut_size, domain_min, domain_max, title = parse_cube_lut(filepath)
    img = _write_packed_lut_image(rgba, lut_size, image_name=image_name)

    lut_nt = bpy.data.node_groups.get(LUT_GROUP_NAME)
    if lut_nt is not None:
        tex_node = lut_nt.nodes.get(LUT_NODE_NAME)
        if tex_node is not None:
            tex_node.image = img

    return img, lut_size, domain_min, domain_max, title


def reset_lut_to_identity(image_name=LUT_IMAGE_NAME):
    """Reset the LUT image back to a clean 17^3 identity cube."""
    existing = bpy.data.images.get(image_name)
    if existing is not None:
        bpy.data.images.remove(existing)
    img = build_identity_lut_image(size=17, image_name=image_name)
    lut_nt = bpy.data.node_groups.get(LUT_GROUP_NAME)
    if lut_nt is not None:
        tex_node = lut_nt.nodes.get(LUT_NODE_NAME)
        if tex_node is not None:
            tex_node.image = img
    return img, 17


def _math(nt, op, a=None, b=None, va=0.0, vb=0.0, loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.location = loc
    n.inputs[0].default_value = va
    n.inputs[1].default_value = vb
    if a is not None:
        nt.links.new(a, n.inputs[0])
    if b is not None:
        nt.links.new(b, n.inputs[1])
    return n.outputs[0]


def _clamp01(nt, sock, loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeClamp")
    n.location = loc
    n.inputs["Min"].default_value = 0.0
    n.inputs["Max"].default_value = 1.0
    nt.links.new(sock, n.inputs["Value"])
    return n.outputs["Result"]


def _combine_uv(nt, u_sock, v_sock, loc=(0, 0)):
    c = nt.nodes.new("ShaderNodeCombineXYZ")
    c.location = loc
    # CRITICAL in Blender 5.3 CompositorNodeMapUV: Z must be 1.0 (Z=0.0 renders black)
    c.inputs["Z"].default_value = 1.0
    nt.links.new(u_sock, c.inputs["X"])
    nt.links.new(v_sock, c.inputs["Y"])
    return c.outputs["Vector"]


def _get_socket(node, identifier, is_output=False):
    coll = node.outputs if is_output else node.inputs
    for s in coll:
        if s.identifier == identifier:
            return s
    return coll[identifier]


def build_lut_subgroup(rebuild=True):
    """Build or return the GPU trilinear CineFilm_3D_LUT CompositorNodeTree."""
    existing = bpy.data.node_groups.get(LUT_GROUP_NAME)
    if existing is not None:
        if not rebuild:
            return existing
        nt = existing
        nt.nodes.clear()
        nt.interface.clear()
    else:
        nt = bpy.data.node_groups.new(LUT_GROUP_NAME, "CompositorNodeTree")

    nt.use_fake_user = True
    nt.interface.new_socket(name="Image", in_out="INPUT", socket_type="NodeSocketColor")
    s_str = nt.interface.new_socket(name="LUT Strength", in_out="INPUT", socket_type="NodeSocketFloat")
    s_str.default_value = 0.0
    s_str.min_value = 0.0
    s_str.max_value = 1.0
    s_str.subtype = "FACTOR"

    s_size = nt.interface.new_socket(name="LUT Size", in_out="INPUT", socket_type="NodeSocketFloat")
    s_size.default_value = 17.0
    s_size.min_value = 2.0
    s_size.max_value = 128.0

    s_log = nt.interface.new_socket(name="LUT Log Space (AgX Log)", in_out="INPUT", socket_type="NodeSocketBool")
    s_log.default_value = True

    nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    gin = nt.nodes.new("NodeGroupInput")
    gin.location = (-1400, 0)
    gout = nt.nodes.new("NodeGroupOutput")
    gout.location = (1150, 0)

    lut_img = build_identity_lut_image(size=17)
    tex_node = nt.nodes.new("CompositorNodeImage")
    tex_node.name = LUT_NODE_NAME
    tex_node.label = "3D LUT Texture"
    tex_node.image = lut_img
    tex_node.location = (-200, 420)

    # Optional AgX Log encode before sampling LUT
    to_log = nt.nodes.new("CompositorNodeConvertColorSpace")
    to_log.from_color_space = "Linear Rec.709"
    to_log.to_color_space = "AgX Log"
    to_log.location = (-1160, 120)
    nt.links.new(gin.outputs["Image"], to_log.inputs["Image"])

    sw_in = nt.nodes.new("CompositorNodeSwitch")
    sw_in.location = (-960, 0)
    nt.links.new(gin.outputs["LUT Log Space (AgX Log)"], sw_in.inputs["Switch"])
    nt.links.new(gin.outputs["Image"], sw_in.inputs["Off"])
    nt.links.new(to_log.outputs["Image"], sw_in.inputs["On"])

    sep = nt.nodes.new("CompositorNodeSeparateColor")
    sep.location = (-780, 0)
    nt.links.new(sw_in.outputs["Image"], sep.inputs["Image"])

    r_c = _clamp01(nt, sep.outputs["Red"], loc=(-600, 140))
    g_c = _clamp01(nt, sep.outputs["Green"], loc=(-600, 0))
    b_c = _clamp01(nt, sep.outputs["Blue"], loc=(-600, -140))

    d_sock = gin.outputs["LUT Size"]
    dm1 = _math(nt, "SUBTRACT", a=d_sock, vb=1.0, loc=(-600, -320))
    d2 = _math(nt, "MULTIPLY", a=d_sock, b=d_sock, loc=(-600, -480))

    b_f = _math(nt, "MULTIPLY", a=b_c, b=dm1, loc=(-400, -140))
    b0 = _math(nt, "FLOOR", a=b_f, loc=(-240, -140))
    b1_raw = _math(nt, "ADD", a=b0, vb=1.0, loc=(-80, -240))
    b1 = _math(nt, "MINIMUM", a=b1_raw, b=dm1, loc=(80, -240))
    b_frac = _math(nt, "SUBTRACT", a=b_f, b=b0, loc=(-80, -60))

    r_px = _math(nt, "ADD", a=_math(nt, "MULTIPLY", a=r_c, b=dm1, loc=(-400, 140)), vb=0.5, loc=(-240, 140))
    v_coord = _math(
        nt,
        "DIVIDE",
        a=_math(nt, "ADD", a=_math(nt, "MULTIPLY", a=g_c, b=dm1, loc=(-400, 0)), vb=0.5, loc=(-240, 0)),
        b=d_sock,
        loc=(-80, 40),
    )

    u0 = _math(
        nt,
        "DIVIDE",
        a=_math(nt, "ADD", a=_math(nt, "MULTIPLY", a=b0, b=d_sock, loc=(-80, -400)), b=r_px, loc=(80, -380)),
        b=d2,
        loc=(240, -340),
    )
    u1 = _math(
        nt,
        "DIVIDE",
        a=_math(nt, "ADD", a=_math(nt, "MULTIPLY", a=b1, b=d_sock, loc=(-80, -540)), b=r_px, loc=(80, -540)),
        b=d2,
        loc=(240, -500),
    )

    uv0 = _combine_uv(nt, u0, v_coord, loc=(380, 180))
    uv1 = _combine_uv(nt, u1, v_coord, loc=(380, -40))

    muv0 = nt.nodes.new("CompositorNodeMapUV")
    muv0.location = (540, 220)
    muv0.inputs["Interpolation"].default_value = "Bilinear"
    nt.links.new(tex_node.outputs["Image"], muv0.inputs["Image"])
    nt.links.new(uv0, muv0.inputs["UV"])

    muv1 = nt.nodes.new("CompositorNodeMapUV")
    muv1.location = (540, -40)
    muv1.inputs["Interpolation"].default_value = "Bilinear"
    nt.links.new(tex_node.outputs["Image"], muv1.inputs["Image"])
    nt.links.new(uv1, muv1.inputs["UV"])

    mix_b = nt.nodes.new("ShaderNodeMix")
    mix_b.data_type = "RGBA"
    mix_b.clamp_result = False
    mix_b.clamp_factor = True
    mix_b.location = (720, 80)
    nt.links.new(b_frac, _get_socket(mix_b, "Factor_Float"))
    nt.links.new(muv0.outputs["Image"], _get_socket(mix_b, "A_Color"))
    nt.links.new(muv1.outputs["Image"], _get_socket(mix_b, "B_Color"))
    lut_sampled = _get_socket(mix_b, "Result_Color", is_output=True)

    # Convert back from AgX Log -> Linear Rec.709 when LUT Log Space is enabled
    from_log = nt.nodes.new("CompositorNodeConvertColorSpace")
    from_log.from_color_space = "AgX Log"
    from_log.to_color_space = "Linear Rec.709"
    from_log.location = (720, -140)
    nt.links.new(lut_sampled, from_log.inputs["Image"])

    sw_out = nt.nodes.new("CompositorNodeSwitch")
    sw_out.location = (880, 0)
    nt.links.new(gin.outputs["LUT Log Space (AgX Log)"], sw_out.inputs["Switch"])
    nt.links.new(lut_sampled, sw_out.inputs["Off"])
    nt.links.new(from_log.outputs["Image"], sw_out.inputs["On"])

    # Blend original vs LUT result by LUT Strength
    mix_final = nt.nodes.new("ShaderNodeMix")
    mix_final.data_type = "RGBA"
    mix_final.clamp_result = False
    mix_final.clamp_factor = True
    mix_final.location = (1000, 120)
    nt.links.new(gin.outputs["LUT Strength"], _get_socket(mix_final, "Factor_Float"))
    nt.links.new(gin.outputs["Image"], _get_socket(mix_final, "A_Color"))
    nt.links.new(sw_out.outputs["Image"], _get_socket(mix_final, "B_Color"))

    nt.links.new(_get_socket(mix_final, "Result_Color", is_output=True), gout.inputs["Image"])
    return nt
