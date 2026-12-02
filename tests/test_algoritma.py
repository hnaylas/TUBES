import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from main import buat_data_uji, total_iteratif, total_rekursif  # noqa: E402


class TestKeranjangBelanja(unittest.TestCase):
    def test_keranjang_kosong(self):
        self.assertEqual(total_iteratif([], []), 0)
        self.assertEqual(total_rekursif([], [], 0), 0)

    def test_satu_barang(self):
        harga = [15_000]
        qty = [3]
        self.assertEqual(total_iteratif(harga, qty), 45_000)
        self.assertEqual(total_rekursif(harga, qty, 1), 45_000)

    def test_banyak_barang(self):
        harga = [68_000, 18_500, 30_000, 17_000, 3_500]
        qty = [1, 2, 1, 3, 10]
        expected = 221_000
        self.assertEqual(total_iteratif(harga, qty), expected)
        self.assertEqual(total_rekursif(harga, qty, len(harga)), expected)

    def test_konsistensi_data_acak(self):
        for n in (1, 10, 100, 500):
            harga, qty = buat_data_uji(n, seed=123)
            self.assertEqual(
                total_iteratif(harga, qty),
                total_rekursif(harga, qty, n),
            )


if __name__ == "__main__":
    unittest.main()
