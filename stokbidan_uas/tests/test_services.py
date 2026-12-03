"""Pengujian unit untuk logika data (tanpa UI) menggunakan unittest.

Jalankan dari folder utama:  python -m unittest tests.test_services -v
"""

import os
import tempfile
import unittest
from datetime import date

from stok_bidan.algoritma import binary_search, insertion_sort, merge_sort
from stok_bidan.services import ServiceStok, hitung_total, status_barang
from stok_bidan.storage import PenyimpananCSV

# Tanggal acuan tetap agar hasil uji selalu sama.
HARI_INI = date(2026, 12, 2)


class TestServiceStok(unittest.TestCase):
    """Menguji pengolahan data, pencarian, pengurutan, filter, dan agregat."""

    def setUp(self):
        """Membuat file CSV sementara dan service dengan 4 data awal."""
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "uji.csv")
        self.service = ServiceStok(PenyimpananCSV(self.path))
        self.service.tambah(kode="OBT-001", nama="Paracetamol", kategori="Obat",
                            stok=40, harga=5000, kedaluwarsa="2027-08-30")
        self.service.tambah(kode="VIT-001", nama="Asam Folat", kategori="Vitamin",
                            stok=5, harga=2000, kedaluwarsa="2027-01-15")
        self.service.tambah(kode="ALT-001", nama="Sarung Tangan", kategori="Habis pakai",
                            stok=100, harga=1500, kedaluwarsa="2028-05-01")
        self.service.tambah(kode="OBT-009", nama="Cefadroxil", kategori="Obat",
                            stok=20, harga=15000, kedaluwarsa="2026-10-01")

    def tearDown(self):
        """Menghapus file CSV sementara setelah setiap pengujian."""
        self.folder.cleanup()

    def test_data_tersimpan_permanen(self):
        """Data yang ditambahkan harus terbaca kembali dari file."""
        baru = ServiceStok(PenyimpananCSV(self.path))
        self.assertEqual(len(baru.data), 4)

    def test_harga_negatif_ditolak(self):
        """Harga negatif harus memunculkan ValueError."""
        with self.assertRaises(ValueError):
            self.service.tambah(kode="X-1", nama="Uji", kategori="Obat",
                                stok=1, harga=-100, kedaluwarsa="2027-01-01")

    def test_stok_bukan_angka_ditolak(self):
        """Stok yang bukan angka harus memunculkan ValueError."""
        with self.assertRaises(ValueError):
            self.service.tambah(kode="X-2", nama="Uji", kategori="Obat",
                                stok="abc", harga=100, kedaluwarsa="2027-01-01")

    def test_nama_kosong_ditolak(self):
        """Nama yang kosong harus memunculkan ValueError."""
        with self.assertRaises(ValueError):
            self.service.tambah(kode="X-3", nama="  ", kategori="Obat",
                                stok=1, harga=100, kedaluwarsa="2027-01-01")

    def test_kode_duplikat_ditolak(self):
        """Kode yang sudah dipakai harus memunculkan ValueError."""
        with self.assertRaises(ValueError):
            self.service.tambah(kode="obt-001", nama="Lain", kategori="Obat",
                                stok=1, harga=1, kedaluwarsa="2027-01-01")

    def test_ubah_dan_hapus(self):
        """Mengubah stok dan menghapus barang harus berhasil dan tersimpan."""
        self.service.ubah("OBT-001", stok=55)
        self.assertEqual(self.service.cari_biner("OBT-001").stok, 55)
        self.service.hapus("OBT-001")
        self.assertIsNone(self.service.cari_biner("OBT-001"))
        with self.assertRaises(ValueError):
            self.service.hapus("OBT-001")

    def test_cari_kata_kunci(self):
        """Pencarian substring tidak membedakan huruf besar/kecil."""
        hasil = self.service.cari("folat")
        self.assertEqual([b.kode for b in hasil], ["VIT-001"])

    def test_cari_biner_berdasarkan_kode(self):
        """Binary search menemukan kode yang ada dan mengembalikan None jika tidak ada."""
        self.assertEqual(self.service.cari_biner("ALT-001").nama, "Sarung Tangan")
        self.assertIsNone(self.service.cari_biner("TIDAK-ADA"))

    def test_urutkan_harga_menurun(self):
        """Pengurutan harga menurun menghasilkan urutan yang benar."""
        hasil = self.service.urutkan(self.service.data, "harga", menurun=True)
        self.assertEqual([b.harga for b in hasil], [15000, 5000, 2000, 1500])

    def test_urutkan_kedaluwarsa_naik(self):
        """Pengurutan tanggal kedaluwarsa naik menghasilkan urutan yang benar."""
        hasil = self.service.urutkan(self.service.data, "kedaluwarsa")
        self.assertEqual([b.kedaluwarsa for b in hasil],
                         ["2026-10-01", "2027-01-15", "2027-08-30", "2028-05-01"])

    def test_filter_kwargs(self):
        """filter_data menerima kriteria lewat **kwargs dan menolak kriteria asing."""
        hasil = self.service.filter_data(kategori="Obat", stok_maks=30)
        self.assertEqual([b.kode for b in hasil], ["OBT-009"])
        hasil = self.service.filter_data(kedaluwarsa_sebelum="2027-01-01")
        self.assertEqual([b.kode for b in hasil], ["OBT-009"])
        with self.assertRaises(ValueError):
            self.service.filter_data(kriteria_asing=1)

    def test_status_barang(self):
        """Keadaan: aman, menipis, dan kedaluwarsa."""
        keadaan = {}
        for barang in self.service.data:
            keadaan[barang.kode] = status_barang(barang, hari_ini=HARI_INI)
        self.assertEqual(keadaan, {"OBT-001": "aman", "VIT-001": "menipis",
                                   "ALT-001": "aman", "OBT-009": "kedaluwarsa"})

    def test_hitung_total_args(self):
        """hitung_total menjumlahkan *args dan menolak angka negatif."""
        self.assertEqual(hitung_total(1, 2, 3), 6)
        with self.assertRaises(AssertionError):
            hitung_total(-1)

    def test_nilai_persediaan_dan_ringkasan(self):
        """Total nilai persediaan dan ringkasan dihitung dengan benar."""
        self.assertEqual(self.service.nilai_persediaan(), 200000 + 10000 + 150000 + 300000)
        ringkasan = self.service.ringkasan(hari_ini=HARI_INI)
        self.assertEqual(ringkasan["jenis"], 4)
        self.assertEqual(ringkasan["menipis"], 1)
        self.assertEqual(ringkasan["kedaluwarsa"], 1)


class TestPenyimpananDanAlgoritma(unittest.TestCase):
    """Menguji penanganan file hilang/rusak dan algoritma sorting/searching."""

    def test_file_hilang_tidak_crash(self):
        """File CSV yang hilang dibuat baru dan aplikasi tidak crash."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "baru.csv")
            service = ServiceStok(PenyimpananCSV(path))
            self.assertEqual(service.data, [])
            self.assertTrue(os.path.exists(path))

    def test_baris_rusak_dilewati(self):
        """Baris CSV yang rusak dilewati dan dicatat sebagai peringatan."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "rusak.csv")
            with open(path, "w", encoding="utf-8") as berkas:
                berkas.write("kode,nama,kategori,stok,harga,kedaluwarsa\n")
                berkas.write("A-1,Baik,Obat,5,1000,2027-01-01\n")
                berkas.write("A-2,Rusak,Obat,abc,1000,2027-01-01\n")
            service = ServiceStok(PenyimpananCSV(path))
            self.assertEqual(len(service.data), 1)
            self.assertEqual(len(service.peringatan), 1)

    def test_header_rusak_tidak_crash(self):
        """Header CSV yang rusak menghasilkan data kosong dan peringatan."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "header.csv")
            with open(path, "w", encoding="utf-8") as berkas:
                berkas.write("a,b,c\n1,2,3\n")
            service = ServiceStok(PenyimpananCSV(path))
            self.assertEqual(service.data, [])
            self.assertEqual(len(service.peringatan), 1)

    def test_merge_sort(self):
        """merge_sort mengurutkan naik dan menurun dengan benar."""
        self.assertEqual(merge_sort([5, 2, 9, 1]), [1, 2, 5, 9])
        self.assertEqual(merge_sort([5, 2, 9, 1], menurun=True), [9, 5, 2, 1])

    def test_insertion_sort_sama_dengan_merge_sort(self):
        """Hasil versi sebelum dan sesudah refactoring harus identik."""
        data = [64, 34, 25, 12, 22, 11, 90, 25]
        self.assertEqual(insertion_sort(data), merge_sort(data))
        self.assertEqual(insertion_sort(data, menurun=True), merge_sort(data, menurun=True))

    def test_binary_search(self):
        """binary_search mengembalikan indeks yang benar atau -1."""
        data = [7, 12, 23, 45, 89]
        self.assertEqual(binary_search(data, 23), 2)
        self.assertEqual(binary_search(data, 100), -1)


if __name__ == "__main__":
    unittest.main()
