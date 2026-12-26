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

## Dashboard kejadian dari berita (terpisah)

Atas permintaan pengguna, ada Google Sheet kedua berisi kejadian pariwisata se-Indonesia yang dicari sendiri dari berita daring: "Dashboard Kejadian Pariwisata dari Berita - Nataru 2026/2027" (ID `1SiDuCXfZS4sE0_m2mUzOnx2B4pioJjIGadGbqlOAjXU`). Laporan WhatsApp tetap dicatat ke sheet Posko di atas, bukan ke sheet ini.

- Tab `Kejadian`: satu baris per kejadian, ID `MB-xxx`, wajib ada tautan sumber. Jika kejadian juga ada di Log Posko, isi ID `FR-xxx` di kolom S.
- Kejadian di tempat wisata yang dikelola pribadi/swasta (mis. taman rekreasi, waterpark, atau hotel swasta) tetap dimasukkan ke tab `Kejadian`, tetapi diberi tanda `Swasta` di kolom U dan dasar penilaiannya di kolom V, serta awalan "Perlu dikurasi: tempat wisata swasta." di kolom T (keputusan pengguna 26-12-2026, menggantikan aturan sebelumnya yang mengecualikannya). Periksa pengelolanya lewat pencarian. Destinasi umum tidak diberi tanda walaupun ada operator wahana atau parkir swasta di dalamnya. Aturan ini tidak berlaku untuk sheet Posko.
- Kejadian yang ragu masuk ruang lingkup (sebelum 18-12-2026, erupsi, penutupan destinasi, korban bukan wisatawan) tetap dimasukkan ke tab `Kejadian`, dengan awalan "Perlu dikurasi:" dan alasannya di kolom T. Pengguna yang mengurasi (keputusan 26-12-2026); jangan menghapusnya sendiri. Tab `Perlu Konfirmasi` menyimpan riwayat keputusannya.
- Tab `Dashboard`: rumus, jangan ditulisi. Rekap per tanggal mencakup 10-12-2026 s.d. 06-01-2027; perluas jika ada kejadian di luar rentang itu.
- Kategori dan tingkat mengikuti SOP yang sama. Periksa tahun kejadian, karena hasil pencarian sering mencampur berita Nataru 2025/2026.

## Sumber SOP

Aturan di repo ini mengikuti *SOP Mekanisme Fast Response Posko Pusat Nataru 2026/2027* **Rev 6** (diterima 22-12-2026). Rev 6 menambah personel siaga Asdep Manajemen Strategis (Deputi Sumber Daya dan Kelembagaan) yang sudah dimasukkan ke tab `PIC Siaga` (170 personel). Slide 21–23 Rev 6 (template dan contoh pelaporan WA dalam bentuk gambar) tidak dipakai; format laporan tetap seperti di README.

Jika pengguna mengirim revisi SOP baru: bandingkan teks tiap slide dengan versi sebelumnya, perbarui tab yang terdampak (umumnya `PIC Siaga` dan `Referensi`), lalu perbarui bagian ini.

## Sinkronisasi repo

Setiap perubahan aturan, alur, skrip, atau keputusan pengguna yang memengaruhi cara kerja agen harus ditulis juga ke repo ini (CLAUDE.md/README/scripts), lalu di-commit dan di-push, agar sesi di HP dan di laptop memakai aturan yang sama. Data kejadian, nama, dan nomor telepon personel tidak boleh masuk repo.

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

## Laporan rekap harian pukul 19.00 WIB (Google Docs + Slides)

Setiap hari pukul 19.00 WIB dibuat satu Google Docs dan satu Google Slides berisi rekap kejadian, disimpan di folder Drive **Laporan Harian Fast Response Nataru 2026-2027** (ID `1OrSSjaZRp2CDMn32zSjlVZYRUiTYsi8X`). Di laptop pengguna sudah ada scheduled task `laporan-harian-fast-response-nataru` yang menjalankannya otomatis. Jika pengguna meminta laporan harian secara manual (mis. dari HP), ikuti langkah yang sama.

Periode laporan: pukul 19.00 WIB hari sebelumnya s.d. pukul 19.00 WIB tanggal laporan (laporan baru dihitung dari kolom B Log Kejadian, laporan lanjutan dari kolom B Update Kejadian).

1. Baca `'Log Kejadian'!A1:AB500` dan `'Update Kejadian'!A1:J1000` dengan get_values, simpan hasilnya apa adanya sebagai `log.json` dan `update.json` (di folder kerja sementara, bukan di repo).
2. `py -I scripts/laporan_harian.py log.json update.json OUT --tanggal yyyy-mm-dd --slide-awal p` (tambah `--contoh` bila ada baris yang kolom Z-nya diawali "DATA DUMMY"). Hasil: `OUT/laporan.html`, `OUT/slides.json`, `OUT/ringkasan.json` (judul file, angka, kalimat ringkasan).
3. Docs: unggah `laporan.html` lewat Drive create_file (text/html → Google Docs) ke folder di atas dengan judul `judul_doc`. Lalu read_doc, `py -I scripts/rapikan_doc.py HASIL_READ_DOC.json > req.json`, dan kirim dengan update_doc (keepWithNext judul + lebar kolom tabel).
4. Slides: buat presentasi kosong lewat Drive create_file ke folder yang sama dengan judul `judul_slides`, baca revisionId, lalu kirim `slides.json` dengan update_presentation (writeControl.requiredRevisionId). Isi: judul, ringkasan angka, daftar kejadian aktif, dan satu slide per kejadian Merah aktif (maks. 3).
5. Ekspor keduanya ke PDF dan periksa tampilannya; perbaiki di file yang sama. Jangan membagikan file atau mengirim pesan tanpa izin pengguna.
