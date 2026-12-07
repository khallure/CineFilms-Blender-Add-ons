# Panduan Pakai CineFilm Realism Compositor (`v2.0.0` · khallure studios)

Extension resmi untuk **Blender 5.0+** (teruji di **Blender 5.3.0**) yang mengubah render 3D maupun gambar jadi (PNG/JPG/EXR) agar terasa seperti **rekaman film kamera bioskop sungguhan** — lengkap dengan **Log-Space color science**, **3D LUT (`.cube`)**, **Aperture Kernel**, **False Color**, dan **Auto-Update 1-Klik langsung di dalam Blender**.

---

## 1. Cara Pakai & Auto-Update (Tanpa Uninstall!)

Add-on versi **`v2.0.0`** sekarang berbentuk **Blender Extension** resmi (`cinefilm_realism`), jadi ke depannya kamu **tidak perlu lagi uninstall lalu install ulang** setiap kali ada pembaruan!

### Cara Update Otomatis di Dalam Blender:
1. Tekan **`N`** di **3D Viewport**, **Compositor**, atau **Image Editor**, lalu buka tab **`CineFilm`**.
2. Buka bagian paling bawah: **`6. Auto-Update (v2.0.0)`**.
3. Klik **`Cek Update`** → lalu **`Update Sekarang`** *(atau pilih **`Via Repo Lokal`** jika ingin sinkron cepat dari folder Git di PC-mu tanpa internet, atau **`Via GitHub`** jika internet & `Allow Online Access` di Preferences Blender sudah aktif)*.
4. Tunggu 1–2 detik — file add-on akan otomatis diperbarui dan dimuat ulang. Semua **User Preset** buatanmu tersimpan aman di folder profil Blender sehingga tidak akan terhapus!

### Jika Ingin Menjalankan Cepat via Tab Scripting:
Kamu juga masih bisa membuka [CineFilm_Realism_Compositor.py](CineFilm_Realism_Compositor.py) di tab **Scripting** lalu klik **Run Script (`▶`)**.

---

## 2. Alur Kerja Dasar

### Mode A — Untuk Scene 3D Langsung (Cycles / EEVEE)
1. Di bagian **1. Setup & Sumber Gambar**, klik **`Build / Reset`** *(atau klik **`Insert (Keep)`** jika kamu sudah punya susunan node sendiri di scene dan tidak mau node lamamu terhapus)*.
2. Pilih profil warna di baris **`Color:`**:
   - **`AgX`** *(Disarankan)* — paling natural untuk render 3D filmik agar cahaya terang tidak gosong atau jadi neon norak.
   - **`ACES 2`** — standar industri film/VFX lintas aplikasi.
   - **`PBR`** *(Khronos PBR Neutral)* — paling cocok untuk produk/iklan komersial yang warna mereknya wajib akurat 100%.
3. Nyalakan **`Live 3D: Cam`** supaya efek film langsung terlihat saat kamu melihat lewat kamera (`Numpad 0`), atau tekan **`F12`** untuk render akhir.

### Mode B — Untuk Gambar Jadi (PNG / JPG / EXR)
1. Klik **`Load Image`** lalu pilih gambar kamu.
2. Add-on otomatis menyamakan resolusi, mengaktifkan mode **`Standard + LDR Image Mode`** *(khusus PNG/JPG agar bloom, streaks & halation tetap menyala indah)* atau **`AgX`** *(untuk file EXR/HDR 32-bit)*.

---

## 3. Fitur-Fitur Baru di `v2.0.0`

### A. 10 Preset Film Bioskop + Simpan Preset Sendiri
Buka bagian **2. Preset Film**:
- **Kodak 2383 Warm Cinema** · **Dreamy Golden Commercial** · **Moody Teal & Orange** · **Anamorphic Night & Glow** · **Clean Photoreal Studio** · **Soft Pastel Film Dream**
- **Fujifilm 3513 Emerald Cinema** *(Baru)* — warna hijau-emerald sejuk khas film Jepang.
- **CineStill 800T Night Halation** *(Baru)* — nuansa malam tungsten dengan aura merah halation kuat di sekitar lampu.
- **Kodak Portra 400 Editorial** *(Baru)* — warna hangat lembut, sangat cocok untuk potret & produk editorial.
- **Ilford HP5 Classic B&W** *(Baru)* — hitam-putih klasik dengan kontras perak & grain 400-speed ekspresif.
- Klik tombol **`Save`** di baris *User Presets* untuk menyimpan racikan slider kamu sendiri (tersimpan permanen ke file `.json`).

### B. Custom 3D LUT Loader (`.cube`)
Punya file LUT `.cube` favorit (dari DaVinci Resolve / Premiere / kamera)?
1. Di bagian **3. Custom 3D LUT (`.cube`)**, klik **`Load .cube LUT`** dan pilih file `.cube`-mu.
2. Atur kekuatan efek lewat slider **`LUT Strength`**, dan pilih **`LUT Log Space (AgX Log)`** (nyalakan jika LUT-mu dirancang untuk kamera Log, atau matikan jika LUT-mu untuk Rec.709/sRGB standar).

### C. Alat Inspeksi Sinematografer & Performa
Di bagian **4. Kontrol Cepat & Inspeksi**:
- **`A/B`**: Kedip bolak-balik Before (asli) vs After (hasil CineFilm).
- **`Split Wipe`**: Menampilkan garis pembelah layar kiri = Asli, kanan = Hasil CineFilm *(bisa digeser posisinya atau diputar sudutnya)*.
- **`False Color`**: Mengubah layar sementara menjadi peta warna pengukur cahaya ala kamera bioskop ARRI:
  - *Ungu/Biru tua* = terlalu gelap/hilang detail
  - *Abu-abu / Hijau / Pink* = area tengah & tone kulit ideal
  - *Kuning / Merah menyala* = terlalu terang / nyaris pecah (*overexposed*)
- **`Draft (Fast)` vs `Final (High)`**: Pakai **Draft** supaya preview viewport ringan saat utak-atik cahaya, lalu pindahkan ke **Final** sebelum render akhir!

---

## 4. Ringkasan 14 Tahap di Node `CineFilm Realism Master`

1. **01. Exposure & White Balance** — Eksposur, hangat/dingin (Kelvin), tint hijau-magenta, dan LDR Highlight Knee.
2. **02. Dreamy Glow (Pro-Mist)** — Pendar cahaya lembut ala filter kaca *Black Pro-Mist*.
3. **03. Highlight Bloom** — Pendar rapat di titik cahaya paling terang.
4. **04. Optical Aperture Kernel** *(Baru)* — Bloom yang meniru bentuk bilah lubang lensa asli (*Bokeh Kernel* 3–12 bilah).
5. **05. Anamorphic & Star Streaks** — Garis cahaya horizontal bioskop (`Count = 2`) atau bintang (`4–16`).
6. **06. 35mm Film Halation** *(Upgrade)* — Aura dua lapis (inti oranye + pendaran merah tua emulsi film 35mm).
7. **07. Lens Ghosts & Dirt** *(Upgrade)* — Pantulan kaca lensa internal + debu optik halus yang hanya menyala saat tersorot cahaya terang.
8. **08. Camera Lens Optics** — Kelembutan lensa mikro, lengkungan optik, dan geseran warna pinggir (*chromatic aberration*).
9. **09. Log Film Color & Density** *(Upgrade)* — Mengolah warna di ruang logaritmik **`AgX Log`** + **Film Density CMY** *(membuat warna makin pekat & dalam layaknya tinta film asli, bukan makin silau seperti neon digital)* + Split Tone + Kurva S + Matte Black Toe.
10. **10. Custom 3D LUT (`.cube`)** *(Baru)* — Menjalankan file `.cube` 3D LUT dengan interpolasi halus di GPU.
11. **11. Optical Vignette** — Penggelapan tepi yang aman di rasio landscape (`16:9`) maupun vertikal (`9:16`).
12. **12. 35mm Grain & Gate Motion** *(Upgrade)* — 100% memakai **`SceneTime`** bawaan Blender 5.3 (**bebas Python driver**, anti-blokir render farm) dengan butiran multi-skala, **Gate Weave** *(goyangan mikro proyektor)*, dan **Film Breath** *(kedipan exposure organik antar frame)*.
13. **13. Micro Sharpen & Letterbox** *(Baru)* — Penajaman detail halus + bar hitam sinema (`1.85:1` / `2.39:1 Cinemascope`).
14. **14. Master Mix, Wipe & False Color** *(Baru)* — Master Blend, Split-Screen Wipe, False Color, dan pengembalian alpha asli.
