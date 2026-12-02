"""
KERANJANG BELANJA: Iteratif vs Rekursif
Analisis Kompleksitas Algoritma - menghitung total harga barang

Alur program:
  1. Kelola keranjang   -> isi / ubah / hapus barang sendiri
  2. Hitung total       -> lihat CARA kerja iteratif & rekursif langkah demi langkah
  3. Uji performa       -> bandingkan running time (tabel + grafik + kesimpulan)
"""

import csv
import os
import random
import sys
import threading
import time

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")

BATAS_REKURSIF = 200_000   # disesuaikan otomatis di siapkan_stack()

# Keranjang awal (bisa diubah di menu 1)
keranjang = [
    {"nama": "Beras 5kg",     "harga": 68_000, "qty": 1},
    {"nama": "Minyak Goreng", "harga": 18_500, "qty": 2},
    {"nama": "Telur 1kg",     "harga": 30_000, "qty": 1},
    {"nama": "Gula 1kg",      "harga": 17_000, "qty": 3},
    {"nama": "Mie Instan",    "harga": 3_500,  "qty": 10},
]


# ==================================================================
# ALGORITMA INTI
# ==================================================================
def total_iteratif(harga, jumlah):
    """Iteratif: satu loop.  Waktu Theta(n), memori O(1)."""
    total = 0
    for i in range(len(harga)):
        total += harga[i] * jumlah[i]
    return total


def total_rekursif(harga, jumlah, n):
    """Rekursif: T(n) = T(n-1) + c.  Waktu Theta(n), memori O(n) (call stack)."""
    if n == 0:
        return 0
    return harga[n - 1] * jumlah[n - 1] + total_rekursif(harga, jumlah, n - 1)


# ==================================================================
# UTILITAS
# ==================================================================
def rp(x):
    return f"Rp {x:,}".replace(",", ".")


def garis(char="=", n=70):
    print(char * n)


def judul(teks):
    print()
    garis()
    print(f"  {teks}")
    garis()


def baca_int(prompt, default=None, minimum=0):
    teks = f"{prompt} [{default}]: " if default is not None else f"{prompt}: "
    s = input(teks).strip()
    if not s:
        return default
    try:
        v = int(s.replace(",", "").replace(".", "").replace("_", ""))
    except ValueError:
        print("  ! Input tidak valid.")
        return default
    if v < minimum:
        print(f"  ! Nilai minimal {minimum}.")
        return default
    return v


def pilih_algoritma(default="3"):
    print("\nPilih algoritma:")
    print("  1. Iteratif")
    print("  2. Rekursif")
    print("  3. Keduanya (dibandingkan)")
    p = input(f"Pilih [{default}]: ").strip() or default
    if p not in ("1", "2", "3"):
        print("  ! Pilihan tidak valid, memakai Keduanya.")
        p = "3"
    return p in ("1", "3"), p in ("2", "3")


def ukur(fungsi, ulang):
    """Rata-rata waktu dalam mikrodetik."""
    fungsi()  # warm-up
    mulai = time.perf_counter_ns()
    for _ in range(ulang):
        fungsi()
    return (time.perf_counter_ns() - mulai) / ulang / 1_000


# ==================================================================
# MENU 1: KELOLA KERANJANG
# ==================================================================
def tampilkan_keranjang():
    print(f"\n{'No':>3} | {'Nama Barang':<20} | {'Harga':>12} | {'Qty':>4} | {'Subtotal':>13}")
    garis("-", 64)
    if not keranjang:
        print("  (keranjang kosong)")
    for i, b in enumerate(keranjang, 1):
        print(f"{i:>3} | {b['nama']:<20} | {rp(b['harga']):>12} | {b['qty']:>4} | "
              f"{rp(b['harga'] * b['qty']):>13}")
    garis("-", 64)
    h = [b["harga"] for b in keranjang]
    q = [b["qty"] for b in keranjang]
    print(f"  Jumlah jenis barang : {len(keranjang)}")
    print(f"  TOTAL BELANJA       : {rp(total_iteratif(h, q))}")


def pilih_nomor(aksi):
    if not keranjang:
        print("  Keranjang masih kosong.")
        return None
    no = baca_int(f"Nomor barang yang mau {aksi} (1-{len(keranjang)})", None, 1)
    if no is None or no > len(keranjang):
        print("  ! Nomor tidak valid.")
        return None
    return no - 1


def tambah_barang():
    nama = input("Nama barang: ").strip()
    if not nama:
        print("  ! Nama tidak boleh kosong.")
        return
    harga = baca_int("Harga satuan (Rp)", None, 0)
    qty = baca_int("Jumlah", None, 1)
    if harga is None or qty is None:
        print("  ! Dibatalkan: harga/jumlah tidak valid.")
        return
    keranjang.append({"nama": nama, "harga": harga, "qty": qty})
    print(f"  OK: '{nama}' ditambahkan.")


def ubah_barang():
    i = pilih_nomor("diubah")
    if i is None:
        return
    b = keranjang[i]
    print("  (tekan Enter saja kalau tidak mau mengubah bagian itu)")
    nama = input(f"Nama baru [{b['nama']}]: ").strip()
    b["harga"] = baca_int("Harga baru", b["harga"], 0)
    b["qty"] = baca_int("Jumlah baru", b["qty"], 1)
    if nama:
        b["nama"] = nama
    print("  OK: barang diperbarui.")


def hapus_barang():
    i = pilih_nomor("dihapus")
    if i is None:
        return
    print(f"  OK: '{keranjang.pop(i)['nama']}' dihapus.")


def menu_keranjang():
    while True:
        judul("KELOLA KERANJANG")
        tampilkan_keranjang()
        print("\n  a. Tambah barang   b. Ubah barang   c. Hapus barang   d. Kembali")
        p = input("Pilih [a-d]: ").strip().lower()
        if p == "a":
            tambah_barang()
        elif p == "b":
            ubah_barang()
        elif p == "c":
            hapus_barang()
        elif p == "d":
            return
        else:
            print("  ! Pilihan tidak valid.")


# ==================================================================
# MENU 2: HITUNG TOTAL (dengan penjelasan langkah demi langkah)
# ==================================================================
def demo_iteratif(harga, jumlah):
    print("\n[ITERATIF] total = 0, lalu loop dari barang pertama sampai terakhir:")
    total = 0
    for i in range(len(harga)):
        total += harga[i] * jumlah[i]
        print(f"  barang ke-{i + 1}: + ({rp(harga[i])} x {jumlah[i]})  -> total sementara {rp(total)}")
    return total


def demo_rekursif(harga, jumlah, n, kedalaman=0):
    pad = "  " * kedalaman
    print(f"{pad}hitung({n}) dipanggil" + ("" if n else "  <- BASE CASE, kembalikan 0"))
    if n == 0:
        return 0
    sub = demo_rekursif(harga, jumlah, n - 1, kedalaman + 1)
    hasil = sub + harga[n - 1] * jumlah[n - 1]
    print(f"{pad}hitung({n}) selesai: {rp(sub)} + ({rp(harga[n - 1])} x {jumlah[n - 1]}) = {rp(hasil)}")
    return hasil


def menu_hitung():
    judul("HITUNG TOTAL BELANJA")
    if not keranjang:
        print("  Keranjang kosong. Isi dulu lewat menu 1.")
        return
    tampilkan_keranjang()
    pakai_i, pakai_r = pilih_algoritma()
    harga = [b["harga"] for b in keranjang]
    jumlah = [b["qty"] for b in keranjang]
    n = len(harga)

    hasil = {}
    if pakai_i:
        hasil["Iteratif"] = demo_iteratif(harga, jumlah)
    if pakai_r:
        if n > 15:
            print(f"\n[REKURSIF] (barang {n} > 15, jejak pemanggilan tidak ditampilkan)")
            hasil["Rekursif"] = total_rekursif(harga, jumlah, n)
        else:
            print("\n[REKURSIF] fungsi memanggil dirinya sendiri sampai keranjang kosong,")
            print("           lalu hasil dijumlahkan saat kembali (naik):")
            hasil["Rekursif"] = demo_rekursif(harga, jumlah, n)

    print("\n--- HASIL ---")
    for nama, v in hasil.items():
        print(f"  Total ({nama:<8}) : {rp(v)}")
    if len(hasil) == 2:
        print(f"  Kedua hasil sama?     : {'YA' if len(set(hasil.values())) == 1 else 'TIDAK'}")

    print("\n--- WAKTU EKSEKUSI untuk keranjang ini (rata-rata 2000x) ---")
    if pakai_i:
        print(f"  Iteratif : {ukur(lambda: total_iteratif(harga, jumlah), 2000):.3f} mikrodetik")
    if pakai_r:
        print(f"  Rekursif : {ukur(lambda: total_rekursif(harga, jumlah, n), 2000):.3f} mikrodetik")
    print(f"  (n = {n} barang, sangat kecil. Untuk n besar lihat menu 3.)")


# ==================================================================
# MENU 3: UJI PERFORMA
# ==================================================================
def buat_data_uji(n, seed=42):
    rng = random.Random(seed)
    return ([rng.randint(1_000, 500_000) for _ in range(n)],
            [rng.randint(1, 10) for _ in range(n)])


def minta_ukuran():
    print("\nTentukan INPUT SIZE (n = jumlah barang di keranjang uji):")
    n_max = baca_int("  n maksimum", 10_000, 1)
    titik = baca_int("  berapa titik pengujian (misal 10)", 10, 2)
    ukuran = {1} | {max(1, n_max * k // titik) for k in range(1, titik + 1)}
    return sorted(ukuran)


def jalankan_uji(ukuran, pakai_i, pakai_r):
    data = []
    for n in ukuran:
        harga, jumlah = buat_data_uji(n)
        ulang = max(3, min(100, 100_000 // n))
        d = {"n": n, "iter": None, "rek": None}
        if pakai_i:
            d["iter"] = ukur(lambda: total_iteratif(harga, jumlah), ulang)
        if pakai_r:
            if n <= BATAS_REKURSIF:
                d["rek"] = ukur(lambda: total_rekursif(harga, jumlah, n), ulang)
            else:
                print(f"  ! n={n:,} dilewati untuk rekursif (batas {BATAS_REKURSIF:,})")
        print(f"  selesai n = {n:,}")
        data.append(d)
    return data


def f2(x):
    return "-" if x is None else f"{x:,.2f}"


def tabel(data):
    print("\nTABEL RUNNING TIME")
    print("  us  = mikrodetik (waktu total)   |   ns/brg = nanodetik per barang (waktu / n)")
    garis("-", 74)
    print(f"{'n':>9} | {'Iteratif us':>12} | {'Rekursif us':>12} | {'Iter ns/brg':>11} | "
          f"{'Rek ns/brg':>10} | {'R/I':>5}")
    garis("-", 74)
    for d in data:
        n, i, r = d["n"], d["iter"], d["rek"]
        ni = f"{i * 1000 / n:,.1f}" if i is not None else "-"
        nr = f"{r * 1000 / n:,.1f}" if r is not None else "-"
        rasio = f"{r / i:.1f}x" if i and r else "-"
        print(f"{n:>9,} | {f2(i):>12} | {f2(r):>12} | {ni:>11} | {nr:>10} | {rasio:>5}")
    garis("-", 74)


def singkat(n):
    return f"{n // 1000}k" if n >= 1000 and n % 1000 == 0 else str(n)


def grafik(data, tinggi=12, lebar=7):
    nilai = [v for d in data for v in (d["iter"], d["rek"]) if v is not None]
    if not nilai:
        return
    maks = max(nilai)
    print("\nGRAFIK RUNNING TIME   (sumbu tegak = waktu mikrodetik, sumbu datar = n barang)")
    print("  I = Iteratif    R = Rekursif    * = keduanya di titik yang sama\n")
    for r in range(tinggi, 0, -1):
        isi = ""
        for d in data:
            sel = [(k, d[k]) for k in ("iter", "rek") if d[k] is not None]
            huruf = {"iter": "I", "rek": "R"}
            ada = {huruf[k] for k, v in sel if max(1, -(-int(v / maks * tinggi * 1000) // 1000)) == r}
            c = "*" if len(ada) == 2 else (ada.pop() if ada else " ")
            isi += c.center(lebar)
        print(f"{maks * r / tinggi:>10,.2f} |{isi}")
    print(f"{'':>10} +{'-' * (lebar * len(data))}")
    print(f"{'n =':>10}  " + "".join(singkat(d["n"]).center(lebar) for d in data))


def kesimpulan(data):
    print("\nKESIMPULAN OTOMATIS")
    besar = [d for d in data if d["n"] >= 100]
    pair = [d for d in besar if d["iter"] and d["rek"]]
    if pair:
        rata = sum(d["rek"] / d["iter"] for d in pair) / len(pair)
        print(f"  1. Untuk n >= 100, rekursif rata-rata {rata:.1f}x LEBIH LAMBAT dari iteratif.")
        print("     Sebabnya: setiap pemanggilan fungsi rekursif punya biaya tambahan (overhead).")
    for nama, k in (("Iteratif", "iter"), ("Rekursif", "rek")):
        v = [d[k] * 1000 / d["n"] for d in besar if d[k] is not None]
        if len(v) >= 2:
            print(f"  2. [{nama}] waktu per barang ~ {min(v):.0f}-{max(v):.0f} ns "
                  f"(hampir konstan) -> pertumbuhan LINEAR, Theta(n)." if nama == "Iteratif"
                  else f"     [{nama}] waktu per barang ~ {min(v):.0f}-{max(v):.0f} ns "
                  f"(hampir konstan) -> pertumbuhan LINEAR, Theta(n).")
    print("  3. Kedua algoritma sama-sama Theta(n): n naik 10x -> waktu naik ~10x.")
    print("     Beda kecepatan hanya konstanta, bukan beda kelas kompleksitas.")
    print("  4. Memori: iteratif O(1), rekursif O(n) karena menumpuk n pemanggilan di call stack.")
    print("  5. Best & Worst Case: keduanya tetap Theta(n) karena seluruh n barang harus dijumlahkan (n=0 -> Theta(1)).")


def simpan(data):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    csv_path = os.path.join(RESULTS_DIR, "hasil_running_time.csv")
    png_path = os.path.join(RESULTS_DIR, "grafik_running_time.png")
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "iteratif_us", "rekursif_us"])
        for d in data:
            w.writerow([d["n"], d["iter"], d["rek"]])
    print(f"\nFile tersimpan: {csv_path}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(grafik PNG dilewati: jalankan 'pip install matplotlib' untuk membuatnya)")
        return
    xs = [d["n"] for d in data]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    for k, label, mk in (("iter", "Iteratif", "o-"), ("rek", "Rekursif", "s-")):
        if any(d[k] is not None for d in data):
            ax[0].plot(xs, [d[k] for d in data], mk, label=label)
            ax[1].plot(xs, [None if d[k] is None else d[k] * 1000 / d["n"] for d in data], mk, label=label)
    ax[0].set(title="Running time vs ukuran input", xlabel="n (jumlah barang)", ylabel="mikrodetik")
    ax[1].set(title="Waktu per barang (konstan = linear)", xlabel="n (jumlah barang)", ylabel="nanodetik / barang")
    for a in ax:
        a.grid(alpha=0.3)
        a.legend()
    plt.tight_layout()
    plt.savefig(png_path, dpi=150)
    plt.close()
    print(f"File tersimpan: {png_path}")


def menu_uji():
    judul("UJI PERFORMA: ITERATIF vs REKURSIF")
    print("Data uji dibuat OTOMATIS (harga & jumlah acak) sebanyak n barang,")
    print("karena untuk n ribuan tidak mungkin diketik manual.")
    pakai_i, pakai_r = pilih_algoritma()
    ukuran = minta_ukuran()
    print(f"\nMenguji n = {', '.join(f'{n:,}' for n in ukuran)} ...")
    data = jalankan_uji(ukuran, pakai_i, pakai_r)
    tabel(data)
    grafik(data)
    if pakai_i and pakai_r:
        kesimpulan(data)
    simpan(data)


# ==================================================================
# MENU UTAMA
# ==================================================================
def program_utama():
    while True:
        judul("KERANJANG BELANJA - ITERATIF vs REKURSIF")
        print("  1. Kelola keranjang      (tambah / ubah / hapus barang)")
        print("  2. Hitung total belanja  (lihat cara kerja tiap algoritma)")
        print("  3. Uji performa          (bandingkan running time + grafik)")
        print("  4. Keluar")
        garis()
        p = input("Pilih menu [1-4]: ").strip()
        if p == "1":
            menu_keranjang()
        elif p == "2":
            menu_hitung()
        elif p == "3":
            menu_uji()
        elif p == "4":
            print("Terima kasih!")
            return
        else:
            print("  ! Pilihan tidak valid.")


def siapkan_stack():
    """Pakai stack sebesar mungkin; turun ukuran kalau OS menolak."""
    global BATAS_REKURSIF
    for mb in (512, 256, 128, 64, 32, 16):
        try:
            threading.stack_size(mb * 1024 * 1024)
            BATAS_REKURSIF = min(BATAS_REKURSIF, mb * 1024 // 2)
            return mb
        except (ValueError, RuntimeError):
            continue
    BATAS_REKURSIF = 5_000
    return None


if __name__ == "__main__":
    siapkan_stack()
    sys.setrecursionlimit(BATAS_REKURSIF + 1_000)
    t = threading.Thread(target=program_utama)
    t.start()
    t.join()