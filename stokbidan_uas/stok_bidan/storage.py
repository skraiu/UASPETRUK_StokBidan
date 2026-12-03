"""Modul storage: menyimpan dan memuat data tabular dari file CSV.

Semua operasi file memakai context manager `with open()`.
"""

import csv  # csv: membaca/menulis file CSV (tabular)
import os   # os: membuat folder dan memeriksa path file

from .validasi import validasi_barang   # fungsi pemeriksa input

# Urutan kolom pada file CSV.
KOLOM = ["kode", "nama", "kategori", "stok", "harga", "kedaluwarsa"]


class PenyimpananCSV:
    """Mengelola pembacaan dan penulisan data barang ke file CSV."""

    def __init__(self, path):
        """path: lokasi file CSV."""
        self.path = path

    def muat(self):
        """Membaca file CSV.

        Mengembalikan tuple (daftar_barang, daftar_peringatan).
        - File tidak ada  -> dibuat baru (mode 'x'), data kosong.
        - Header rusak    -> data kosong + peringatan (file tidak ditimpa).
        - Baris rusak     -> baris dilewati + peringatan, UI tidak crash.
        """
        data = []
        peringatan = []
        try:
            with open(self.path, "r", newline="", encoding="utf-8") as berkas:
                pembaca = csv.DictReader(berkas)
                if pembaca.fieldnames is None:
                    raise ValueError("File kosong atau header tidak ditemukan")
                for kolom in KOLOM:
                    if kolom not in pembaca.fieldnames:
                        raise ValueError(f"Kolom {kolom} tidak ada pada header CSV")
                for nomor, baris in enumerate(pembaca, start=2):
                    isian = {}
                    for kolom in KOLOM:
                        isian[kolom] = baris.get(kolom)
                    try:
                        data.append(validasi_barang(**isian))
                    except ValueError as galat:
                        peringatan.append(f"Baris {nomor} dilewati: {galat}")
        except FileNotFoundError:
            self._buat_file_kosong()
            peringatan.append("File data tidak ditemukan, file baru dibuat.")
        except ValueError as galat:
            data = []
            peringatan.append(f"File data tidak dapat dibaca: {galat}")
        return data, peringatan

    def _buat_file_kosong(self):
        """Membuat file CSV baru berisi header saja (mode 'x')."""
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path, "x", newline="", encoding="utf-8") as berkas:
            csv.writer(berkas).writerow(KOLOM)

    def simpan(self, daftar_barang):
        """Menulis ulang seluruh data ke file CSV (mode 'w')."""
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path, "w", newline="", encoding="utf-8") as berkas:
            penulis = csv.writer(berkas)
            penulis.writerow(KOLOM)
            for barang in daftar_barang:
                penulis.writerow(barang.ke_baris())
