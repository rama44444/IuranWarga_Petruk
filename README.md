## Identitas
- Nama  : (isi nama lengkap)
- NPM   : (isi NPM)
- Kelas : (isi kelas)

# Aplikasi Iuran Warga
Aplikasi Python untuk mengelola data iuran warga RT, dengan fitur pencarian, pengurutan, dan penyimpanan data ke CSV.

Proyek Akhir (UAS) Pemrograman Terstruktur, S1 Sistem Informasi.

## Fitur
- Tabel data iuran + kartu ringkasan (jumlah warga, total sudah/belum bayar)
- Tambah, ubah, dan hapus data lewat form
- Pencarian berdasarkan kata kunci (semua kolom atau kolom tertentu)
- Pengurutan dengan klik judul kolom (naik/turun)
- Data tersimpan permanen di `data/iuran.csv`
- Validasi input dan penanganan error (aplikasi tidak crash)

## Struktur
```
main.py              file utama program
app/
  validasi.py        validasi input (raise, assert, **kwargs)
  storage.py         class PenyimpananCSV: baca/tulis CSV (with open)
  services.py        class IuranService: CRUD, cari, urut, total (*args, lambda)
  ui.py              class AplikasiIuran & FormIuran (tkinter)
data/iuran.csv       data iuran warga
tests/               unit test (unittest)
```

## Cara Menjalankan
python main.py

## Menjalankan Unit Test
python -m unittest discover tests -v

## Refactoring
1. Bubble sort diganti merge sort. Pengurutan di `services.py` awalnya memakai bubble sort, lalu diganti merge sort dengan lambda sebagai kunci pembanding. Membuat waktu pengurutan lebih cepat
2. cari_by_id memakai dictionary Sebelumnya data dicek satu per satu pakai linear search, sekarang memakai dictionary `_indeks` sehingga langsung ketemu. Waktu pencarian data menjadi lebih cepat
3. filter_data diringkas dengan fungsi `all()`. Loop bersarang dan variabel penanda diganti list  dengan `all()`, kode jadi lebih singkat.
4. Pengecekan id di `ui.py` memakai set. Sebelumnya memakai list, sekarang memakai set pengecekan lebih cepat.