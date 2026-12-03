"""Modul services: logika pengolahan data (tanpa ketergantungan pada UI)."""

from datetime import date  # date: tanggal hari ini untuk memeriksa kedaluwarsa

from .algoritma import binary_search, merge_sort   # algoritma pencarian dan pengurutan
from .validasi import validasi_barang   # fungsi pemeriksa input

# Stok dengan jumlah <= nilai ini dianggap "menipis".
BATAS_STOK_MENIPIS = 10


def hitung_total(*nilai):
    """Menjumlahkan sejumlah angka (*args). Angka negatif ditolak dengan assert."""
    for angka in nilai:
        assert angka >= 0, "Nilai tidak boleh negatif"
    return sum(nilai)


def status_barang(barang, hari_ini=None):
    """Menentukan keadaan barang: 'kedaluwarsa', 'menipis', atau 'aman'.

    Args:
        barang  : objek Barang.
        hari_ini: objek date; jika None dipakai tanggal hari ini (keyword argument).
    """
    if hari_ini is None:
        hari_ini = date.today()
    # Format YYYY-MM-DD dapat dibandingkan langsung sebagai teks.
    if barang.kedaluwarsa < hari_ini.isoformat():
        return "kedaluwarsa"
    if barang.stok <= BATAS_STOK_MENIPIS:
        return "menipis"
    return "aman"


def kunci_kolom(kolom):
    """Membuat fungsi kunci pengurutan untuk sebuah kolom.

    Teks dibandingkan tanpa membedakan huruf besar/kecil; angka apa adanya.
    """
    def ambil(barang):
        """Mengambil nilai kolom dari satu barang (huruf kecil jika teks)."""
        nilai = getattr(barang, kolom)
        if isinstance(nilai, str):
            return nilai.lower()
        return nilai
    return ambil


class ServiceStok:
    """Mengelola daftar barang: CRUD, pencarian, pengurutan, filter, agregat."""

    # Aturan filter untuk **kwargs pada filter_data (nama kriteria -> lambda).
    ATURAN_FILTER = {
        "kategori": lambda b, v: b.kategori == v,
        "stok_maks": lambda b, v: b.stok <= v,
        "harga_maks": lambda b, v: b.harga <= v,
        "kedaluwarsa_sebelum": lambda b, v: b.kedaluwarsa < v,
    }

    def __init__(self, penyimpanan):
        """penyimpanan: objek PenyimpananCSV (atau pengganti dengan muat/simpan)."""
        self.penyimpanan = penyimpanan
        self.data, self.peringatan = penyimpanan.muat()

    # ---------- CRUD ----------
    def _simpan(self):
        """Menyimpan seluruh data ke file."""
        self.penyimpanan.simpan(self.data)

    def _indeks(self, kode):
        """Mencari posisi barang berdasarkan kode; ValueError jika tidak ada."""
        for posisi in range(len(self.data)):
            if self.data[posisi].kode.lower() == str(kode).strip().lower():
                return posisi
        raise ValueError(f"Barang dengan kode {kode} tidak ditemukan")

    def tambah(self, **isian):
        """Menambah barang. Isian: kode, nama, kategori, stok, harga, kedaluwarsa."""
        barang = validasi_barang(**isian)
        for lama in self.data:
            if lama.kode.lower() == barang.kode.lower():
                raise ValueError(f"Kode {barang.kode} sudah dipakai")
        self.data.append(barang)
        self._simpan()
        return barang

    def ubah(self, kode, **isian):
        """Mengubah sebagian field barang yang kodenya diberikan."""
        posisi = self._indeks(kode)
        data_baru = self.data[posisi].ke_dict()
        data_baru.update(isian)
        self.data[posisi] = validasi_barang(**data_baru)
        self._simpan()
        return self.data[posisi]

    def hapus(self, kode):
        """Menghapus barang berdasarkan kode."""
        del self.data[self._indeks(kode)]
        self._simpan()

    # ---------- Searching ----------
    def cari(self, kata_kunci, *kolom):
        """Pencarian linear: kata kunci sebagai substring pada kolom tertentu.

        Jika kolom tidak diberikan, dicari pada nama, kode, dan kategori.
        """
        if len(kolom) == 0:
            kolom = ("nama", "kode", "kategori")
        kata = str(kata_kunci).strip().lower()
        hasil = []
        for barang in self.data:
            for nama_kolom in kolom:
                if kata in str(getattr(barang, nama_kolom)).lower():
                    hasil.append(barang)
                    break
        return hasil

    def cari_biner(self, kode):
        """Pencarian biner berdasarkan kode (data diurutkan dulu). O(log n)."""
        kunci_kode = kunci_kolom("kode")
        terurut = merge_sort(self.data, key=kunci_kode)
        posisi = binary_search(terurut, str(kode).strip().lower(), key=kunci_kode)
        if posisi == -1:
            return None
        return terurut[posisi]

    # ---------- Sorting ----------
    def urutkan(self, data, kolom, menurun=False):
        """Mengurutkan list barang berdasarkan nama kolom memakai merge_sort."""
        return merge_sort(data, key=kunci_kolom(kolom), menurun=menurun)

    # ---------- Filter dan agregat ----------
    def filter_data(self, **kriteria):
        """Menyaring data dengan kriteria variabel (**kwargs).

        Kriteria yang didukung: kategori, stok_maks, harga_maks, kedaluwarsa_sebelum.
        Raises ValueError jika kriteria tidak dikenal.
        """
        for nama in kriteria:
            if nama not in self.ATURAN_FILTER:
                raise ValueError(f"Kriteria tidak dikenal: {nama}")
        hasil = []
        for barang in self.data:
            cocok = True
            for nama, nilai in kriteria.items():
                if not self.ATURAN_FILTER[nama](barang, nilai):
                    cocok = False
                    break
            if cocok:
                hasil.append(barang)
        return hasil

    def barang_menipis(self):
        """Daftar barang dengan stok <= BATAS_STOK_MENIPIS."""
        return self.filter_data(stok_maks=BATAS_STOK_MENIPIS)

    def barang_kedaluwarsa(self, hari_ini=None):
        """Daftar barang yang sudah melewati tanggal kedaluwarsa."""
        hasil = []
        for barang in self.data:
            if status_barang(barang, hari_ini) == "kedaluwarsa":
                hasil.append(barang)
        return hasil

    def nilai_persediaan(self):
        """Total nilai seluruh persediaan (stok x harga)."""
        daftar_nilai = []
        for barang in self.data:
            daftar_nilai.append(barang.nilai())
        return hitung_total(*daftar_nilai)

    def ringkasan(self, hari_ini=None):
        """Ringkasan agregat: jumlah jenis barang, menipis, kedaluwarsa, nilai persediaan."""
        penanda_menipis = []
        penanda_kedaluwarsa = []
        for barang in self.data:
            keadaan = status_barang(barang, hari_ini)
            if keadaan == "menipis":
                penanda_menipis.append(1)
            elif keadaan == "kedaluwarsa":
                penanda_kedaluwarsa.append(1)
        return {
            "jenis": len(self.data),
            "menipis": hitung_total(*penanda_menipis),
            "kedaluwarsa": hitung_total(*penanda_kedaluwarsa),
            "nilai_persediaan": self.nilai_persediaan(),
        }
