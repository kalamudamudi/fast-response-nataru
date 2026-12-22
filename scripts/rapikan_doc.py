"""Buat requests update_doc untuk merapikan laporan harian hasil impor HTML.

- Semua judul (HEADING_*) diberi keepWithNext agar tidak terpisah dari isinya.
- Lebar kolom tiap tabel diatur menurut teks header-nya.

Pemakaian:
  py -I rapikan_doc.py READ_DOC.json > req.json
Keluaran: {"requests": [...], "writeControl": {"requiredRevisionId": ...}}
"""
import json
import sys

LEBAR_HALAMAN = 451  # pt, lebar isi A4/Letter dengan margin bawaan (sedikit di bawah 468)

# header kolom pertama + jumlah kolom -> persen lebar
POLA = {
    ("Uraian", 3): [50, 25, 25],
    ("Uraian", 2): [28, 72],
    ("ID", 7): [11, 10, 21, 21, 12, 14, 11],
    ("ID", 6): [11, 15, 10, 24, 24, 16],
    ("ID", 4): [11, 18, 16, 55],
    ("Kedeputian/Unit", 5): [44, 14, 14, 14, 14],
}


def load(path):
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    if isinstance(d, dict) and "content" in d and isinstance(d["content"], dict):
        d = d["content"]
    if isinstance(d, list):  # bentuk [{"type":"text","text":"{...}"}]
        d = json.loads(d[0]["text"])
        d = d.get("content", d)
    return d


def teks(cell):
    out = ""
    for c in cell.get("content", []):
        for el in c.get("paragraph", {}).get("elements", []):
            out += el.get("textRun", {}).get("content", "")
    return out.strip()


def main():
    d = load(sys.argv[1])
    tab = d["tabs"][0]
    tab_id = tab["tabProperties"]["tabId"]
    body = tab["documentTab"]["body"]["content"]
    req = []
    for el in body:
        p = el.get("paragraph")
        if p and p.get("paragraphStyle", {}).get("namedStyleType", "").startswith("HEADING"):
            req.append({"updateParagraphStyle": {
                "range": {"startIndex": el["startIndex"], "endIndex": el["endIndex"], "tabId": tab_id},
                "paragraphStyle": {"keepWithNext": True}, "fields": "keepWithNext"}})
        t = el.get("table")
        if t:
            nc = t["columns"]
            kunci = (teks(t["tableRows"][0]["tableCells"][0]), nc)
            pct = POLA.get(kunci)
            if not pct:
                continue
            for ci, w in enumerate(pct):
                req.append({"updateTableColumnProperties": {
                    "tableStartLocation": {"index": el["startIndex"], "tabId": tab_id},
                    "columnIndices": [ci],
                    "tableColumnProperties": {"widthType": "FIXED_WIDTH",
                                              "width": {"magnitude": round(LEBAR_HALAMAN * w / 100, 1), "unit": "PT"}},
                    "fields": "width,widthType"}})
            # baris tabel jangan terpotong di pergantian halaman
            req.append({"updateTableRowStyle": {
                "tableStartLocation": {"index": el["startIndex"], "tabId": tab_id},
                "tableRowStyle": {"preventOverflow": True}, "fields": "preventOverflow"}})
    print(json.dumps({"requests": req, "writeControl": {"requiredRevisionId": d["revisionId"]}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
