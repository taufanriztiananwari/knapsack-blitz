# Tahap 5 — Submission: 0/1 Knapsack Blitz

Bounty: **0/1 Knapsack Blitz: Fastest Solver Wins**
https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313
Hadiah: $2 total (1st $1.20, 2nd $0.50, 3rd $0.30). Deadline: Sabtu, 12 Des 2026
05:00 WIB. Akun submit: Taufan R A (@taufan-r-a).

## Status pipeline

| Tahap | Status |
|---|---|
| 1. Analyst | Selesai — `ANALYST.md` |
| 2. Architect | Selesai — `ARCHITECT.md` |
| 3. Developer | Selesai — `main.py` (solver), `gen_tests.py` (generator, bukan submission) |
| 4. QA Auditor | **LOLOS** — `QA-REPORT.md` (0 failures; 730+ case kebenaran) |
| 5. Submission Specialist | Dokumen ini. **Entri BELUM ter-submit** — langkah tertunda di bawah |

## Ringkasan entri

Satu program Python 3.13 (`main.py`, stdlib saja, tanpa jaringan) yang membaca
batch instance 0/1 knapsack dari stdin (`T`, lalu per case `N W` + `N` baris
`weight value`) dan menulis satu baris jawaban optimal eksak per case. Solver
adaptif per instance: meet-in-the-middle (N ≤ 34), DP by weight atau DP by
value (list comprehension + binary splitting untuk item identik), sparse
Pareto DP untuk W dan V besar, branch-and-bound (bound fraksional) sebagai
fallback eksak. Detail di `README.md`, `ANALYST.md`, `ARCHITECT.md`.

## Cara menjalankan

```bash
python3 main.py < input.txt
```

Contoh:

```
$ printf '2\n3 50\n10 60\n20 100\n30 120\n1 5\n3 4\n' | python3 main.py
220
4
```

## Teks submission untuk make.fun

> **0/1 Knapsack Blitz — adaptive exact solver (Python 3.13, stdlib only)**
>
> A single-file Python solver that reads a batch of 0/1 knapsack instances
> from stdin and prints the exact optimal value for each case. It adapts per
> instance: meet-in-the-middle for N ≤ 34, DP by weight or by value (list
> comprehensions + binary splitting of identical items) when the table is
> affordable, sparse Pareto DP for large W and V, and branch-and-bound with a
> fractional-knapsack bound as an exact fallback. No heuristics — every answer
> is the exact optimum. Verified against brute force (150 cases), an
> independent memoized recursion (500 cases), and an independent naive DP
> (60 cases) with zero mismatches, plus end-to-end I/O tests. Benchmarks:
> N=500, W=12.914 in 0.51s; N=200, W=5.1M in 0.31s; N=34, W=15.9M in 0.26s.
>
> Repo: https://github.com/taufanriztiananwari/knapsack-blitz
> (link diisi setelah repo dibuat — lihat langkah tertunda di bawah)
>
> Benchmarks (run QA final): N=500, W=12.914 in 0.51s; N=200, W=5.1M in
> 0.31s; N=34, W=15.9M in 0.26s; N=2000, W=8.693 in 0.33s.

## ⚠️ Biaya masuk — KONFIRMASI ULANG SAAT SUBMIT

Halaman bounty **tidak menampilkan entry fee** (pola papan: bounty berbiaya
selalu menampilkan "Entry fee $X"; bounty ini tidak menampilkan apa pun),
sehingga diperlakukan sebagai $0. Namun karena tidak tertulis eksplisit,
**wajib dikonfirmasi ulang pada alur entry saat submit. Bila alur entry
meminta pembayaran apa pun: BERHENTI, jangan membayar, laporkan ke Bapak.**

## Langkah yang MASIH TERTUNDA (jangan jalankan di run ini)

1. **Repo GitHub publik** — butuh Bapak (lewat browser): buat repo publik di
   akun **taufanriztiananwari** dengan nama saran **`knapsack-blitz`**, push isi
   folder `~/workspace/makefun/knapsack-blitz/` (minimal `main.py`,
   `README.md`; file QA/dokumen boleh ikut), catat commit SHA.
   Dilarang membuat repo via integrasi GitHub (403).
2. **Kit make.fun + transcript bundle + `check` 100% PASS** — JANGAN diunduh /
   dijalankan di run ini. Langkah ini ditandai pemeriksaan keamanan pada run
   sebelumnya dan menunggu penanganan Bapak.
3. **Submit di make.fun** — via browser sebagai **Taufan R A**, dengan Bapak
   menandatangani pesan entri di Phantom. Jangan submit via CLI. Jangan buat
   `wallet.json`. Jangan minta/proses kredensial atau seed phrase.
