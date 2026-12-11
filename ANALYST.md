# Tahap 1 — Analyst: 0/1 Knapsack Blitz: Fastest Solver Wins

Bounty: https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313
Hadiah: $2 total — 1st $1.20, 2nd $0.50, 3rd $0.30. Biaya masuk: **tidak tertulis**
di papan maupun halaman detail (pola papan: bounty berbiaya selalu menampilkan
"Entry fee $X"; bounty ini tidak menampilkan apa pun) → diperlakukan sebagai $0,
namun **wajib dikonfirmasi ulang saat submit**; bila alur entry meminta pembayaran,
BERHENTI dan laporkan, jangan membayar.
Deadline: Sabtu, 12 Des 2026 05:00 WIB (Fri, Dec 11, 2026, 10:00 PM UTC).

## 1. Brief (terverifikasi dari halaman detail)

- Satu program **Python 3.13, standard library saja, tanpa akses jaringan**.
- Membaca batch instance 0/1 knapsack dari **stdin**:
  - baris pertama: `T` (jumlah case),
  - tiap case: satu baris `N W`, lalu `N` baris `weight value`.
- Menulis **satu baris per case**: nilai total maksimum yang dapat dicapai dalam
  kapasitas `W`.
- Setiap jawaban harus **nilai optimal eksak (integer)**; aproksimasi/heuristic GAGAL.
- Hidden suite disusun **dari kecil ke besar** (jumlah item dan kapasitas).
- Penilaian: entri yang lolos **semua** hidden case di-timing berulang melawan
  kontrol do-nothing; **CPU time tersedikit menang**.

## 2. Format I/O persis

- Input seluruhnya integer, dipisah whitespace (baris baru/spasi). Parsing tercepat:
  `sys.stdin.buffer.read().split()` lalu `map(int, ...)` — tahan terhadap baris
  kosong dan spasi ekstra.
- Output: satu integer per baris, sebanyak `T` baris, tanpa teks lain.
- Edge yang harus ditangani: `T = 0`; `N = 0` (jawaban 0); `W = 0`; item
  `weight = 0` (ambil bila `value > 0`); item `value = 0` (tidak pernah membantu);
  item `weight > W` (tidak pernah bisa diambil); semua item muat
  (`sum(weight) <= W` → jawab `sum(value)` langsung).

## 3. Karakteristik hidden suite (inferensi dari brief)

- "Dari kecil ke besar" → ada case kecil (N belasan, W ratusan) dan case besar
  (N ratusan–ribuan, W besar). Ukuran pasti tidak diketahui → solver harus
  **adaptif per instance**, bukan satu algoritma untuk semua.
- Karena jawaban harus eksak dan metriknya CPU time, strategi yang menang adalah
  yang memilih algoritma termurah untuk tiap (N, W, total value) — bukan yang
  paling canggih secara teori.
- Tidak ada batas waktu eksplisit per case di brief; asumsinya grader punya
  timeout wajar — jadi worst-case eksponensial murni (tanpa fallback) berisiko.

## 4. Kandidat algoritma

| Algoritma | Kompleksitas | Menang saat | Kalah saat |
|---|---|---|---|
| DP by weight (tabel 1D) | O(N·W) waktu, O(W) memori | W kecil–sedang (≤ ~10^5), N besar | W sangat besar (10^6+) |
| DP by value (bobot minimum per nilai) | O(N·V) waktu, O(V) memori | total value V kecil, W besar | V sangat besar |
| Meet-in-the-middle | O(2^(N/2)) | N kecil (≤ ~34) apa pun W/V | N > ~40 (2^20+ per belahan) |
| Sparse Pareto DP (frontier nondominan) | O(N · \|frontier\|) | W dan V sama-sama besar, instance acak (frontier kecil) | instance adversarial/korelasi kuat (frontier meledak) |
| Branch-and-bound (bound fraksional) | eksponensial worst-case, cepat di praktik | W dan V besar, frontier meledak, N sedang | instance korelasi kuat yang "sulit" |

Catatan penting (jebakan yang dihindari):

- **Penghapusan item terdominasi TIDAK aman** untuk 0/1 knapsack. Contoh:
  item A (w=1, v=10) mendominasi B (w=2, v=9); kapasitas 3; optimum unik {A,B}=19 —
  menghapus B menghasilkan 10 (salah). Jadi dominasi tidak dipakai.
- DP 0/1 dengan slice-comprehension harus memakai **snapshot lama** untuk
  `dp[c-w]` — implementasi memakai slice (yang merupakan copy) sehingga aman.
- `map(max, ...)` + `map(v.__add__, ...)` (built-in C) ternyata **lebih lambat**
  daripada list comprehension — diukur di QA: comprehension + binary splitting
  1,99× lebih cepat daripada varian map. Jadi DP memakai comprehension.
  (Satu bug yang sempat ditemukan QA: `map(w.__add__, ...)` pada list berisi
  `float('inf')` menghasilkan `NotImplemented` — sudah tidak relevan setelah
  pindah ke comprehension + INF integer.)

## 5. Strategi yang dipilih

Solver adaptif per case, setelah preprocessing aman (buang item mustahil,
ambil paksa item bobot-0 bernilai, jalan pintas "semua muat"):

1. `N ≤ 34` → meet-in-the-middle.
2. Jika `N·W` termurah dan di bawah ambang → DP by weight (map/max C-level).
3. Jika `N·V` termurah dan di bawah ambang → DP by value.
4. Jika keduanya mahal → sparse Pareto DP (cap state; bila meledak → fallback
   branch-and-bound dengan bound fraksional + incumbent greedy).

Ambang biaya disetel dari hasil benchmark QA (bukan tebakan).

## 6. Risiko

- Ukuran hidden suite tidak diketahui; ambang harus konservatif agar tidak ada
  case yang timeout.
- Instance adversarial (bobot ≈ nilai, korelasi kuat) bisa meledakkan frontier
  dan B&B — mitigasi: B&B memakai incumbent greedy + bound fraksional yang
  ketat; DP tetap jadi pilihan bila `N·W` atau `N·V` masih terjangkau.
- Biaya masuk belum 100% terkonfirmasi $0 (tidak tertulis) → gate di SUBMISSION.md.
