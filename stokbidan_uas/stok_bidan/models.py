"""Modul models: berisi class data untuk satu barang persediaan."""


class Barang:
    """Satu baris data persediaan (obat/vitamin/alat/habis pakai).

    Atribut:
        kode        : kode unik barang, contoh "OBT-001"
        nama        : nama barang
        kategori    : salah satu dari KATEGORI_VALID (lihat validasi.py)
        stok        : jumlah stok (bilangan bulat >= 0)
        harga       : harga satuan dalam rupiah (bilangan bulat >= 0)
        kedaluwarsa : tanggal kedaluwarsa format YYYY-MM-DD
    """

    def __init__(self, kode, nama, kategori, stok, harga, kedaluwarsa):
        """Menyimpan seluruh field barang."""
        self.kode = kode
        self.nama = nama
        self.kategori = kategori
        self.stok = stok
        self.harga = harga
        self.kedaluwarsa = kedaluwarsa

    def nilai(self):
        """Mengembalikan nilai persediaan barang ini (stok x harga)."""
        return self.stok * self.harga

    def ke_baris(self):
        """Mengubah objek menjadi list nilai (untuk CSV dan tabel)."""
        return [self.kode, self.nama, self.kategori,
                self.stok, self.harga, self.kedaluwarsa]

    def ke_dict(self):
        """Mengubah objek menjadi dictionary (dipakai saat mengubah data)."""
        return {
            "kode": self.kode,
            "nama": self.nama,
            "kategori": self.kategori,
            "stok": self.stok,
            "harga": self.harga,
            "kedaluwarsa": self.kedaluwarsa,
        }
