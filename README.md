# CLIPSTER — Video Processing Studio

Aplikasi pengolahan video berbasis **Python, OpenCV, NumPy, dan Streamlit** untuk proyek Teknik Pengolahan Multimedia.

## Fitur
1. Unggah satu video MP4 dan tampilkan informasi resolusi, FPS, jumlah frame, serta durasi.
2. Ekstraksi tiga frame dari bagian awal, tengah, dan akhir video.
3. Pengolahan grayscale serta brightness dan contrast.
4. Frame difference dari dua frame berurutan.
5. Transformasi resize, rotasi 90°/180°/270°, flip horizontal, dan flip vertikal.
6. Video slicing berdasarkan waktu mulai dan selesai.
7. Watermark teks dengan pilihan posisi, ukuran, warna, dan transparansi.
8. Preview hasil dan simpan setiap hasil sebagai file MP4 baru.
9. Klik judul file pada daftar File Terbaru untuk membuka pop-up pratinjau, informasi, dan unduhan.

## Instalasi Windows
Buka terminal pada folder project, kemudian jalankan:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Jika PowerShell memblokir aktivasi environment, jalankan:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Aplikasi biasanya terbuka di `http://localhost:8501`.

## Alur penggunaan
1. Klik **UNGGAH VIDEO**.
2. Pilih satu file MP4. Informasi video akan ditampilkan.
3. Klik langsung nama fitur yang ingin digunakan.
4. Atur parameter yang tersedia dan lihat preview.
5. Klik tombol proses untuk menghasilkan file MP4 baru.
6. Kembali ke File Terbaru. Klik judul file hasil untuk melihat dan mengunduhnya.

Menu sidebar juga membuka fitur melalui pop-up. Tidak ada perpindahan ke halaman fitur terpisah.

## Pengolahan frame
Pada menu Ekstraksi & Pengolahan Frame:
- Tiga frame dari waktu berbeda ditampilkan.
- Pilih salah satu frame untuk melihat preview Grayscale atau Brightness & Contrast.
- Preview sebelum dan sesudah ditampilkan berdampingan.
- Tombol **Terapkan ke seluruh video** menerapkan metode yang dipilih ke semua frame dan menyimpan video baru.

## Struktur folder
```text
Clipster/
├── app.py
├── .streamlit/
│   └── config.toml
├── modules/
│   ├── __init__.py
│   └── video_utils.py
├── output/
├── requirements.txt
├── README.md
└── .gitignore
```

## Library
- `streamlit` — antarmuka aplikasi.
- `opencv-python` — membaca, memproses, dan menyimpan video.
- `numpy` — dukungan operasi array/piksel.
- `Pillow` — dukungan gambar.
- `imageio-ffmpeg` — mengonversi hasil ke H.264 agar video dapat dipratinjau langsung di browser.

## Catatan
- Video sumber tidak ditimpa.
- Semua hasil disimpan ke folder `output/` dengan nama unik dan dikonversi ke MP4 H.264/yuv420p agar dapat diputar langsung di browser sebelum diunduh.
- Codec keluaran MP4 adalah `mp4v`. Jika pemutar bawaan tidak dapat memutar file, coba VLC.
- Uji dengan video MP4 milik kelompok sebelum demonstrasi dan pengumpulan.
- Rekam video demonstrasi 5–10 menit sesuai instruksi tugas.

## Checklist uji
- [ ] Unggah MP4 dan periksa informasi video.
- [ ] Tampilkan tiga frame.
- [ ] Periksa preview grayscale.
- [ ] Ubah brightness dan contrast.
- [ ] Tampilkan frame difference.
- [ ] Uji resize, rotasi, dan kedua arah flip.
- [ ] Uji slicing.
- [ ] Uji watermark teks.
- [ ] Klik judul file dan putar hasil.
- [ ] Pastikan semua hasil tersimpan sebagai file baru dan dapat diputar.
