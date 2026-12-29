"""Susun laporan rekap harian Fast Response Nataru dari data Google Sheet.

Masukan: dua file JSON hasil Google Sheets get_values (disimpan apa adanya):
  - log.json    : 'Log Kejadian'!A1:AB500
  - update.json : 'Update Kejadian'!A1:J1000
Keluaran di OUT_DIR:
  - laporan.html   : isi Google Docs (diunggah dengan Drive create_file, text/html)
  - slides.json    : daftar requests untuk Slides update_presentation
  - ringkasan.json : angka ringkas dan judul file

Pemakaian:
  py -I laporan_harian.py log.json update.json OUT_DIR --tanggal 2026-12-24 [--slide-awal p] [--contoh]

Periode laporan: pukul 19.00 WIB hari sebelumnya s.d. pukul 19.00 WIB pada --tanggal,
berdasarkan kolom "Diterima Posko" (laporan baru) dan "Waktu Update" (laporan lanjutan).
"""
import argparse
import html
import json
import os
from datetime import datetime, timedelta

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
         "September", "Oktober", "November", "Desember"]
SHEET_URL = "https://docs.google.com/spreadsheets/d/1B7Qh0cVTeuRc2NOcVA7TGYE8_GpLl1Yskm1C-f79K1o/edit"
TINGKAT = ["Merah", "Kuning", "Hijau"]
STATUS = ["Dalam penanganan", "Terkendali", "Selesai"]

# Kolom Log Kejadian (0-based)
C = dict(id=0, diterima=1, tingkat=2, tgl=3, hari=4, pukul=5, lokasi=6, prov=7, jenis=8, kategori=9,
         kronologi=10, penanganan=11, koordinasi=12, pic=13, hp=14, status=15, kebutuhan=16,
         upd_next=17, pelapor=18, unit=19, kedeputian=20, validasi=21, eskalasi=22,
         upd_last=23, jml_upd=24, catatan=25, peringatan=26)


def tgl_id(d):
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"


def parse_dt(s):
    s = (s or "").strip()
    for f in ("%d/%m/%Y %H:%M", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    return None


def load_rows(path, ncol):
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict) and "content" in data and isinstance(data["content"], (dict, str)):
        data = data["content"] if isinstance(data["content"], dict) else json.loads(data["content"])
    vals = data.get("values", []) if isinstance(data, dict) else data
    rows = []
    for r in vals[1:]:
        r = list(r) + [""] * (ncol - len(r))
        if str(r[0]).strip():
            rows.append([str(x) for x in r[:ncol]])
    return rows


def cut(s, n):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def jadwal(r):
    j = r[C["upd_next"]].strip()
    return f"pukul {j} WIB" if j else "belum ditentukan"


def hp(r):
    n = r[C["hp"]].strip()
    return f" ({n})" if n else ""


def per_waktu(log, upd, akhir):
    """Keadaan log pada waktu `akhir`, agar laporan susulan tidak memakai status atau kejadian yang lebih baru.

    Kejadian yang baru diterima setelah `akhir` dibuang. Status dan tingkat diambil dari update terakhir
    sebelum `akhir`; jika semua update datang sesudahnya, status dianggap masih "Dalam penanganan".
    """
    hasil = []
    for r in log:
        d = parse_dt(r[C["diterima"]])
        if d and d > akhir:
            continue
        r = list(r)
        ups = sorted((t, i, u) for i, u in enumerate(upd) if u[0] == r[C["id"]] and (t := parse_dt(u[1])))
        lama = [u for t, _, u in ups if t <= akhir]
        if len(lama) < len(ups):
            if lama:
                r[C["tingkat"]], r[C["status"]] = lama[-1][2] or r[C["tingkat"]], lama[-1][3] or r[C["status"]]
                r[C["upd_next"]] = lama[-1][6]
            else:
                r[C["status"]] = "Dalam penanganan"
            r[C["upd_last"]] = lama[-1][1] if lama else r[C["diterima"]]
            r[C["jml_upd"]] = str(len(lama))
        hasil.append(r)
    return hasil


def is_dummy(r):
    return "DATA DUMMY" in r[C["catatan"]].upper()


# ---------------------------------------------------------------- hitung
def hitung(log, upd, akhir):
    awal = akhir - timedelta(hours=24)
    baru = [r for r in log if (d := parse_dt(r[C["diterima"]])) and awal < d <= akhir]
    upd_p = [u for u in upd if (d := parse_dt(u[1])) and awal < d <= akhir]
    upd_p.sort(key=lambda u: (u[0], parse_dt(u[1])))
    aktif = [r for r in log if r[C["status"]] != "Selesai"]
    aktif.sort(key=lambda r: (TINGKAT.index(r[C["tingkat"]]) if r[C["tingkat"]] in TINGKAT else 3, r[C["id"]]))
    merah_aktif = [r for r in aktif if r[C["tingkat"]] == "Merah"]
    selesai_p = {u[0] for u in upd_p if u[3] == "Selesai"} | {r[C["id"]] for r in baru if r[C["status"]] == "Selesai"}
    k = dict(
        awal=awal, akhir=akhir,
        baru=len(baru), baru_t={t: sum(r[C["tingkat"]] == t for r in baru) for t in TINGKAT},
        kum=len(log), kum_t={t: sum(r[C["tingkat"]] == t for r in log) for t in TINGKAT},
        kum_s={s: sum(r[C["status"]] == s for r in log) for s in STATUS},
        baru_s={s: sum(r[C["status"]] == s for r in baru) for s in STATUS},
        verif=sum(r[C["validasi"]].startswith("Informasi awal") and r[C["status"]] != "Selesai" for r in log),
        upd=len(upd_p), aktif=len(aktif), merah_aktif=len(merah_aktif), selesai_p=len(selesai_p),
        dummy=any(is_dummy(r) for r in log),
    )
    dep = {}
    for r in log:
        d = dep.setdefault(r[C["kedeputian"]] or "Belum ditentukan", {"Merah": 0, "Kuning": 0, "Hijau": 0, "aktif": 0})
        if r[C["tingkat"]] in TINGKAT:
            d[r[C["tingkat"]]] += 1
        if r[C["status"]] != "Selesai":
            d["aktif"] += 1
    return k, baru, upd_p, aktif, merah_aktif, dep


def kalimat_ringkas(k):
    akhir_txt = f"pukul 19.00 WIB tanggal {k['akhir'].day} {BULAN[k['akhir'].month - 1]} {k['akhir'].year}"
    if k["baru"]:
        rinci = ", ".join(f"{k['baru_t'][t]} {t}" for t in TINGKAT if k["baru_t"][t])
        s1 = f"Dalam 24 jam terakhir Posko Pusat menerima {k['baru']} laporan kejadian baru ({rinci})."
    else:
        s1 = "Dalam 24 jam terakhir Posko Pusat tidak menerima laporan kejadian baru."
    if k["aktif"]:
        if k["merah_aktif"] and k["merah_aktif"] == k["aktif"]:
            s2 = (f"Per {akhir_txt}, {k['aktif']} kejadian masih aktif dan seluruhnya berstatus Merah, "
                  f"sehingga memerlukan pemantauan serta pembaruan minimal setiap 1 jam.")
        elif k["merah_aktif"]:
            s2 = (f"Per {akhir_txt}, {k['aktif']} kejadian masih aktif, {k['merah_aktif']} di antaranya berstatus "
                  f"Merah dan memerlukan pemantauan serta pembaruan minimal setiap 1 jam.")
        else:
            s2 = f"Per {akhir_txt}, {k['aktif']} kejadian masih aktif dan tidak ada kejadian Merah yang belum selesai."
    else:
        s2 = f"Per {akhir_txt}, tidak ada kejadian yang masih aktif."
    s3 = f"Secara kumulatif sejak awal masa siaga tercatat {k['kum']} kejadian, {k['kum_s']['Selesai']} di antaranya telah selesai."
    return " ".join([s1, s2, s3])


def judul_slide2(k):
    if k["merah_aktif"]:
        return f"{k['merah_aktif']} kejadian Merah masih dalam penanganan per pukul 19.00 WIB"
    if k["aktif"]:
        return f"{k['aktif']} kejadian masih aktif, tidak ada kejadian Merah"
    return "Tidak ada kejadian aktif per pukul 19.00 WIB"


# ---------------------------------------------------------------- Docs (HTML)
def e(s):
    return html.escape(s or "-") if (s or "").strip() else "-"


def tabel(header, rows, widths=None, size=11):
    """Tabel HTML; widths dalam persen. Diakhiri paragraf kosong agar judul berikutnya tidak menempel."""
    cols = "".join(f'<col width="{w}%">' for w in widths) if widths else ""
    td = f"border:1px solid #808080;padding:4px;font-size:{size}pt;vertical-align:top"
    th = "".join(f'<td style="background:#D9E1F2;{td}"><b>{h}</b></td>' for h in header)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(f'<td style="{td}">{c}</td>' for c in r) + "</tr>"
    return f'<table style="border-collapse:collapse;width:100%">{cols}<tr>{th}</tr>{body}</table><p style="font-size:6pt">&nbsp;</p>'


def buat_html(k, baru, upd_p, aktif, merah_aktif, dep, log, contoh, disusun=None):
    a, z = k["awal"], k["akhir"]
    per = f"{tgl_id(a)} pukul 19.00 WIB s.d. {tgl_id(z)} pukul 19.00 WIB"
    P = []
    st = 'style="font-family:Arial;font-size:11pt;text-align:justify"'
    P.append('<p style="font-family:Arial;text-align:center"><b>KEMENTERIAN PARIWISATA<br>POSKO PUSAT FAST RESPONSE NATAL DAN TAHUN BARU 2026/2027</b></p>')
    P.append(f'<h1 style="font-family:Arial;text-align:center">Laporan Rekap Harian Kejadian{" (Contoh)" if contoh else ""}</h1>')
    P.append(f'<p style="font-family:Arial;font-size:11pt">Hari/tanggal laporan: {tgl_id(z)}, pukul 19.00 WIB<br>Periode: {per}<br>'
             f'Sumber data: <a href="{SHEET_URL}">Dashboard Monitoring Fast Response Destinasi Pariwisata</a></p>')
    if disusun:
        P.append(f'<p {st}><b>Catatan: laporan susulan, disusun pada {tgl_id(disusun)}.</b> Angka dan status mengikuti keadaan pada akhir periode, tetapi uraian kejadian dapat memuat informasi yang baru diketahui sesudahnya.</p>')
    if k["dummy"]:
        P.append(f'<p {st}><b>Catatan: laporan ini memuat data dummy untuk uji coba, bukan kejadian sungguhan.</b></p>')

    P.append('<h2 style="font-family:Arial">Ringkasan</h2>')
    P.append(f'<p {st}>{html.escape(kalimat_ringkas(k))}</p>')

    P.append('<h2 style="font-family:Arial">Rekap angka</h2>')
    rows = [["Kejadian tercatat", str(k["baru"]), str(k["kum"])]]
    rows += [[f"Tingkat {t}", str(k["baru_t"][t]), str(k["kum_t"][t])] for t in TINGKAT]
    rows += [[f"Status {s.lower()}", str(k["baru_s"][s]), str(k["kum_s"][s])] for s in STATUS]
    rows += [["Laporan update diterima", str(k["upd"]), "-"],
             ["Masih perlu verifikasi", "-", str(k["verif"])]]
    P.append(tabel(["Uraian", "Periode ini", "Kumulatif"], rows, [50, 25, 25]))
    P.append(f'<p {st}>Status pada kolom "Periode ini" adalah status terkini kejadian yang dilaporkan dalam periode ini.</p>')

    P.append('<h2 style="font-family:Arial">Kejadian Merah yang masih aktif</h2>')
    if not merah_aktif:
        P.append(f'<p {st}>Tidak ada kejadian Merah yang masih aktif.</p>')
    for r in merah_aktif:
        dm = " (data dummy)" if is_dummy(r) else ""
        P.append(f'<h3 style="font-family:Arial">{e(r[C["id"]])}{dm}</h3>')
        det = [["Jenis kejadian", e(r[C["jenis"]])],
               ["Waktu kejadian", f'{e(r[C["hari"]])}, {e(r[C["tgl"]])} pukul {e(r[C["pukul"]])} WIB'],
               ["Lokasi", f'{e(r[C["lokasi"]])}, {e(r[C["prov"]])}'],
               ["Kronologi dan dampak", e(r[C["kronologi"]])],
               ["Langkah penanganan", e(r[C["penanganan"]])],
               ["Koordinasi dengan", e(r[C["koordinasi"]])],
               ["Penanggung jawab", f'{e(r[C["kedeputian"]])}; PIC {e(r[C["pic"]])}{html.escape(hp(r))}'],
               ["Status terkini", f'{e(r[C["status"]])}; validasi: {e(r[C["validasi"]])}; eskalasi ke pimpinan: {e(r[C["eskalasi"]])}'],
               ["Kebutuhan dukungan/arahan", e(r[C["kebutuhan"]])],
               ["Update terakhir / berikutnya", f'{e(r[C["upd_last"]])} / {jadwal(r)}']]
        P.append(tabel(["Uraian", "Keterangan"], det, [28, 72]))

    P.append('<h2 style="font-family:Arial">Daftar kejadian yang masih aktif</h2>')
    if aktif:
        P.append(tabel(["ID", "Tingkat", "Lokasi", "Jenis kejadian", "PIC", "Status", "Update"],
                       [[e(r[C["id"]]), e(r[C["tingkat"]]), e(r[C["lokasi"]]), e(r[C["jenis"]]),
                         e(r[C["pic"]]), e(r[C["status"]]), e(r[C["upd_next"]])] for r in aktif],
                       [10, 10, 24, 24, 12, 12, 8], 10))
    else:
        P.append(f'<p {st}>Tidak ada kejadian yang masih aktif.</p>')

    P.append('<h2 style="font-family:Arial">Kejadian dan pembaruan dalam periode ini</h2>')
    if baru:
        P.append(tabel(["ID", "Diterima Posko", "Tingkat", "Lokasi", "Jenis kejadian", "Status"],
                       [[e(r[C["id"]]), e(r[C["diterima"]]), e(r[C["tingkat"]]), e(r[C["lokasi"]]), e(r[C["jenis"]]),
                         e(r[C["status"]])] for r in baru], [10, 16, 10, 25, 25, 14], 10))
    else:
        P.append(f'<p {st}>Tidak ada laporan kejadian baru dalam periode ini.</p>')
    if upd_p:
        P.append(f'<p {st}>Laporan update yang diterima:</p>')
        P.append(tabel(["ID", "Waktu update", "Status", "Perkembangan"],
                       [[e(u[0]), e(u[1]), e(u[3]), e(u[4])] for u in upd_p], [10, 18, 16, 56], 10))

    P.append('<h2 style="font-family:Arial">Rekap per Kedeputian/Unit</h2>')
    if dep:
        P.append(tabel(["Kedeputian/Unit", "Merah", "Kuning", "Hijau", "Masih aktif"],
                       [[e(n), str(v["Merah"]), str(v["Kuning"]), str(v["Hijau"]), str(v["aktif"])] for n, v in sorted(dep.items())], [44, 14, 14, 14, 14]))
    else:
        P.append(f'<p {st}>Belum ada kejadian tercatat.</p>')

    P.append('<h2 style="font-family:Arial">Kebutuhan dukungan dan arahan pimpinan</h2>')
    keb = [r for r in aktif if r[C["kebutuhan"]].strip()]
    if keb:
        P.append("<ul>" + "".join(f'<li style="font-family:Arial;font-size:11pt"><b>{e(r[C["id"]])}</b> ({e(r[C["lokasi"]])}): {e(r[C["kebutuhan"]])}</li>' for r in keb) + "</ul>")
    else:
        P.append(f'<p {st}>Tidak ada permintaan dukungan atau arahan dari kejadian yang masih aktif.</p>')

    P.append(f'<p {st}>Laporan ini disusun otomatis dari data Posko Pusat. Rincian lengkap setiap kejadian tersedia pada tab Log Kejadian dan Update Kejadian di dashboard.</p>')
    return '<html><head><meta charset="utf-8"></head><body style="font-family:Arial;font-size:11pt">' + "\n".join(P) + "</body></html>"


# ---------------------------------------------------------------- Slides
EMU = 914400


def rgb(h):
    h = h.lstrip("#")
    return {"red": round(int(h[0:2], 16) / 255, 3), "green": round(int(h[2:4], 16) / 255, 3), "blue": round(int(h[4:6], 16) / 255, 3)}


NAVY, INK, MUTED, BG = "#1F3864", "#1F2937", "#6B7280", "#FAFAFA"
WARNA = {"Merah": "#C00000", "Kuning": "#BF9000", "Hijau": "#38761D"}
TINT = {"Merah": "#F4CCCC", "Kuning": "#FFF2CC", "Hijau": "#D9EAD3"}


class Deck:
    def __init__(self):
        self.R = []
        self.n = 0

    def slide(self, sid, bg=BG):
        self.R.append({"createSlide": {"objectId": f"pg_{sid}", "insertionIndex": self.n,
                                       "slideLayoutReference": {"predefinedLayout": "BLANK"}}})
        self.R.append({"updatePageProperties": {"objectId": f"pg_{sid}", "pageProperties": {
            "pageBackgroundFill": {"solidFill": {"color": {"rgbColor": rgb(bg)}}}}, "fields": "pageBackgroundFill"}})
        self.n += 1

    def _props(self, sid, x, y, w, h):
        return {"pageObjectId": f"pg_{sid}",
                "size": {"width": {"magnitude": int(w * EMU), "unit": "EMU"}, "height": {"magnitude": int(h * EMU), "unit": "EMU"}},
                "transform": {"scaleX": 1, "scaleY": 1, "translateX": int(x * EMU), "translateY": int(y * EMU), "unit": "EMU"}}

    def text(self, sid, oid, x, y, w, h, txt, size=16, bold=False, color=INK, align="START", shape="TEXT_BOX",
             fill=None, valign="TOP", bullets=False):
        self.R.append({"createShape": {"objectId": oid, "shapeType": shape, "elementProperties": self._props(sid, x, y, w, h)}})
        props = {"contentAlignment": valign}
        fields = ["contentAlignment"]
        if fill:
            props["shapeBackgroundFill"] = {"solidFill": {"color": {"rgbColor": rgb(fill)}}}
            props["outline"] = {"propertyState": "NOT_RENDERED"}
            fields += ["shapeBackgroundFill.solidFill.color", "outline.propertyState"]
        self.R.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": props, "fields": ",".join(fields)}})
        if txt:
            self.R.append({"insertText": {"objectId": oid, "text": txt}})
            self.R.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {
                "fontFamily": "Arial", "fontSize": {"magnitude": size, "unit": "PT"}, "bold": bold,
                "foregroundColor": {"opaqueColor": {"rgbColor": rgb(color)}}},
                "fields": "fontFamily,fontSize,bold,foregroundColor"}})
            self.R.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"},
                                                    "style": {"alignment": align, "spaceBelow": {"magnitude": 4 if bullets else 0, "unit": "PT"}},
                                                    "fields": "alignment,spaceBelow"}})
            if bullets:
                self.R.append({"createParagraphBullets": {"objectId": oid, "textRange": {"type": "ALL"},
                                                          "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}})

    def bold_range(self, oid, start, end, color=None):
        st, f = {"bold": True}, ["bold"]
        if color:
            st["foregroundColor"] = {"opaqueColor": {"rgbColor": rgb(color)}}
            f.append("foregroundColor")
        self.R.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": start, "endIndex": end},
                                           "style": st, "fields": ",".join(f)}})

    def table(self, sid, oid, x, y, widths, rows, size=12, tint_col=None):
        nr, nc = len(rows), len(rows[0])
        self.R.append({"createTable": {"objectId": oid, "rows": nr, "columns": nc,
                                       "elementProperties": self._props(sid, x, y, sum(widths), 0.35 * nr)}})
        for ci, w in enumerate(widths):
            self.R.append({"updateTableColumnProperties": {"objectId": oid, "columnIndices": [ci],
                                                           "tableColumnProperties": {"columnWidth": {"magnitude": int(w * EMU), "unit": "EMU"}},
                                                           "fields": "columnWidth"}})
        for ri, row in enumerate(rows):
            for ci, val in enumerate(row):
                val = val if str(val).strip() else "-"
                loc = {"rowIndex": ri, "columnIndex": ci}
                self.R.append({"insertText": {"objectId": oid, "cellLocation": loc, "text": val}})
                self.R.append({"updateTextStyle": {"objectId": oid, "cellLocation": loc, "textRange": {"type": "ALL"},
                                                   "style": {"fontFamily": "Arial", "fontSize": {"magnitude": size, "unit": "PT"},
                                                             "bold": ri == 0 or ci == 0,
                                                             "foregroundColor": {"opaqueColor": {"rgbColor": rgb(INK)}}},
                                                   "fields": "fontFamily,fontSize,bold,foregroundColor"}})
            if ri and tint_col is not None and row[tint_col] in TINT:
                self.R.append({"updateTableCellProperties": {"objectId": oid,
                                                             "tableRange": {"location": {"rowIndex": ri, "columnIndex": tint_col}, "rowSpan": 1, "columnSpan": 1},
                                                             "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": {"rgbColor": rgb(TINT[row[tint_col]])}}}},
                                                             "fields": "tableCellBackgroundFill.solidFill.color"}})
        self.R.append({"updateTableCellProperties": {"objectId": oid,
                                                     "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": 1, "columnSpan": nc},
                                                     "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": {"rgbColor": rgb("#FFFFFF")}}}},
                                                     "fields": "tableCellBackgroundFill.solidFill.color"}})


def buat_slides(k, baru, upd_p, aktif, merah_aktif, contoh, slide_awal, disusun=None):
    d = Deck()
    z = k["akhir"]
    # 1. Judul
    d.slide("s1", NAVY)
    d.text("s1", "s1_title", 0.6, 1.5, 8.8, 1.3, "Rekap Harian Kejadian\nFast Response Nataru 2026/2027", 34, True, "#FFFFFF")
    sub = f"{tgl_id(z)}, pukul 19.00 WIB"
    if contoh:
        sub += "  (contoh, berisi data dummy)"
    if disusun:
        sub += f"\nLaporan susulan, disusun {tgl_id(disusun)}"
    d.text("s1", "s1_sub", 0.6, 2.95, 8.8, 0.8, sub, 18, False, "#DCE3EE")
    d.text("s1", "s1_org", 0.6, 4.6, 8.8, 0.45, "Posko Pusat Fast Response, Kementerian Pariwisata", 14, False, "#DCE3EE")

    # 2. Ringkasan angka
    d.slide("s2")
    d.text("s2", "s2_title", 0.5, 0.35, 9, 0.9, judul_slide2(k), 28, True, INK)
    kartu = [("Laporan baru\n24 jam", k["baru"], NAVY), ("Merah\nkumulatif", k["kum_t"]["Merah"], WARNA["Merah"]),
             ("Kuning\nkumulatif", k["kum_t"]["Kuning"], WARNA["Kuning"]), ("Hijau\nkumulatif", k["kum_t"]["Hijau"], WARNA["Hijau"]),
             ("Masih\naktif", k["aktif"], NAVY), ("Selesai\nkumulatif", k["kum_s"]["Selesai"], WARNA["Hijau"])]
    w, gap = 1.35, 0.18
    for i, (lab, val, col) in enumerate(kartu):
        x = 0.5 + i * (w + gap)
        oid = f"s2_card{i}"
        txt = f"{val}\n{lab}"
        d.text("s2", oid, x, 1.6, w, 1.5, txt, 14, False, INK, "CENTER", "ROUND_RECTANGLE", "#EEF2F8", "MIDDLE")
        d.bold_range(oid, 0, len(str(val)), col)
        d.R.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": 0, "endIndex": len(str(val))},
                                        "style": {"fontSize": {"magnitude": 32, "unit": "PT"}}, "fields": "fontSize"}})
    poin = [f"Laporan update diterima dalam 24 jam: {k['upd']}",
            f"Kejadian yang selesai dalam 24 jam: {k['selesai_p']}",
            f"Kejadian aktif yang masih perlu verifikasi: {k['verif']}"]
    if k["merah_aktif"]:
        poin.append(f"Kejadian Merah aktif: {', '.join(r[C['id']] for r in merah_aktif)}, wajib diperbarui minimal setiap 1 jam")
    d.text("s2", "s2_poin", 0.5, 3.45, 9, 1.65, "\n".join(poin), 16, False, INK, bullets=True)

    # 3. Tabel kejadian baru dalam periode ini (termasuk yang sudah selesai)
    if baru:
        d.slide("s2b")
        d.text("s2b", "s2b_title", 0.5, 0.35, 9, 0.9, f"{len(baru)} kejadian baru dilaporkan dalam 24 jam terakhir", 26, True, INK)
        urut = sorted(baru, key=lambda r: (TINGKAT.index(r[C["tingkat"]]) if r[C["tingkat"]] in TINGKAT else 3, r[C["id"]]))
        rows = [["ID", "Tingkat", "Lokasi", "Jenis kejadian", "Status"]]
        for r in urut[:7]:
            rows.append([r[C["id"]], r[C["tingkat"]], cut(r[C["lokasi"]], 60), cut(r[C["jenis"]], 60), r[C["status"]]])
        d.table("s2b", "s2b_table", 0.5, 1.3, [0.8, 0.85, 3.1, 2.9, 1.35], rows, 11, tint_col=1)
        if len(urut) > 7:
            d.text("s2b", "s2b_more", 0.5, 5.15, 9, 0.35, f"Dan {len(urut) - 7} kejadian lain; daftar lengkap ada di laporan Docs.", 11, False, MUTED)

    # Perkembangan yang diterima dalam periode ini, 3 baris per slide
    for h, mulai in enumerate(range(0, len(upd_p), 3)):
        sid = f"s2u{chr(97 + h)}"
        d.slide(sid)
        hal = f" ({h + 1}/{(len(upd_p) + 2) // 3})" if len(upd_p) > 3 else ""
        d.text(sid, f"{sid}_title", 0.5, 0.35, 9, 0.7, f"Perkembangan dalam 24 jam terakhir{hal}", 26, True, INK)
        rows = [["ID", "Status", "Perkembangan"]] + [[u[0], u[3], cut(u[4], 480)] for u in upd_p[mulai:mulai + 3]]
        d.table(sid, f"{sid}_table", 0.5, 1.15, [0.8, 1.2, 7.0], rows, 11)

    # 4. Tabel kejadian aktif, 7 baris per slide
    for h, mulai in enumerate(range(0, len(aktif), 7)):
        sid = f"s3{chr(97 + h)}"
        d.slide(sid)
        hal = f" ({h + 1}/{(len(aktif) + 6) // 7})" if len(aktif) > 7 else ""
        d.text(sid, f"{sid}_title", 0.5, 0.35, 9, 0.7, f"{k['aktif']} kejadian masih aktif{hal}", 26, True, INK)
        rows = [["ID", "Tingkat", "Lokasi", "Jenis kejadian", "PIC", "Status", "Update"]]
        for r in aktif[mulai:mulai + 7]:
            rows.append([r[C["id"]], r[C["tingkat"]], cut(r[C["lokasi"]], 55), cut(r[C["jenis"]], 55), cut(r[C["pic"]], 25),
                         r[C["status"]], r[C["upd_next"]]])
        d.table(sid, f"{sid}_table", 0.5, 1.15, [0.7, 0.75, 2.35, 2.3, 1.1, 1.1, 0.7], rows, 10, tint_col=1)

    # 5. Rincian kejadian Merah (maks. 3)
    for i, r in enumerate(merah_aktif[:3]):
        sid = f"s4m{i}"
        d.slide(sid)
        ttl = f"{r[C['id']]}: {cut(r[C['jenis']], 85)}"
        d.text(sid, f"{sid}_title", 0.5, 0.3, 9, 0.95, ttl, 24, True, INK)
        meta = (f"{cut(r[C['lokasi']], 42)}  |  {r[C['hari']]}, {r[C['tgl']]} pukul {r[C['pukul']]} WIB  |  {r[C['status']]}  |  "
                f"update berikutnya {jadwal(r)}" + ("  |  Data dummy" if is_dummy(r) else ""))
        d.text(sid, f"{sid}_meta", 0.5, 1.2, 9, 0.45, meta, 10.5, False, WARNA["Merah"])
        d.text(sid, f"{sid}_h1", 0.5, 1.65, 4.35, 0.35, "Kronologi dan dampak", 14, True, NAVY)
        d.text(sid, f"{sid}_b1", 0.5, 2.0, 4.35, 1.85, cut(r[C["kronologi"]], 420), 12, False, INK)
        d.text(sid, f"{sid}_h2", 5.15, 1.65, 4.35, 0.35, "Penanganan dan koordinasi", 14, True, NAVY)
        d.text(sid, f"{sid}_b2", 5.15, 2.0, 4.35, 1.85, cut(r[C["penanganan"]], 330) + "\nKoordinasi: " + cut(r[C["koordinasi"]], 140), 12, False, INK)
        keb = cut(r[C["kebutuhan"]], 330) or "-"
        d.text(sid, f"{sid}_keb", 0.5, 4.05, 9, 1.2, "Kebutuhan dukungan/arahan: " + keb + f"\nPIC: {r[C['pic']]}{hp(r)}, {r[C['kedeputian']]}",
               12, False, INK, shape="RECTANGLE", fill="#F4CCCC", valign="MIDDLE")
        d.bold_range(f"{sid}_keb", 0, len("Kebutuhan dukungan/arahan:"))

    if slide_awal:
        d.R.append({"deleteObject": {"objectId": slide_awal}})
    return d.R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("update")
    ap.add_argument("out")
    ap.add_argument("--tanggal", required=True, help="tanggal laporan, yyyy-mm-dd (laporan pukul 19.00)")
    ap.add_argument("--slide-awal", default="", help="objectId slide bawaan presentasi baru, untuk dihapus")
    ap.add_argument("--contoh", action="store_true")
    ap.add_argument("--disusun", default="", help="yyyy-mm-dd, isi jika laporan dibuat menyusul setelah harinya lewat")
    a = ap.parse_args()
    akhir = datetime.strptime(a.tanggal, "%Y-%m-%d").replace(hour=19)
    log = load_rows(a.log, 28)
    upd = load_rows(a.update, 10)
    log = per_waktu(log, upd, akhir)
    disusun = datetime.strptime(a.disusun, "%Y-%m-%d") if a.disusun else None
    k, baru, upd_p, aktif, merah_aktif, dep = hitung(log, upd, akhir)
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "laporan.html"), "w", encoding="utf-8").write(
        buat_html(k, baru, upd_p, aktif, merah_aktif, dep, log, a.contoh, disusun))
    json.dump(buat_slides(k, baru, upd_p, aktif, merah_aktif, a.contoh, a.slide_awal, disusun),
              open(os.path.join(a.out, "slides.json"), "w", encoding="utf-8"), ensure_ascii=False)
    judul = f"{'CONTOH ' if a.contoh else ''}Laporan Harian Fast Response Nataru - {akhir:%Y-%m-%d} 19.00 WIB"
    ring = {"judul_doc": judul, "judul_slides": judul.replace("Laporan Harian", "Paparan Harian"),
            "baru": k["baru"], "kumulatif": k["kum"], "aktif": k["aktif"], "merah_aktif": k["merah_aktif"],
            "update_24jam": k["upd"], "ringkasan": kalimat_ringkas(k)}
    json.dump(ring, open(os.path.join(a.out, "ringkasan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(ring, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
