# Panduan Scraper Anomali SE2026 BPS

Panduan penggunaan script otomatis untuk mencari anomali BPS pada Dashboard SE2026.

Created by: Revo Nando, BPS Kabupaten Kepahiang

---

## 1. Persiapan Awal

Sebelum menjalankan script, pastikan persiapan berikut telah dilakukan:

### Siapkan File idsubsls.csv
File ini didapatkan dari data alokasi FASIH dan berisi daftar SLS yang akan diperiksa anomalinya pada Dashboard SE2026.
- Format file harus CSV (Comma Separated Values).
- Pastikan urutan kolom sesuai standar (IDSUBSLS, NMKAB, NMKEC, NMDESA, Nama SLS, Sub SLS, EMAIL PML, EMAIL PPL, PML, PPL).
- Simpan file idsubsls.csv di folder yang sama dengan script Python.

### Install Library
Pastikan Anda telah menginstall library yang dibutuhkan dengan menjalankan perintah berikut di terminal:
```bash
pip install playwright requests playwright-stealth
playwright install
```

---

## 2. Cara Menjalankan Script

Pilih script sesuai kebutuhan data yang ingin ditarik:

Untuk data Usaha:
```bash
python3 scraper_anomali_usaha.py
```

Untuk data Keluarga:
```bash
python3 scraper_anomali_keluarga.py
```

Setelah script dijalankan, browser Playwright akan terbuka dan script akan mulai menarik data secara otomatis tanpa memerlukan input tambahan dari terminal.

---

## 3. Penanganan Sesi Berakhir (Expired / Captcha)

Sistem sudah menggunakan Mode Stealth untuk menghindari blokir. Namun, jika sesi habis atau Captcha tetap muncul, script akan otomatis menanganinya:

1. Script akan menampilkan pesan error di terminal dan me-refresh browser secara otomatis.
2. Buka jendela browser yang sedang terbuka tersebut, lalu lakukan login ulang atau selesaikan Captcha secara manual.
3. Anda tidak perlu menekan tombol apapun di terminal. Script akan otomatis mendeteksi dan melanjutkan proses penarikan data dari titik terakhir setelah masalah di browser diselesaikan.

---

## 4. Hasil Penarikan Data (Output)

Hasil data anomali akan otomatis tersimpan di dalam folder "output" dengan format nama file "anomali_usaha_TAHUN-BULAN-TANGGAL.csv" atau "anomali_keluarga_TAHUN-BULAN-TANGGAL.csv".

Data yang ditarik akan mencakup:
- Kode Wilayah, Kecamatan, Desa, Nama SLS
- Nama Usaha / Nama Keluarga
- Keterangan Anomali
- Nama dan Email PPL
- Nama dan Email PML
- Link langsung ke data penugasan pada FASIH
