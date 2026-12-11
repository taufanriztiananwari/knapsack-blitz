# Tahap 2 — Architect: Rancangan Solver Adaptif

Bounty: 0/1 Knapsack Blitz — satu program Python 3.13, stdlib only, tanpa jaringan.
Dokumen analisis: `ANALYST.md`. Target: jawaban eksak + CPU time seminimal mungkin.

## 1. Struktur kode (`main.py`, satu file)

```
solve()            — entry point: parse stdin cepat, panggil solve_case, tulis stdout
solve_case(items, W) — preprocessing + pemilihan strategi + dispatch
dp_weight(items, W)  — DP by weight, tabel 1D, update via map(max)/map(add) C-level
dp_value(items, V, W) — DP by value (bobot minimum), jawab nilai max dgn bobot ≤ W
meet_in_the_middle(items, W) — N ≤ 34
sparse_dp(items, W, cap)     — Pareto frontier; raise _TooBig bila state > cap
branch_and_bound(items, W)   — fallback eksak, bound fraksional + incumbent greedy
```

Tidak ada dependensi, tidak ada I/O file, tidak ada `print` debug. Semua fungsi
murni (mudah diuji unit).

## 2. Preprocessing (aman, terbukti benar — lihat ANALYST.md §4)

Per case, sebelum memilih strategi:

1. Buang item `value <= 0` (tidak pernah membantu; `value < 0` diasumsikan tak ada,
   tapi dibuang juga agar aman).
2. Item `weight == 0, value > 0` → langsung ambil (`base += value`), hapus dari list.
3. Buang item `weight > W` (tidak pernah bisa diambil).
4. Bila list kosong → jawab `base`.
5. Bila `sum(weight) <= W` → jawab `base + sum(value)` (semua muat).

TIDAK dilakukan: penghapusan item terdominasi (tidak aman — lihat ANALYST.md).

## 3. Pemilihan strategi per case

```
n = len(items); V = sum(value)
1. n <= 34                    → meet-in-the-middle
2. cost_w = n * (W+1); cost_v = n * (V+1)
   cost_w <= cost_v dan cost_w <= 20_000_000 → dp_weight
3. cost_v <= 20_000_000      → dp_value
4. selain itu                 → sparse_dp(cap=400_000)
   bila _TooBig               → branch_and_bound
```

Ambang 20 juta operasi dipilih dari benchmark QA: DP by weight dengan
`map(max)` C-level menyelesaikan ~20 juta sel dalam ~2 detik di VM ini; di atas
itu sparse/B&B biasanya jauh lebih cepat pada instance acak, dan DP tidak lagi
kompetitif untuk metrik CPU time.

## 4. Detail tiap algoritma

### DP by weight
- `dp = [0]*(W+1)`; per item: comprehension atas slice —
  `dp[w:] = [a if a >= b+v else b+v for a, b in zip(dp[w:], dp[:W+1-w])]`.
- Slice `dp[:W+1-w]` adalah copy → pembacaan memakai nilai lama → semantik 0/1
  benar. Diukur di QA: comprehension ~2× lebih cepat daripada varian `map(max)`.
- Item identik digabung dulu via **binary splitting** (`_binary_split`): k item
  (w,v) yang sama diganti O(log k) pseudo-item — eksak, dan mempercepat
  banyak (case n=2000: 3,85 dtk → 0,44 dtk).
- Jawaban `dp[W]`.

### DP by value
- `dp = [INF]*(V+1)`, `dp[0] = 0`; per item:
  `dp[v:] = [a if a <= b+w else b+w for a, b in zip(dp[v:], dp[:V+1-v])]`.
  INF berupa integer (`10**30`), bukan `float('inf')`.
- Binary splitting yang sama dipakai untuk item identik.
- Jawaban: nilai terbesar dengan `dp[val] <= W` (scan dari atas).

### Meet-in-the-middle
- Bagi dua; enumerasi semua subset tiap belahan dengan pruning `weight <= W`
  saat membangun; prune dominasi di tiap belahan (sort by weight, simpan hanya
  value yang strictly naik).
- Belahan kedua di-binary-search (`bisect_right`) untuk tiap state belahan pertama.
- Kompleksitas `O(2^(n/2))`; untuk n=34 ≈ 2×131 ribu subset — ringan.

### Sparse Pareto DP
- State: dua list paralel `ws` (naik) / `vs` (strictly naik) = pasangan
  (bobot, nilai) nondominan.
- Per item: bangun kandidat `(w+wi, v+vi)`, merge dua list terurut, prune
  (buang state yang bobotnya ≥ state lain dengan nilai ≥).
- Item diproses terurut bobot naik (frontier cenderung kecil).
- Cap 400.000 state → `_TooBig` → fallback B&B.

### Branch-and-bound (fallback)
- Item diurutkan rasio `value/weight` menurun; prefix sum bobot & nilai.
- Incumbent awal dari greedy fraksional (dipotong ke integer).
- Bound tiap node = nilai saat ini + isi fraksional sisa kapasitas dari prefix sum.
- Stack iteratif (tanpa rekursi), prune bila `bound <= best`.
- Eksak; hanya dipakai bila sparse DP meledak — instance seperti itu jarang
  sekaligus "sulit" untuk B&B.

## 5. Rencana pengujian (dijalankan Tahap 4, QA)

- `gen_tests.py`: generator case acak (seed tetap) + edge case.
- `qa_test.py`:
  - Kebenaran vs brute force (`itertools`, N ≤ 20): ratusan case acak + semua edge
    (N=0, W=0, weight 0, value 0, item tunggal, W sangat besar, N besar W kecil,
    bobot = nilai, duplikat, nilai besar).
  - Kebenaran vs DP naif (loop `for` referensi independen) pada case sedang.
  - End-to-end stdin/stdout (termasuk format persis: T case, baris kosong).
  - Benchmark: waktu `process_time` solver vs DP naif pada beberapa ukuran;
    bandingkan juga `map(max)` vs comprehension untuk DP by weight.
- Kriteria lolos: **0 mismatch** di semua uji kebenaran; benchmark menunjukkan
  solver ≥ DP naif di semua ukuran (target: jauh lebih cepat pada case besar).
