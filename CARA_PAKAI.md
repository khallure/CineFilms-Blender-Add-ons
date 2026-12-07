# Panduan Pakai CineFilm Realism Compositor (Blender 5.3+)

Skrip [CineFilm_Realism_Compositor.py](CineFilm_Realism_Compositor.py) mengubah render 3D atau gambar jadi (PNG/JPG/EXR) agar terasa seperti **rekaman kamera film sungguhan** (*cinema look*) dengan kontrol penuh.

---

## 1. Cara Import & Jalankan (Paling Cepat — 30 Detik)

1. Buka **Blender 5.3**.
2. Di bar paling atas, klik tab **Scripting**.
3. Klik tombol **Open** (ikon folder), lalu pilih file:
   `CineFilm_Realism_Compositor.py` (dari folder tempat kamu menyimpan add-on ini).
4. Klik tombol **Run Script** (ikon ▶ di kanan atas editor teks).
5. Pindah ke tab **Compositing** (atau tetap di **3D Viewport** / **Image Editor**).
   - Tekan tombol **`N`** di keyboard pada salah satu jendela tersebut (**3D Viewport**, **Compositor**, maupun **Image Editor**), lalu klik tab **CineFilm** di panel sebelah kanan!
   - Jika belum muncul node-nya di scene baru, klik tombol **Build / Reset CineFilm Nodes** di paling atas panel **CineFilm**.

### Opsi Tambahan: Install Permanen sebagai Add-on
Kalau ingin tombol **CineFilm** selalu muncul otomatis setiap kali buka Blender tanpa perlu menjalankan skrip ulang:
1. Di Blender, buka **Edit → Preferences → Add-ons**.
2. Klik panah kecil di pojok kanan atas (`▾`) → **Install from Disk...**
3. Pilih file `CineFilm_Realism_Compositor.py`, lalu centang **Compositing: CineFilm Realism Compositor**.

---

## 2. Dua Cara Pakai (Pilih Sesuai Kebutuhan)

### Mode A — Untuk Scene 3D Kamu Sendiri (Render Langsung dari Blender)
1. Di panel **CineFilm** (atau di node *Input Source Switch*), pastikan mode aktif adalah **3D Render** (`Switch = Off / tidak dicentang`).
2. Pastikan **Color Management** (di Properties → Render → Color Management) memakai **AgX** (`AgX - Medium High Contrast`) — tombol **3D Render** di panel CineFilm otomatis mengaturnya untukmu.
   > *Apa itu AgX?* Bayangkan seperti "lensa digital" pengatur warna modern di Blender yang menjaga cahaya sangat terang tetap halus dan tidak berubah jadi warna neon norak atau putih gosong.
3. Tekan **`F12`** untuk render, atau nyalakan **Live 3D → Cam** di panel CineFilm supaya efek filmnya langsung kelihatan real-time di jendela 3D (saat lihat dari kamera `Numpad 0`).

### Mode B — Untuk Gambar/Render yang Sudah Jadi (PNG / JPG / EXR)
1. Di panel sebelah kanan **CineFilm**, klik **Load Image (PNG/JPG/EXR)** dan pilih file gambarmu.
2. Skrip akan otomatis:
   - Memasukkan gambarmu ke node **External Image**
   - Memindahkan sakelar ke gambar luar (**On**)
   - Menyamakan ukuran resolusi render persis dengan ukuran gambarmu
   - Mengatur Color Management ke **Standard** (untuk PNG/JPG agar warnanya tidak dobel digelapkan/dicerahkan) atau **AgX** (untuk file EXR 32-bit).
3. Tekan **`F12`** untuk melihat hasil akhirnya di jendela Render, lalu **Image → Save As** untuk menyimpan.
   *(Tip: klik **View → Backdrop** di Compositor jika ingin melihat preview-nya langsung di belakang node!)*

---

## 3. Penjelasan 6 Preset Siap Pakai

| Nama Preset | Cocok Untuk & Karakter Visual |
|---|---|
| **Kodak 2383 Warm Cinema** | **Standar film bioskop.** Hangat natural, kontras pas, halation & grain 35mm halus. Cocok untuk hampir semua scene. |
| **Dreamy Golden Commercial** | **Iklan mewah & dreamy.** Cahaya emas lembut (*Pro-Mist* + *Bloom*), ditambah kilau bintang 4-sudut pada pantulan logam/kaca. |
| **Moody Teal & Orange** | **Film drama / malam / misteri.** Area gelap kebiruan-teal, cahaya terang hangat, dan garis cahaya *anamorphic* lebar. |
| **Anamorphic Night & Glow** | **Lampu malam, lentera, neon.** Garis cahaya horizontal biru-perak ala lensa bioskop mahal + pantulan *lens ghost*. |
| **Clean Photoreal Studio** | **Foto produk komersial / brand sensitif warna.** Bikin terasa seperti foto kamera asli tanpa mengubah warna brand/kemasan. |
| **Soft Pastel Film Dream** | **Lembut & nostalgia.** Hitam yang agak matte/abu lembut, cahaya berembun halus, warna pastel tenang. |

---

## 4. Kamus Kontrol Lengkap (11 Panel di Node `CineFilm Realism Master`)

Klik tiap kotak parameter di node **CineFilm Realism Master** (atau centang **"Tampilkan Semua Slider di Sidebar"** di panel `CineFilm`). Kamu bisa mematikan/menyalakan tiap efek lewat kotak centang di sebelah nama panelnya:

1. **01. Exposure & White Balance**
   - *Exposure*: Terang-gelap awal sebelum efek cahaya diproses.
   - *Warmth (-Cool / +Warm)*: Geser kiri untuk nuansa dingin/biru, kanan untuk nuansa hangat/emas.
   - *Tint*: Koreksi halus hijau vs magenta.
2. **02. Dreamy Glow (Pro-Mist)**
   - Seperti memasang filter kaca *Black Pro-Mist* di depan lensa kamera: cahaya terang memendar lembut dan menyatu alami ke sekelilingnya tanpa bikin gambar jadi buram.
3. **03. Highlight Bloom**
   - Pendar cahaya yang lebih rapat di titik paling terang (pantulan emas, lampu, matahari).
4. **04. Anamorphic & Star Streaks**
   - Garis cahaya memanjang dari titik sangat terang. Atur *Streaks Count = 2* (sudut `0°`) untuk garis horizontal ala film bioskop, atau `4` / `6` untuk kilau bintang!
5. **05. 35mm Film Halation**
   - Efek khas pita film 35mm asli: muncul aura tipis berwarna merah-oranye di pinggir benda yang sangat terang/kontras tinggi, bikin gambar terasa organik dan tidak "terlalu digital".
6. **06. Lens Ghosts**
   - Bulatan/pantulan optik tipis di seberang sumber cahaya terang, seperti cahaya memantul di dalam kaca lensa kamera.
7. **07. Camera Lens Optics**
   - *Lens Softness*: Menghilangkan kesan pinggiran 3D yang terlalu tajam seperti pisau (cukup `0.2 - 0.5 px`).
   - *Lens Distortion*: Lengkungan lensa sangat halus (negatif = sedikit cembung seperti lensa 35mm).
   - *Chromatic Aberration*: Geseran warna RGB tipis di pinggir frame seperti lensa kamera sungguhan.
8. **08. Film Color Grade**
   - *Split Tone (Shadows / Midtones / Highlights Tint)*: Memberi warna halus terpisah antara area gelap, tengah, dan terang.
   - *Filmic Contrast*: Kurva huruf **S** halus agar gelap lebih dalam dan terang lebih hidup tanpa pecah.
   - *Shadow Lift (Matte Black)*: Mengangkat warna hitam pekat menjadi hitam matte lembut seperti cetakan film, tanpa membuat warna terang ikut pudar.
9. **09. Optical Vignette**
   - Penggelapan halus di pojok-pojok frame supaya mata penonton fokus ke tengah objek. *Vignette Roundness = 0* mengikuti bentuk layar, *1* berbentuk lingkaran.
10. **10. 35mm Film Grain**
    - Tekstur bintik halus ala rol film 35mm (mengikuti terang-gelap sehingga tidak merusak bagian gelap pekat atau putih terang). Aktifkan *Animate Grain* jika kamu merender video agar bintiknya bergerak hidup di setiap frame.
11. **11. Micro Sharpen & Master**
    - *Micro Sharpen*: Mengembalikan kerenyahan detail halus setelah efek optik lensa.
    - *Master Mix (Before/After)*: Geser ke `0.0` untuk melihat gambar mentah asli, `1.0` untuk efek film penuh (atau tekan tombol **Toggle Before / After** di sidebar).
