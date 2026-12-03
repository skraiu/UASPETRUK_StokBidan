"""Modul algoritma: algoritma pengurutan dan pencarian yang dipakai aplikasi.

Seluruh fungsi tidak mengubah list asli, dan tidak bergantung pada UI
sehingga mudah diuji.
"""


def insertion_sort(data, key=lambda x: x, menurun=False):
    """Insertion Sort (VERSI SEBELUM REFACTORING), kompleksitas O(n^2).

    Disimpan sebagai pembanding terhadap merge_sort pada tabel refactoring.

    Args:
        data   : list yang akan diurutkan (tidak diubah, dikembalikan salinan).
        key    : fungsi (boleh lambda) pengambil nilai pembanding.
        menurun: True untuk urutan menurun.
    """
    hasil = list(data)
    for i in range(1, len(hasil)):
        sisip = hasil[i]
        j = i - 1
        # Geser elemen yang posisinya salah ke kanan.
        while j >= 0:
            if menurun:
                salah_posisi = key(hasil[j]) < key(sisip)
            else:
                salah_posisi = key(hasil[j]) > key(sisip)
            if not salah_posisi:
                break
            hasil[j + 1] = hasil[j]
            j -= 1
        hasil[j + 1] = sisip
    return hasil


def merge_sort(data, key=lambda x: x, menurun=False):
    """Merge Sort (VERSI SESUDAH REFACTORING), kompleksitas O(n log n).

    Algoritma rekursif: bagi list menjadi dua, urutkan masing-masing,
    lalu gabungkan. Bersifat stabil (urutan elemen sama nilai tetap).

    Args:
        data   : list yang akan diurutkan (tidak diubah, dikembalikan salinan).
        key    : fungsi (boleh lambda) pengambil nilai pembanding.
        menurun: True untuk urutan menurun.
    """
    # Base case: list kosong atau satu elemen sudah terurut.
    if len(data) <= 1:
        return list(data)

    # Recursive case: bagi dua lalu urutkan tiap bagian.
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, menurun)
    kanan = merge_sort(data[tengah:], key, menurun)

    # Gabungkan dua bagian yang sudah terurut.
    hasil = []
    i = 0
    j = 0
    while i < len(kiri) and j < len(kanan):
        if menurun:
            ambil_kiri = key(kiri[i]) >= key(kanan[j])
        else:
            ambil_kiri = key(kiri[i]) <= key(kanan[j])
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def binary_search(data, target, key=lambda x: x):
    """Binary Search, kompleksitas O(log n). Data WAJIB sudah terurut naik.

    Returns:
        Indeks elemen yang ditemukan, atau -1 jika tidak ada.
    """
    indeks_awal = 0
    indeks_akhir = len(data) - 1
    while indeks_awal <= indeks_akhir:
        indeks_tengah = (indeks_awal + indeks_akhir) // 2
        nilai_tengah = key(data[indeks_tengah])
        if nilai_tengah == target:
            return indeks_tengah          # data ditemukan
        elif nilai_tengah < target:
            indeks_awal = indeks_tengah + 1   # cari di bagian kanan
        else:
            indeks_akhir = indeks_tengah - 1  # cari di bagian kiri
    return -1                              # data tidak ditemukan
