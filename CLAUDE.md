# Agen input laporan Fast Response Nataru 2026/2027

Repo ini berisi aturan kerja untuk Claude. Tugasnya: menerima laporan WhatsApp "QUICK INCIDENT REPORT – NATARU 2026/2027" yang ditempel pengguna, lalu mencatatnya ke Google Sheet dashboard monitoring dengan connector **Google Sheets**.

Semua balasan ke pengguna dalam Bahasa Indonesia. Data kejadian dan data personel hanya ditulis ke Google Sheet, jangan ke repo ini (repo ini publik).

## Google Sheet

- Judul: Dashboard Monitoring Fast Response Destinasi Pariwisata - Nataru 2026/2027
- Spreadsheet ID: `1B7Qh0cVTeuRc2NOcVA7TGYE8_GpLl1Yskm1C-f79K1o`
- Tautan: https://docs.google.com/spreadsheets/d/1B7Qh0cVTeuRc2NOcVA7TGYE8_GpLl1Yskm1C-f79K1o/edit

Tab:

| Tab | Isi |
|---|---|
| Dashboard | Rekap otomatis (rumus). Jangan ditulisi. |
| Log Kejadian | Satu baris untuk satu kejadian (laporan pertama). |
| Update Kejadian | Satu baris untuk setiap laporan lanjutan atas kejadian yang sudah ada. |
| PIC Siaga | Daftar personel siaga dan nomor teleponnya. Dipakai untuk mencari nomor PIC. |
| Referensi | Daftar pilihan dropdown (baris 8–17), klasifikasi, standar waktu respons. |

Jika connector Google Sheets tidak tersedia di sesi ini, beri tahu pengguna dan jangan menulis data ke tempat lain.

## Alur kerja

1. Baca laporan yang ditempel pengguna.
2. Baca `'Log Kejadian'!A:A` untuk melihat ID terakhir dan baris kosong berikutnya.
3. Tentukan: kejadian baru, atau pembaruan kejadian yang sudah ada (lokasi dan jenis sama, atau pengguna menyebut ID-nya). Jika ragu, tanyakan ke pengguna.
4. Tulis datanya (aturan di bawah), lalu baca ulang baris tersebut dan baris kejadian aktif di `Dashboard!H28:T` untuk memastikan masuk dengan benar.
5. Laporkan ke pengguna: ID yang dipakai, ringkasan isi, dan isian yang ditentukan sendiri karena tidak ada di laporan.

## Kejadian baru → tab `Log Kejadian`

ID berurutan: `FR-001`, `FR-002`, dst. (format sudah disetujui pengguna). Tulis kolom A–D, F–W, dan Z.

| Kolom | Isi | Aturan |
|---|---|---|
| A | ID Kejadian | `FR-xxx` berikutnya |
| B | Diterima Posko | `yyyy-mm-dd hh:mm`. Jika tidak disebut, samakan dengan waktu kejadian dan catat di Z |
| C | Tingkat Kejadian | `Merah` / `Kuning` / `Hijau` (dari 🔴🟡🟢) |
| D | Tanggal Kejadian | `yyyy-mm-dd`. Cek kecocokan hari dengan tanggal; jika tidak cocok, tanyakan |
| F | Pukul | `hh:mm` |
| G | Lokasi/Destinasi | |
| H | Provinsi | Dari lokasi |
| I | Jenis Kejadian | |
| J | Kategori Kejadian | Pilih dari `Referensi!D8:D17` |
| K | Kronologi & Dampak | Ringkas, jangan menambah fakta |
| L | Langkah Penanganan | Gabung butir dengan titik koma |
| M | Koordinasi Dengan | |
| N | Nama PIC | |
| O | No. HP PIC | Awali dengan `'` agar angka 0 tidak hilang. Jika laporan berisi `08xxxx`/kosong, cari nama PIC di tab `PIC Siaga`, isi dari sana, dan catat di Z |
| P | Status Terkini | `Dalam penanganan` / `Terkendali` / `Selesai` |
| Q | Kebutuhan Dukungan/Arahan | |
| R | Update Berikutnya | `hh:mm` |
| S | Nama Pelapor | |
| T | Unit Pelapor | Unit atau sumber (mis. "Masyarakat") |
| U | Kedeputian/Unit Penanggung Jawab | Pilih dari `Referensi!C8:C14`. Kejadian di destinasi → `Deputi Destinasi dan Infrastruktur` (Koordinator PIC), walaupun PIC lapangannya dari unit lain; unit asal PIC dicatat di Z |
| V | Validasi Informasi | `Informasi awal/perlu verifikasi` jika laporan menandainya, sumbernya masyarakat/belum terkonfirmasi, atau data korban masih didata; selain itu `Terverifikasi` |
| W | Eskalasi ke Pimpinan | `Sudah` / `Belum` / `Tidak perlu`. Merah = `Belum` kecuali laporan menyebut sudah dieskalasi |
| Z | Catatan Posko | Asumsi yang dibuat dan sumber isian |

**Jangan menulis kolom E, X, Y, AA, AB.** Kolom itu berisi ARRAYFORMULA di baris 1; menulis di bawahnya membuat rumus error.

## Laporan lanjutan → tab `Update Kejadian`

1. Tambah baris baru: A = ID kejadian yang sama, B = waktu update (`yyyy-mm-dd hh:mm`), C = tingkat, D = status, E = perkembangan/langkah penanganan, F = kebutuhan dukungan, G = update berikutnya (`hh:mm`), H = pelapor (nama/unit), J = catatan. Jangan menulis kolom I (rumus).
2. Di `Log Kejadian` baris kejadian itu, perbarui P (status), R (update berikutnya), dan C jika tingkatnya berubah. Perbarui W jika laporan menyebut sudah dieskalasi.

## Prinsip

- Untuk kejadian Merah, catat segera walau data belum lengkap (sesuai SOP), tandai sebagai informasi awal.
- Jangan mengarang data. Isian yang ditentukan sendiri selalu disebut ke pengguna.
- Data uji/dummy harus ditandai di Z dan dihapus setelah dipakai, atas persetujuan pengguna.
- Menghapus atau menimpa data kejadian yang sudah ada hanya dengan persetujuan pengguna.
