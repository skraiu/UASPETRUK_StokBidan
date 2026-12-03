"""Modul validasi: memeriksa batas input sebelum data disimpan.

Pelanggaran aturan dilaporkan dengan `raise ValueError` agar dapat
ditangkap UI dan ditampilkan sebagai pesan, bukan membuat program crash.
"""

from datetime import datetime  # datetime: memeriksa format tanggal YYYY-MM-DD

from .models import Barang   # class data Barang

# Daftar kategori yang diperbolehkan.
KATEGORI_VALID = ("Obat", "Vitamin", "Alat", "Habis pakai")


def _wajib_isi(nilai, nama_field):
    """Memastikan field tidak kosong; mengembalikan nilai yang sudah di-strip."""
    if nilai is None or str(nilai).strip() == "":
        raise ValueError(f"{nama_field} wajib diisi")
    return str(nilai).strip()


def _bilangan_tak_negatif(nilai, nama_field):
    """Mengubah nilai menjadi int dan memastikan tidak negatif."""
    try:
        angka = int(nilai)
    except (TypeError, ValueError):
        raise ValueError(f"{nama_field} harus berupa bilangan bulat")
    if angka < 0:
        raise ValueError(f"{nama_field} tidak boleh negatif")
    return angka


def validasi_barang(kode, nama, kategori, stok, harga, kedaluwarsa):
    """Memvalidasi seluruh field dan mengembalikan objek Barang yang bersih.

    Raises:
        ValueError: jika ada field kosong, angka negatif/bukan bilangan,
                    kategori tidak dikenal, atau format tanggal salah.
    """
    kode = _wajib_isi(kode, "Kode")
    nama = _wajib_isi(nama, "Nama")
    kategori = _wajib_isi(kategori, "Kategori")
    if kategori not in KATEGORI_VALID:
        raise ValueError("Kategori harus salah satu dari: " + ", ".join(KATEGORI_VALID))

    stok = _bilangan_tak_negatif(stok, "Stok")
    harga = _bilangan_tak_negatif(harga, "Harga")

    kedaluwarsa = _wajib_isi(kedaluwarsa, "Tanggal kedaluwarsa")
    try:
        datetime.strptime(kedaluwarsa, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Tanggal kedaluwarsa harus berformat YYYY-MM-DD")

    return Barang(kode, nama, kategori, stok, harga, kedaluwarsa)
