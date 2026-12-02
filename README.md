# Analisis Kompleksitas Algoritma: Iteratif vs Rekursif

Tugas Besar Mata Kuliah **Analisis Kompleksitas Algoritma (AKA)** — Semester Ganjil 2026/2027.

## Studi Kasus
**Penghitungan Total Harga Barang pada Keranjang Belanja (E-Commerce)**

Membandingkan efisiensi algoritma **iteratif** dan **rekursif** dalam menghitung total harga belanjaan (`sum(harga[i] * qty[i])`) berdasarkan kompleksitas waktu teoritis ($\Theta(n)$), kompleksitas ruang ($O(1)$ vs $O(n)$), serta pengujian *running time* pada berbagai ukuran input ($n$).

## Anggota Kelompok
- *Boy Rohtuah Tumanggor (108102500004) *
- *Hana Nayla Syakura (108102500005) *
- *Juan Kerhil Waso Hasi (108102500014) *

## Struktur Proyek
```text
TUBES/
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   └── main.py                  # Aplikasi CLI utama (iteratif vs rekursif)
├── tests/
│   └── test_algoritma.py        # Unit test kebenaran kedua algoritma
├── results/
│   ├── hasil_running_time.csv   # Data hasil benchmark running time
│   └── grafik_running_time.png  # Visualisasi grafik perbandingan
└── docs/
    └── laporan.md               # Draf laporan Tugas Besar
```

## Cara Menjalankan

1. **Install dependensi** (opsional, untuk menyimpan grafik PNG):
   ```bash
   pip install -r requirements.txt
   ```

2. **Jalankan aplikasi**:
   ```bash
   python src/main.py
   ```

3. **Jalankan unit test**:
   ```bash
   python -m unittest discover -s tests
   ```

## Ringkasan Kompleksitas

| Aspek | Algoritma Iteratif | Algoritma Rekursif |
|---|---|---|
| **Kompleksitas Waktu** | $\Theta(n)$ | $\Theta(n)$ |
| **Best Case / Worst Case** | $\Theta(n)$ / $\Theta(n)$ ($\Theta(1)$ jika $n=0$) | $\Theta(n)$ / $\Theta(n)$ ($\Theta(1)$ jika $n=0$) |
| **Kompleksitas Ruang** | $O(1)$ | $O(n)$ (*call stack*) |
| **Keunggulan** | Lebih cepat, bebas *stack overflow* | Menggambarkan relasi rekurens $T(n) = T(n-1) + c$ |

![Grafik Running Time](results/grafik_running_time.png)
