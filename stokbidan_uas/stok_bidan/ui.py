"""Modul ui: antarmuka grafis Tkinter untuk aplikasi StokBidan."""

import tkinter as tk                     # tkinter: library GUI bawaan Python
from datetime import date                # date: tanggal hari ini untuk penanda kedaluwarsa
from tkinter import messagebox, ttk      # messagebox: dialog pesan; ttk: widget bertema

from .services import BATAS_STOK_MENIPIS, status_barang   # batas stok dan penentu keadaan barang
from .storage import KOLOM   # daftar nama kolom data
from .validasi import KATEGORI_VALID   # daftar kategori yang diizinkan

# Warna tema hijau segar (ubah kode warna di sini jika ingin warna lain).
WARNA_LATAR = "#F1FAF3"            # latar jendela
WARNA_UTAMA = "#2E9E5B"            # tombol dan header tabel
WARNA_UTAMA_SOROT = "#247F49"      # tombol saat kursor menyentuhnya
WARNA_TEKS = "#1F3D2B"             # warna tulisan
WARNA_PILIH = "#BFE8CD"            # baris tabel yang dipilih
WARNA_BARIS_KEDALUWARSA = "#F8D7DA"   # baris barang kedaluwarsa
WARNA_BARIS_MENIPIS = "#FFF3B0"       # baris barang stok menipis

JUDUL_KOLOM = {
    "kode": "Kode", "nama": "Nama Barang", "kategori": "Kategori",
    "stok": "Stok", "harga": "Harga (Rp)", "kedaluwarsa": "Kedaluwarsa",
}

LEBAR_KOLOM = {
    "kode": 80, "nama": 230, "kategori": 110,
    "stok": 70, "harga": 100, "kedaluwarsa": 110,
}


def format_rupiah(angka):
    """Mengubah angka menjadi teks rupiah, contoh 6539500 -> 'Rp 6.539.500'."""
    return "Rp " + f"{angka:,}".replace(",", ".")


class AplikasiStok:
    """Jendela utama: tabel data, pencarian, pengurutan, dan form CRUD."""

    def __init__(self, root, service):
        """root: jendela Tk; service: objek ServiceStok."""
        self.root = root
        self.service = service
        self.data_tampil = list(service.data)   # data yang sedang tampil di tabel
        self.urutan_menurun = {}                # status naik/turun tiap kolom

        root.title("StokBidan - Stok Obat dan Alat Praktik Bidan")
        root.geometry("880x580")
        self._atur_warna()
        self._bangun_menu()
        self._bangun_pencarian()
        self._bangun_tabel()
        self._bangun_form()
        self._bangun_status()
        self._isi_tabel(self.data_tampil)
        self._perbarui_status()

        if service.peringatan:
            messagebox.showwarning("Peringatan", "\n".join(service.peringatan))

    # ---------- Pembangunan tampilan ----------
    def _atur_warna(self):
        """Mengatur warna tampilan memakai ttk.Style.

        Tema 'clam' dipilih karena mengizinkan warna kustom di macOS
        (tema bawaan macOS mengabaikan sebagian besar pengaturan warna).
        """
        self.root.configure(bg=WARNA_LATAR)
        gaya = ttk.Style(self.root)
        gaya.theme_use("clam")
        gaya.configure("TFrame", background=WARNA_LATAR)
        gaya.configure("TLabel", background=WARNA_LATAR, foreground=WARNA_TEKS)
        gaya.configure("TLabelframe", background=WARNA_LATAR)
        gaya.configure("TLabelframe.Label", background=WARNA_LATAR, foreground=WARNA_UTAMA)
        gaya.configure("TButton", background=WARNA_UTAMA, foreground="white", padding=6)
        gaya.map("TButton", background=[("active", WARNA_UTAMA_SOROT)])
        gaya.configure("Treeview", rowheight=24)
        gaya.map("Treeview", background=[("selected", WARNA_PILIH)],
                 foreground=[("selected", WARNA_TEKS)])
        gaya.configure("Treeview.Heading", background=WARNA_UTAMA, foreground="white")

    def _bangun_menu(self):
        """Membuat menu bar: File, Tampilkan, dan Bantuan."""
        bilah = tk.Menu(self.root)

        menu_file = tk.Menu(bilah, tearoff=0)
        menu_file.add_command(label="Keluar", command=self.root.destroy)
        bilah.add_cascade(label="File", menu=menu_file)

        menu_tampil = tk.Menu(bilah, tearoff=0)
        menu_tampil.add_command(label="Semua barang", command=self._reset)
        menu_tampil.add_command(label="Stok menipis", command=self._tampil_menipis)
        menu_tampil.add_command(label="Kedaluwarsa", command=self._tampil_kedaluwarsa)
        bilah.add_cascade(label="Tampilkan", menu=menu_tampil)

        menu_bantuan = tk.Menu(bilah, tearoff=0)
        menu_bantuan.add_command(label="Tentang", command=self._tampil_tentang)
        bilah.add_cascade(label="Bantuan", menu=menu_bantuan)

        self.root.config(menu=bilah)

    def _tampil_tentang(self):
        """Menampilkan kotak informasi singkat tentang aplikasi."""
        messagebox.showinfo("Tentang StokBidan",
                            "StokBidan - aplikasi pencatatan stok obat dan alat praktik bidan.")

    def _bangun_pencarian(self):
        """Baris atas: kolom pencarian dan tombol filter."""
        bingkai = ttk.Frame(self.root, padding=8)
        bingkai.pack(fill="x")
        ttk.Label(bingkai, text="Cari:").pack(side="left")
        self.var_cari = tk.StringVar()
        isian = ttk.Entry(bingkai, textvariable=self.var_cari, width=28)
        isian.pack(side="left", padx=4)
        isian.bind("<Return>", lambda _e: self._cari())
        ttk.Button(bingkai, text="Cari", command=self._cari).pack(side="left")
        ttk.Button(bingkai, text="Tampilkan Semua", command=self._reset).pack(side="left", padx=4)
        ttk.Button(bingkai, text="Stok Menipis", command=self._tampil_menipis).pack(side="left")
        ttk.Button(bingkai, text="Kedaluwarsa", command=self._tampil_kedaluwarsa).pack(side="left", padx=4)

    def _bangun_tabel(self):
        """Tabel Treeview; klik header kolom untuk mengurutkan."""
        bingkai = ttk.Frame(self.root, padding=(8, 0))
        bingkai.pack(fill="both", expand=True)
        self.tabel = ttk.Treeview(bingkai, columns=KOLOM, show="headings", selectmode="browse")
        for kolom in KOLOM:
            # Klik header kolom untuk mengurutkan (naik/turun bergantian).
            self.tabel.heading(kolom, text=JUDUL_KOLOM[kolom],
                               command=lambda k=kolom: self._urutkan(k))
            self.tabel.column(kolom, width=LEBAR_KOLOM[kolom], anchor="w")
        self.tabel.tag_configure("kedaluwarsa", background=WARNA_BARIS_KEDALUWARSA)
        self.tabel.tag_configure("menipis", background=WARNA_BARIS_MENIPIS)
        gulir = ttk.Scrollbar(bingkai, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")
        self.tabel.bind("<<TreeviewSelect>>", self._pilih_baris)

    def _bangun_form(self):
        """Form input barang dan tombol aksi."""
        bingkai = ttk.LabelFrame(self.root, text="Form Data Barang", padding=8)
        bingkai.pack(fill="x", padx=8, pady=6)
        self.var_form = {}
        for kolom in KOLOM:
            self.var_form[kolom] = tk.StringVar()
        for indeks in range(len(KOLOM)):
            kolom = KOLOM[indeks]
            baris = (indeks // 3) * 2
            ttk.Label(bingkai, text=JUDUL_KOLOM[kolom]).grid(row=baris, column=indeks % 3, sticky="w", padx=4)
            if kolom == "kategori":
                widget = ttk.Combobox(bingkai, textvariable=self.var_form[kolom],
                                      values=KATEGORI_VALID, state="readonly", width=22)
            else:
                widget = ttk.Entry(bingkai, textvariable=self.var_form[kolom], width=25)
            widget.grid(row=baris + 1, column=indeks % 3, padx=4, pady=(0, 6), sticky="w")
        keterangan = (f"Merah muda = kedaluwarsa, kuning = stok <= {BATAS_STOK_MENIPIS}. "
                      "Format tanggal: YYYY-MM-DD")
        ttk.Label(bingkai, text=keterangan).grid(row=4, column=0, columnspan=2, sticky="w", padx=4)
        tombol = ttk.Frame(bingkai)
        tombol.grid(row=4, column=2, sticky="e")
        ttk.Button(tombol, text="Tambah", command=self._tambah).pack(side="left", padx=2)
        ttk.Button(tombol, text="Ubah", command=self._ubah).pack(side="left", padx=2)
        ttk.Button(tombol, text="Hapus", command=self._hapus).pack(side="left", padx=2)
        ttk.Button(tombol, text="Bersihkan", command=self._bersihkan_form).pack(side="left", padx=2)

    def _bangun_status(self):
        """Bilah status di bagian bawah jendela."""
        self.var_status = tk.StringVar()
        ttk.Label(self.root, textvariable=self.var_status, relief="sunken", anchor="w").pack(fill="x", side="bottom")

    # ---------- Menampilkan data ----------
    def _isi_tabel(self, data):
        """Mengisi ulang tabel; baris diberi warna jika stok menipis/kedaluwarsa."""
        self.data_tampil = list(data)
        self.tabel.delete(*self.tabel.get_children())
        hari_ini = date.today()
        for barang in self.data_tampil:
            keadaan = status_barang(barang, hari_ini)
            self.tabel.insert("", "end", iid=barang.kode, values=barang.ke_baris(), tags=(keadaan,))

    def _perbarui_status(self, pesan=""):
        """Menampilkan ringkasan agregat (dan pesan terakhir) pada bilah status."""
        ringkasan = self.service.ringkasan()
        teks = (f"Ditampilkan {len(self.data_tampil)} dari {ringkasan['jenis']} barang"
                f"  |  Menipis: {ringkasan['menipis']}  |  Kedaluwarsa: {ringkasan['kedaluwarsa']}"
                f"  |  Total nilai persediaan: {format_rupiah(ringkasan['nilai_persediaan'])}")
        if pesan:
            teks = pesan + "   ||   " + teks
        self.var_status.set(teks)

    # ---------- Aksi ----------
    def _cari(self):
        """Menampilkan barang yang cocok dengan kata kunci pada kolom Cari."""
        self._isi_tabel(self.service.cari(self.var_cari.get()))
        self._perbarui_status()

    def _reset(self):
        """Mengosongkan kolom Cari dan menampilkan seluruh barang."""
        self.var_cari.set("")
        self._isi_tabel(self.service.data)
        self._perbarui_status()

    def _tampil_menipis(self):
        """Menampilkan hanya barang dengan stok menipis."""
        self._isi_tabel(self.service.barang_menipis())
        self._perbarui_status("Menampilkan barang dengan stok menipis")

    def _tampil_kedaluwarsa(self):
        """Menampilkan hanya barang yang sudah kedaluwarsa."""
        self._isi_tabel(self.service.barang_kedaluwarsa())
        self._perbarui_status("Menampilkan barang kedaluwarsa")

    def _urutkan(self, kolom):
        """Mengurutkan data yang tampil; klik berulang membalik arah."""
        menurun = not self.urutan_menurun.get(kolom, True)
        self.urutan_menurun = {kolom: menurun}
        self._isi_tabel(self.service.urutkan(self.data_tampil, kolom, menurun))
        self._perbarui_status()

    def _pilih_baris(self, _event):
        """Mengisi form dengan data baris yang dipilih di tabel."""
        terpilih = self.tabel.selection()
        if len(terpilih) == 0:
            return
        for barang in self.service.data:
            if barang.kode == terpilih[0]:
                for kolom, nilai in zip(KOLOM, barang.ke_baris()):
                    self.var_form[kolom].set(nilai)
                break

    def _ambil_form(self):
        """Mengambil isi form sebagai dictionary."""
        isian = {}
        for kolom in KOLOM:
            isian[kolom] = self.var_form[kolom].get()
        return isian

    def _bersihkan_form(self):
        """Mengosongkan seluruh isian pada form."""
        for var in self.var_form.values():
            var.set("")

    def _jalankan(self, aksi, pesan_sukses):
        """Menjalankan aksi service; galat validasi ditampilkan, bukan crash."""
        try:
            aksi()
        except ValueError as galat:
            messagebox.showerror("Input tidak valid", str(galat))
            return
        self._isi_tabel(self.service.data)
        self._bersihkan_form()
        self._perbarui_status(pesan_sukses)

    def _tambah(self):
        """Menambah barang baru dari isian form."""
        self._jalankan(lambda: self.service.tambah(**self._ambil_form()), "Data berhasil ditambahkan")

    def _ubah(self):
        """Mengubah barang yang kodenya ada pada form."""
        isian = self._ambil_form()
        kode = isian.pop("kode")
        self._jalankan(lambda: self.service.ubah(kode, **isian), "Data berhasil diubah")

    def _hapus(self):
        """Menghapus barang yang kodenya ada pada form (setelah konfirmasi)."""
        kode = self.var_form["kode"].get()
        if kode and messagebox.askyesno("Konfirmasi", f"Hapus barang {kode}?"):
            self._jalankan(lambda: self.service.hapus(kode), "Data berhasil dihapus")
