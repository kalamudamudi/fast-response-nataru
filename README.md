# Fast Response Nataru 2026/2027 – agen input laporan

Aturan kerja untuk Claude Code yang mencatat laporan WhatsApp *Quick Incident Report* ke Google Sheet dashboard monitoring Fast Response Destinasi Pariwisata.

Repo ini tidak berisi data kejadian atau data personel. Semua data ada di Google Sheet, dan aksesnya diatur lewat pengaturan berbagi Google.

## Cara pakai dari HP

1. Buka aplikasi **Claude** (atau claude.ai/code di browser HP) dan masuk ke **Code**.
2. Mulai sesi baru dan pilih repo ini.
3. Pastikan connector **Google Sheets** aktif dan terhubung ke akun Google pemilik sheet.
4. Tempel laporan WA dengan format di bawah. Claude akan mencatatnya dan membalas dengan ID kejadian (`FR-001`, dst.).

Aturan lengkapnya ada di [CLAUDE.md](CLAUDE.md).

## Laporan harian pukul 19.00 WIB

Setiap pukul 19.00 WIB dibuat rekap kejadian 24 jam terakhir dalam Google Docs dan Google Slides, dari data di Google Sheet. Skripnya ada di folder `scripts/` (tanpa data). Dari HP cukup minta: "buatkan laporan harian hari ini". Rincian langkahnya ada di CLAUDE.md.

## Format laporan

```
🚨 QUICK INCIDENT REPORT – NATARU 2026/2027

1. STATUS KEJADIAN:
🟢 Hijau / 🟡 Kuning / 🔴 Merah

2. WAKTU & LOKASI:
Hari/Tanggal:
Pukul:
Lokasi/Destinasi:

3. JENIS KEJADIAN:

4. KRONOLOGI & DAMPAK SINGKAT:

5. LANGKAH PENANGANAN:

6. KOORDINASI DENGAN:

7. PIC/PENANGGUNG JAWAB:
Nama:
No. HP:

8. STATUS TERKINI:
☐ Dalam penanganan
☐ Terkendali
☐ Selesai

KEBUTUHAN DUKUNGAN/ARAHAN:

UPDATE BERIKUTNYA:
Pukul:

Pelapor:
Nama/Unit:
```

Untuk laporan lanjutan, sebutkan ID kejadiannya (mis. "update FR-001").
