"""Titik masuk aplikasi StokBidan (stok obat dan alat praktik bidan)."""

import os                    # os: menyusun path file data
import tkinter as tk         # tkinter: membuat jendela utama

from stok_bidan.services import ServiceStok   # ServiceStok: logika pengolahan data
from stok_bidan.storage import PenyimpananCSV   # PenyimpananCSV: baca/tulis file CSV
from stok_bidan.ui import AplikasiStok   # AplikasiStok: tampilan Tkinter


def main():
    """Menyiapkan penyimpanan, service, lalu menjalankan jendela Tkinter."""
    lokasi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "barang.csv")
    service = ServiceStok(PenyimpananCSV(lokasi))
    root = tk.Tk()
    AplikasiStok(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()
