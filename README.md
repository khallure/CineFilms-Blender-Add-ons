# CineFilm Realism Compositor (`v2.0.0`)

**by khallure studios**

An official **Blender 5.0+** Extension (verified on **Blender 5.3.0**) and quick-run compositor suite that brings **photochemical 35mm film physics, optical camera artifacts, GPU 3D `.cube` LUTs, and built-in zero-reinstall Auto-Update** to both linear HDR 3D renders and already-rendered images (`PNG` / `JPG` / `EXR`).

> **Panduan Bahasa Indonesia:** Baca panduan lengkap + penjelasan awam setiap fitur di [`CARA_PAKAI.md`](CARA_PAKAI.md).

---

## Installation & Zero-Reinstall Auto-Update

### Option 1: Install as Official Blender 5.x Extension (Recommended)
1. Download `cinefilm_realism-2.0.0.zip` from **Releases** (or build locally with `python build_extension.py`).
2. In **Blender 5.0+**: **Edit → Preferences → Get Extensions** → click `▾` → **Install from Disk...** → select `cinefilm_realism-2.0.0.zip`.
3. Press **`N`** in the **3D Viewport**, **Compositor**, or **Image Editor** and open the **`CineFilm`** tab.

### Built-In Auto-Update (No Uninstall Needed!)
Inside the **`CineFilm`** panel (Section **6. Auto-Update**) or **Edit → Preferences → Add-ons → CineFilm Realism Compositor**:
- **Via GitHub:** Click **Check Update** → **Update Now (1-Click)** to download & overwrite files in place directly from `khallure/CineFilms-Blender-Add-ons` *(requires `Preferences → System → Network → Allow Online Access`; supports Private repos via optional Personal Access Token)*.
- **Via Local Repo Sync:** Point `Folder Repo Lokal` to your local clone of this repo and click **Via Repo Lokal** to sync updates offline in 1 click without ever uninstalling.
- **Persistent User Presets:** Custom presets saved as JSON live safely inside Blender's `CONFIG/cinefilm_realism/presets/` directory and **survive all updates**.

### Option 2: Quick Run via Scripting Tab
Open [`CineFilm_Realism_Compositor.py`](CineFilm_Realism_Compositor.py) inside Blender's **Scripting** workspace and click **Run Script (`▶`)**.

---

## What's New in `v2.0.0`

### 14 Modular Photochemical Stages (`CineFilm_Realism_Master`)
1. **01. Exposure & White Balance** — Pre-grade exposure, Kelvin warmth, magenta/green tint, and non-destructive **LDR Image Mode (`PNG`/`JPG`)** highlight knee for crisp glare on 8-bit renders.
2. **02. Dreamy Glow (Pro-Mist)** — Black Pro-Mist soft optical halation.
3. **03. Highlight Bloom** — Tight specular & practical light bloom.
4. **04. Optical Aperture Kernel *(NEW)*** — Blender 5.x **Kernel Glare** driven by `CompositorNodeBokehImage` (adjustable blades, roundness, catadioptric ring, and chromatic shift).
5. **05. Anamorphic & Star Streaks** — Horizontal cinema flares or 4–16 point stars.
6. **06. 35mm Film Halation *(UPGRADED)*** — Dual-layer red-emulsion scatter (warm orange core + deep crimson outer bounce).
7. **07. Lens Ghosts & Dirt *(UPGRADED)*** — Internal lens ghosts + highlight-masked procedural Voronoi optical lens dust.
8. **08. Camera Lens Optics** — Micro Gaussian softness, radial barrel/pincushion distortion, and edge chromatic aberration.
9. **09. Log Film Color & Density *(UPGRADED)*** — Grades inside **`AgX Log`** space with **Subtractive CMY Film Density**, Split-Tone LGG, smooth S-curve, shadow-only Matte Toe Lift, Saturation, and Gamma.
10. **10. Custom 3D `.cube` LUT Loader *(NEW)*** — Built-in zero-dependency `.cube` parser + bit-exact GPU trilinear interpolation sub-group (`CineFilm_3D_LUT`) with `LUT Strength` and optional `AgX Log` mapping.
11. **11. Optical Vignette** — Resolution & aspect-independent elliptical-to-circular edge falloff.
12. **12. 35mm Grain & Gate Motion *(UPGRADED)*** — Powered 100% by native **`CompositorNodeSceneTime`** (**zero Python drivers**, render-farm safe): multi-scale clumped RGB film grain, **Gate Weave**, and **Film Breath (Flicker)**.
13. **13. Micro Sharpen & Letterbox *(NEW)*** — Diamond micro-sharpen + adjustable cinema letterbox (`1.85:1`, `2.39:1` Cinemascope).
14. **14. Master Mix, Wipe & False Color *(NEW)*** — Before/After **Master Mix**, interactive **Split-Screen Wipe**, and **ARRI-style False Color Exposure Monitor**.

### 10 Curated Built-In Film Presets + JSON User Presets
- `Kodak 2383 Warm Cinema`
- `Dreamy Golden Commercial`
- `Moody Teal & Orange`
- `Anamorphic Night & Glow`
- `Clean Photoreal Studio`
- `Soft Pastel Film Dream`
- `Fujifilm 3513 Emerald Cinema` *(NEW)*
- `CineStill 800T Night Halation` *(NEW)*
- `Kodak Portra 400 Editorial` *(NEW)*
- `Ilford HP5 Classic B&W` *(NEW)*

### Pro Workflow Tools
- **Non-Destructive `Insert (Keep)` Mode:** Inject `CineFilm_Realism_Master` before `Group Output` without erasing your existing compositor tree.
- **Quick Color Management Switcher:** One-click switching between **`AgX`**, **`ACES 2.0`**, **`Khronos PBR Neutral`**, and **`Standard (LDR)`**.
- **`Draft (Fast)` vs `Final (High)` Quality Mode:** Instant switch across all Glare nodes.

---

## Visual QA Previews

### 3D Linear HDR (`AgX`) — Original vs Kodak 2383 vs Fuji 3513 Emerald vs Ilford HP5 B&W
![3D HDR Before and After](preview_verify/QA_B_3D_HDR_BeforeAfter.png)

### v2.0 Features Showcase — Split Wipe | False Color | Aperture Kernel & Lens Dirt | Custom `.cube` LUT & 2.39:1 Letterbox
![v2.0 Features Showcase](preview_verify/QA_C_v2_Features_Showcase.png)

### Rendered Image (`PNG` LDR Mode) — Original vs Kodak 2383 vs Dreamy Gold vs CineStill 800T
![Rendered Image Before and After](preview_verify/QA_A_RealRender_BeforeAfter.png)

---

## Repository Structure

| Path | Description |
|---|---|
| [`cinefilm_realism/`](cinefilm_realism/) | Official Blender 5.x Extension package (`blender_manifest.toml`, nodes, LUT engine, presets, auto-updater, UI) |
| [`CineFilm_Realism_Compositor.py`](CineFilm_Realism_Compositor.py) | Quick-run launcher for Blender's Scripting tab |
| [`build_extension.py`](build_extension.py) | Local Extension validator, `.zip` builder & `index.json` generator |
| [`.github/workflows/release.yml`](.github/workflows/release.yml) | Automated GitHub Release Extension packager on `v*` tags |
| [`CARA_PAKAI.md`](CARA_PAKAI.md) | Complete Bahasa Indonesia usage guide |
| [`preview_verify/`](preview_verify/) | Before/After & feature showcase visual QA contact sheets |
