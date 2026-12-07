# CineFilm Realism Compositor (`v1.1.0`)

A single-file, zero-dependency **Blender 5.0+** (verified on **Blender 5.3.0**) compositor add-on & script that gives 3D renders and already-rendered images (`PNG` / `JPG` / `EXR`) a rich, controllable **35mm film look** — combining exposure/white balance, Pro-Mist dreamy glow, highlight bloom, anamorphic & star streaks, 35mm film halation, lens ghosts, optical lens imperfections, film color grading, optical vignette, and animated 35mm film grain.

> **Panduan Bahasa Indonesia:** Baca panduan lengkap beserta kamus semua slider di [`CARA_PAKAI.md`](CARA_PAKAI.md).

---

## Installation

### Option 1: Install Permanently as a Blender Add-on (Recommended)
1. Download [`CineFilm_Realism_Compositor.py`](CineFilm_Realism_Compositor.py).
2. Open **Blender 5.0+** → **Edit → Preferences → Add-ons**.
3. Click the top-right dropdown (`▾`) → **Install from Disk...**.
4. Select `CineFilm_Realism_Compositor.py`, then enable **Compositing: CineFilm Realism Compositor**.
5. Press **`N`** in the **3D Viewport**, **Compositor**, or **Image Editor** and open the **`CineFilm`** tab.

### Option 2: Quick Run via Scripting Tab
1. Open Blender's **Scripting** workspace.
2. Open `CineFilm_Realism_Compositor.py` and click **Run Script (`▶`)**.
3. Press **`N`** in the **3D Viewport**, **Compositor**, or **Image Editor** and select the **`CineFilm`** tab.

---

## Key Features

### 11 Collapsible Modular Stages
Every stage lives inside the `CineFilm_Realism_Master` node group and has its own **ON/OFF** panel toggle:

1. **01. Exposure & White Balance** — Pre-grade exposure, warmth (`-Cool / +Warm`), tint (`-Green / +Magenta`), plus **LDR Image Mode (`PNG`/`JPG`)** for highlight-knee glare tapping without clipping.
2. **02. Dreamy Glow (Pro-Mist)** — Soft, organic Black Pro-Mist-style halation around bright highlights.
3. **03. Highlight Bloom** — Tight specular bloom for lights, emissive materials, and metallic glints.
4. **04. Anamorphic & Star Streaks** — Cinema horizontal flares (`Streaks Count = 2`, `0°`) or 4/6-point star bursts.
5. **05. 35mm Film Halation** — Classic red-orange emulsion glow around high-contrast bright edges.
6. **06. Lens Ghosts** — Subtle internal lens reflections opposite bright light sources.
7. **07. Camera Lens Optics** — Micro softness, subtle barrel distortion, and edge chromatic aberration.
8. **08. Film Color Grade** — Lift/Gamma/Gain split toning, smooth S-curve filmic contrast, shadow-only matte black toe lift, saturation, and gamma.
9. **09. Optical Vignette** — Aspect-independent edge falloff with adjustable elliptical-to-circular roundness.
10. **10. 35mm Film Grain** — Luminance-weighted 4D film grain with optional per-frame animation (`#frame * 0.371`).
11. **11. Micro Sharpen & Master** — Diamond sharpen detail recovery, Before/After **Master Mix**, and original alpha restoration.

### 6 Curated Cinema Presets
- **Kodak 2383 Warm Cinema** — Balanced theatrical print look: warm natural contrast, fine grain, subtle halation.
- **Dreamy Golden Commercial** — Luxury commercial glow with golden Pro-Mist, bloom, and 4-point star streaks.
- **Moody Teal & Orange** — Deep teal shadows, warm highlights, and wide anamorphic streaks.
- **Anamorphic Night & Glow** — Strong horizontal cinema flares, lens ghosts, and night halation.
- **Clean Photoreal Studio** — Natural camera optics without shifting brand or product colors.
- **Soft Pastel Film Dream** — Gentle matte blacks, misty bloom, and soft nostalgic pastel tones.

### Dual Workflow (3D HDR & External Images)
- **3D Render (`AgX`)**: Directly grades linear HDR render layers with optional live camera viewport compositing.
- **External Image (`PNG` / `JPG` / `EXR`)**: Load any image in one click — automatically syncs render resolution, switches the input source, and selects `Standard` + `LDR Image Mode` (for PNG/JPG) or `AgX` (for 32-bit EXR/HDR).

---

## Visual QA Previews

### 3D Linear HDR (`AgX`) Before / After
![3D HDR Before and After](preview_verify/QA_B_3D_HDR_BeforeAfter.png)

### Rendered Image (`PNG` LDR Mode) Before / After
![Rendered Image Before and After](preview_verify/QA_A_RealRender_BeforeAfter.png)

---

## Repository Structure

| Path | Description |
|---|---|
| [`CineFilm_Realism_Compositor.py`](CineFilm_Realism_Compositor.py) | Main Blender 5.0+ add-on and compositor node-group builder script |
| [`CARA_PAKAI.md`](CARA_PAKAI.md) | Complete Bahasa Indonesia usage guide & slider reference |
| [`preview_verify/`](preview_verify/) | Before/After visual QA comparison sheets |

---

## Changelog

- **v1.1.0**
  - Registered the `CineFilm` N-panel across **3D Viewport**, **Compositor**, and **Image Editor**.
  - Added clean add-on re-registration guards (`_safe_unregister_existing`) aligned with RNA `bl_idname` classes.
  - Added `LDR Image Mode (PNG/JPG)` non-destructive highlight-knee tap for realistic glare on 8-bit renders.
  - Verified on **Blender 5.3.0** with zero deprecation warnings.
