"""
Analisis Kompleksitas Algoritma Iteratif vs Rekursif
Studi kasus: Penghitungan total harga barang pada keranjang belanja (e-commerce)

Fitur aplikasi:
 1. Antarmuka utama (menu terminal)
 2. User memilih algoritma: iteratif / rekursif / bandingkan keduanya
 3. User menentukan input size (menu 1 dan 2)
 4. Tabel perbandingan running time
 5. Visualisasi grafik running time (ASCII di terminal + PNG & CSV)
 6. Kelola keranjang: tambah, ubah, hapus barang (total dihitung 2 algoritma)
"""

import csv
import random
import sys
import threading
import time

# ------------------------------------------------------------------
# Konfigurasi
# ------------------------------------------------------------------
JUMLAH_ULANG = 20          # tiap ukuran input diukur berkali-kali lalu dirata-rata
BATAS_REKURSIF = 200_000   # batas aman n untuk versi rekursif (disesuaikan di siapkan_stack)

# Ukuran input untuk menu "Bandingkan" (langsung jalan, tanpa input)
UKURAN_BANDING = [1, 10, 50, 100, 500, 1000, 5000, 10000, 50000]

# Keranjang awal (bisa diubah user lewat menu "Kelola keranjang")
keranjang = [
    {"nama": "Beras 5kg",     "harga": 68_000, "qty": 1},
    {"nama": "Minyak Goreng", "harga": 18_500, "qty": 2},
    {"nama": "Telur 1kg",     "harga": 30_000, "qty": 1},
    {"nama": "Gula 1kg",      "harga": 17_000, "qty": 3},
    {"nama": "Mie Instan",    "harga": 3_500,  "qty": 10},
]


# ------------------------------------------------------------------
# Data keranjang belanja (untuk pengujian running time)
# ------------------------------------------------------------------
def buat_keranjang(n, seed=42):
    """Buat keranjang acak berisi n barang: list harga dan list jumlah."""
    rng = random.Random(seed)
    harga = [rng.randint(1_000, 500_000) for _ in range(n)]
    jumlah = [rng.randint(1, 10) for _ in range(n)]
    return harga, jumlah


# ------------------------------------------------------------------
# Algoritma
# ------------------------------------------------------------------
def total_iteratif(harga, jumlah):
    """Iteratif: satu loop. Waktu Theta(n), memori O(1)."""
    total = 0
    for i in range(len(harga)):
        total += harga[i] * jumlah[i]
    return total


def total_rekursif(harga, jumlah, n):
    """Rekursif: T(n) = T(n-1) + c. Waktu Theta(n), memori O(n) (call stack)."""
    if n == 0:                       # base case
        return 0
    return harga[n - 1] * jumlah[n - 1] + total_rekursif(harga, jumlah, n - 1)


# ------------------------------------------------------------------
# Pengukuran running time
# ------------------------------------------------------------------
def ukur(fungsi, ulang=JUMLAH_ULANG):
    """Kembalikan (rata-rata waktu dalam mikrodetik, hasil fungsi)."""
    hasil = fungsi()                                   # warm-up
    mulai = time.perf_counter_ns()
    for _ in range(ulang):
        fungsi()
    selesai = time.perf_counter_ns()
    return (selesai - mulai) / ulang / 1_000, hasil


def jalankan_pengujian(ukuran, pakai_iteratif, pakai_rekursif):
    """Jalankan pengujian untuk semua ukuran input, kembalikan list hasil."""
    data = []
    for n in ukuran:
        harga, jumlah = buat_keranjang(n)
        t_iter = t_rek = None
        h_iter = h_rek = None

        if pakai_iteratif:
            t_iter, h_iter = ukur(lambda: total_iteratif(harga, jumlah))
        if pakai_rekursif:
            if n <= BATAS_REKURSIF:
                t_rek, h_rek = ukur(lambda: total_rekursif(harga, jumlah, n))
            else:
                print(f"  [!] n={n} dilewati untuk rekursif (> {BATAS_REKURSIF})")

        if h_iter is not None and h_rek is not None and h_iter != h_rek:
            print(f"  [!] PERINGATAN: hasil beda pada n={n}")

        data.append({"n": n, "iteratif": t_iter, "rekursif": t_rek})
    return data


# ------------------------------------------------------------------
# Tampilan: tabel dan grafik
# ------------------------------------------------------------------
def fmt(x):
    return "-" if x is None else f"{x:,.2f}"


def cetak_tabel(data):
    print("\n" + "=" * 62)
    print(f"{'n':>10} | {'Iteratif (us)':>15} | {'Rekursif (us)':>15} | {'Rasio R/I':>8}")
    print("-" * 62)
    for d in data:
        rasio = "-"
        if d["iteratif"] and d["rekursif"]:
            rasio = f"{d['rekursif'] / d['iteratif']:.2f}x"
        print(f"{d['n']:>10,} | {fmt(d['iteratif']):>15} | {fmt(d['rekursif']):>15} | {rasio:>8}")
    print("=" * 62)


def grafik_ascii(data, lebar=50):
    """Grafik batang horizontal di terminal. I = iteratif, R = rekursif."""
    nilai = [v for d in data for v in (d["iteratif"], d["rekursif"]) if v is not None]
    if not nilai:
        return
    maks = max(nilai)
    print("\nGRAFIK RUNNING TIME (mikrodetik)   [I] iteratif   [R] rekursif")
    print("-" * (lebar + 22))
    for d in data:
        print(f"n = {d['n']:,}")
        for kode, kunci in (("I", "iteratif"), ("R", "rekursif")):
            v = d[kunci]
            if v is None:
                continue
            panjang = max(1, int(v / maks * lebar))
            print(f"  [{kode}] {'#' * panjang} {v:,.2f}")
    print("-" * (lebar + 22))


def simpan_csv(data, nama="hasil_running_time.csv"):
    with open(nama, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "iteratif_us", "rekursif_us"])
        for d in data:
            w.writerow([d["n"], d["iteratif"], d["rekursif"]])
    print(f"CSV disimpan: {nama}")


def simpan_grafik_png(data, nama="grafik_running_time.png"):
    """Grafik garis dengan matplotlib (opsional, jika terpasang)."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib belum terpasang -> jalankan: pip install matplotlib")
        return
    xs = [d["n"] for d in data]
    plt.figure(figsize=(8, 5))
    if any(d["iteratif"] is not None for d in data):
        plt.plot(xs, [d["iteratif"] for d in data], "o-", label="Iteratif")
    if any(d["rekursif"] is not None for d in data):
        plt.plot(xs, [d["rekursif"] for d in data], "s-", label="Rekursif")
    plt.xlabel("Ukuran input (n barang)")
    plt.ylabel("Running time (mikrodetik)")
    plt.title("Total Harga Keranjang Belanja: Iteratif vs Rekursif")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(nama, dpi=150)
    plt.close()
    print(f"Grafik PNG disimpan: {nama}")


# ------------------------------------------------------------------
# Input user
# ------------------------------------------------------------------
def baca_int(prompt, default=None, minimum=0):
    """Baca integer; kalau kosong/tidak valid -> default (atau None)."""
    teks = f"{prompt} [{default}]: " if default is not None else f"{prompt}: "
    s = input(teks).strip()
    if not s:
        return default
    try:
        v = int(s.replace(",", "").replace(".", "").replace("_", ""))
    except ValueError:
        print("  Input tidak valid.")
        return default
    if v < minimum:
        print(f"  Nilai minimal {minimum}.")
        return default
    return v


def minta_ukuran():
    print("\nTentukan ukuran input (jumlah barang di keranjang):")
    print("  1. Otomatis (n maksimum + kelipatan)")
    print("  2. Manual (daftar n dipisah koma, mis: 1,10,100,1000)")
    pilih = input("Pilih [1]: ").strip() or "1"

    if pilih == "2":
        mentah = input("Masukkan daftar n: ")
        try:
            ukuran = sorted({int(x) for x in mentah.replace(" ", "").split(",") if int(x) > 0})
        except ValueError:
            ukuran = []
        if not ukuran:
            print("  Daftar tidak valid, memakai 1,10,100,1000.")
            ukuran = [1, 10, 100, 1000]
        return ukuran

    n_max = baca_int("  n maksimum", 1000, minimum=1)
    step = baca_int("  kelipatan", max(1, n_max // 10), minimum=1)
    ukuran = [1] + list(range(step, n_max + 1, step))
    return sorted(set(ukuran))


# ------------------------------------------------------------------
# Keranjang belanja: lihat, tambah, ubah, hapus
# ------------------------------------------------------------------
def hitung_total_keranjang():
    """Hitung total keranjang dengan kedua algoritma."""
    harga = [b["harga"] for b in keranjang]
    jumlah = [b["qty"] for b in keranjang]
    return total_iteratif(harga, jumlah), total_rekursif(harga, jumlah, len(harga))


def tampilkan_keranjang():
    print(f"\n{'No':>3} | {'Nama Barang':<20} | {'Harga':>10} | {'Qty':>4} | {'Subtotal':>12}")
    print("-" * 62)
    if not keranjang:
        print("  (keranjang kosong)")
    for i, b in enumerate(keranjang, start=1):
        print(f"{i:>3} | {b['nama']:<20} | {b['harga']:>10,} | {b['qty']:>4} | "
              f"{b['harga'] * b['qty']:>12,}")
    print("-" * 62)
    t_i, t_r = hitung_total_keranjang()
    print(f"Total (iteratif): Rp {t_i:,}")
    print(f"Total (rekursif): Rp {t_r:,}")
    print(f"Hasil kedua algoritma sama: {'YA' if t_i == t_r else 'TIDAK'}")


def pilih_nomor(aksi):
    if not keranjang:
        print("Keranjang masih kosong.")
        return None
    no = baca_int(f"Nomor barang yang mau {aksi} (1-{len(keranjang)})", None, minimum=1)
    if no is None or no > len(keranjang):
        print("Nomor tidak valid.")
        return None
    return no - 1


def tambah_barang():
    nama = input("Nama barang: ").strip()
    if not nama:
        print("Nama tidak boleh kosong.")
        return
    harga = baca_int("Harga satuan (Rp)", None, minimum=0)
    qty = baca_int("Jumlah", None, minimum=1)
    if harga is None or qty is None:
        print("Batal: harga/jumlah tidak valid.")
        return
    keranjang.append({"nama": nama, "harga": harga, "qty": qty})
    print(f"'{nama}' ditambahkan.")


def ubah_barang():
    i = pilih_nomor("diubah")
    if i is None:
        return
    b = keranjang[i]
    print("(kosongkan lalu Enter kalau tidak mau diubah)")
    nama = input(f"Nama baru [{b['nama']}]: ").strip()
    harga = baca_int("Harga baru", b["harga"], minimum=0)
    qty = baca_int("Jumlah baru", b["qty"], minimum=1)
    if nama:
        b["nama"] = nama
    b["harga"], b["qty"] = harga, qty
    print("Barang diperbarui.")


def hapus_barang():
    i = pilih_nomor("dihapus")
    if i is None:
        return
    b = keranjang.pop(i)
    print(f"'{b['nama']}' dihapus.")


def menu_keranjang():
    while True:
        tampilkan_keranjang()
        print("\n  a. Tambah barang   b. Ubah barang   c. Hapus barang   d. Kembali")
        pilih = input("Pilih [a-d]: ").strip().lower()
        if pilih == "a":
            tambah_barang()
        elif pilih == "b":
            ubah_barang()
        elif pilih == "c":
            hapus_barang()
        elif pilih == "d":
            return
        else:
            print("Pilihan tidak valid.")


# ------------------------------------------------------------------
# Menu utama
# ------------------------------------------------------------------
def tampilkan_menu():
    print("\n" + "=" * 62)
    print("  KERANJANG BELANJA - ITERATIF vs REKURSIF")
    print("  Analisis Kompleksitas Algoritma")
    print("=" * 62)
    print("  1. Jalankan algoritma ITERATIF saja   (input size manual)")
    print("  2. Jalankan algoritma REKURSIF saja   (input size manual)")
    print("  3. BANDINGKAN iteratif vs rekursif    (langsung, otomatis)")
    print("  4. Demo kecil: lihat keranjang & total (langsung)")
    print("  5. Kelola keranjang (tambah / ubah / hapus barang)")
    print("  6. Keluar")
    print("=" * 62)


def tampilkan_hasil(data, simpan=False):
    cetak_tabel(data)
    grafik_ascii(data)
    if simpan:
        simpan_csv(data)
        simpan_grafik_png(data)


def program_utama():
    while True:
        tampilkan_menu()
        pilih = input("Pilih menu [1-6]: ").strip()

        if pilih == "6":
            print("Terima kasih!")
            return

        if pilih == "3":      # bandingkan: langsung jalan, tanpa input
            print(f"\nMembandingkan untuk n = {UKURAN_BANDING}")
            print(f"(tiap ukuran diulang {JUMLAH_ULANG}x, mohon tunggu...)")
            data = jalankan_pengujian(UKURAN_BANDING, True, True)
            tampilkan_hasil(data, simpan=True)    # CSV & PNG otomatis disimpan

        elif pilih == "4":    # demo kecil: langsung tampil, tanpa input
            tampilkan_keranjang()

        elif pilih == "5":
            menu_keranjang()

        elif pilih in ("1", "2"):
            ukuran = minta_ukuran()
            print(f"\nMenguji {len(ukuran)} ukuran input (tiap ukuran diulang {JUMLAH_ULANG}x)...")
            data = jalankan_pengujian(ukuran, pilih == "1", pilih == "2")
            tampilkan_hasil(data)
            if input("\nSimpan CSV & grafik PNG? (y/n) [n]: ").strip().lower() == "y":
                simpan_csv(data)
                simpan_grafik_png(data)
        else:
            print("Pilihan tidak valid.")


def siapkan_stack():
    """
    Coba pakai stack sebesar mungkin (512 MB -> 256 -> ... -> 16 MB).
    Tidak semua OS/lingkungan (Windows, Jupyter, dll) mengizinkan ukuran besar,
    jadi kalau ditolak (ValueError) kita turun ke ukuran yang lebih kecil.
    Batas n rekursif ikut disesuaikan dengan stack yang berhasil didapat.
    """
    global BATAS_REKURSIF
    for mb in (512, 256, 128, 64, 32, 16):
        try:
            threading.stack_size(mb * 1024 * 1024)
            # perkiraan konservatif: ~2 KB stack per pemanggilan rekursif
            BATAS_REKURSIF = min(BATAS_REKURSIF, mb * 1024 * 1024 // 1024 // 2)
            return mb
        except (ValueError, RuntimeError):
            continue
    BATAS_REKURSIF = 5_000
    return None


if __name__ == "__main__":
    mb = siapkan_stack()
    sys.setrecursionlimit(BATAS_REKURSIF + 1_000)
    if mb:
        print(f"[info] stack thread {mb} MB, n rekursif maksimum {BATAS_REKURSIF:,}")
    else:
        print(f"[info] stack default, n rekursif maksimum {BATAS_REKURSIF:,}")
    t = threading.Thread(target=program_utama)
    t.start()
    t.join()
    