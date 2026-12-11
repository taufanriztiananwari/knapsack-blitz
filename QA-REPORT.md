# Tahap 4 — QA Report: 0/1 Knapsack Blitz

Tanggal: 2026-12-11 (WIB). Harness: `qa_test.py` (+ `gen_tests.py`),
dijalankan dengan `python3 -u qa_test.py` (Python 3.12.3 di VM; target
submission Python 3.13 — kode hanya memakai fitur dasar yang sama di keduanya).
Log lengkap run final: `qa_run.log`. **TOTAL FAILURES: 0.**

## 1. Kebenaran

| Uji | Referensi independen | Jumlah case | Hasil |
|---|---|---|---|
| [1] Acak kecil | Brute force enumerasi (`itertools`) | 150 (N ≤ 16) | 150 OK, 0 FAIL (1,41 dtk) |
| [1b] Acak kecil–sedang | Rekursi memoized top-down (jalur kode berbeda) | 500 (N ≤ 20) | 500 OK, 0 FAIL (0,17 dtk) |
| [2] Edge | Brute force (N ≤ 20) / memoized (N > 20) | 20 | 20 OK, 0 FAIL |
| [3] Sedang | Naive DP loop-`for` (referensi independen) | 60 (N 21–80) | 60 OK, 0 FAIL (1,29 dtk) |
| [4] End-to-end stdin/stdout | Output eksak yang diharapkan | 3 skenario | OK semua |
| [5] Cross-check strategi | MITM vs sparse DP; sparse DP vs branch-and-bound | 2 | OK |

Edge case yang diuji (semua OK): N=0; N=0, W=0; item tunggal W=0 / pas / tidak
muat; bobot-0 nilai positif (W=0); bobot-0 + item normal; bobot-0 nilai-0;
nilai-0; semua item terlalu berat; semua item muat; W sangat besar (1.000.000);
item duplikat; case klasik (jawaban 7); case textbook (jawaban 220); nilai
sangat besar (10^9); bobot sangat besar (10^9); 50 item identik (jawaban 25);
bobot berat nilai kecil vs bobot ringan nilai besar; bobot == nilai.

End-to-end: batch 5 case (termasuk N=0, W=0, bobot-0, W=1.000.000) → output
`220, 0, 0, 20, 7` persis seperti diharapkan; toleran baris kosong/spasi ekstra;
input kosong → output kosong, return code 0.

## 2. Temuan dan perbaikan (2 bug/problematika ditemukan QA, keduanya diperbaiki)

1. **Bug `dp_value` (kritis, ditemukan pada run QA pertama):**
   `map(w.__add__, ...)` pada list berisi `float('inf')` menghasilkan
   `NotImplemented` (map tidak menjalankan fallback reflected), lalu `min`
   melempar `TypeError`. Perbaikan: INF diganti integer `10**30`, lalu
   kedua DP dipindah ke list comprehension.
2. **Harness terlalu lambat (bukan bug solver):** brute force `itertools`
   pada 500 case N≤20 dan pada edge 50 item (2^50) tidak selesai dalam
   hitungan menit. Perbaikan harness: brute force dibatasi N≤16 (150 case),
   ditambah referensi rekursi memoized untuk 500 case; edge N>20 memakai
   referensi memoized.

## 3. Benchmark kecepatan (`time.process_time`, terbaik dari 3 run)

| Case | n | W | Solver | Naive DP | Speedup |
|---|---|---|---|---|---|
| small-dp | 100 | 2.652 | 0,019 dtk | 0,033 dtk | 1,7× |
| mid-dp | 500 | 12.914 | 0,510 dtk | (dilewati, terlalu lambat) | — |
| mitm-34 (N=34, W/V ~10^6) | 34 | 15.922.730 | 0,259 dtk | n/a (tabel mustahil) | — |
| sparse-bigW | 200 | 5.088.777 | 0,310 dtk | n/a | — |
| sparse-hugeW | 14 | 120.189 | 0,000 dtk | 0,128 dtk | ~3.027× |
| many-smallW (n=2000, w/v ≤ 10) | 2.000 | 8.693 | 0,332 dtk | (dilewati) | — |
| value-dp (W ~8,8 jt, v ≤ 20) | 300 | 8.772.960 | 0,081 dtk | n/a | — |

Perbandingan implementasi DP by weight (n=200, W≈10.000):
**comprehension + binary splitting 0,117 dtk vs `map(max)` 0,240 dtk — varian
baru 2,06× lebih cepat.** Inilah yang dipakai solver final.

Dampak optimasi pada dua case yang sempat lambat (run QA pertama vs final):
- small-dp: 0,057 → 0,026 dtk (dari 0,7× menjadi 1,6× vs naive DP).
- mid-dp: 1,415 → 0,679 dtk.
- many-smallW: 3,852 → 0,444 dtk (binary splitting: 2.000 item → ~500
  pseudo-item).

## 4. Keputusan

**QA LOLOS.** 0 mismatch di 730+ case kebenaran dan semua uji end-to-end.
Solver final adalah `main.py` setelah perbaikan di atas (rerun penuh QA
setelah perbaikan: EXIT=0).
