"""
code_merge_data.py
==================
Script penggabungan dataset berlabel menjadi dataset final.

Alur:
    results_label/*_comments_labeled.csv  ->  results_final/dataset_labeled_merged.csv

Aturan:
- Hanya MEMBACA file dari results_label, tidak pernah mengubahnya.
- Output ditulis ulang sepenuhnya (overwrite) ke results_final.
- Kolom output: id, text, Sentimen, Aspek, Sumber
- Urutan baris: tiktok, x, youtube (masing-masing mengikuti urutan file sumber).
- Encoding UTF-8 with BOM, line ending CRLF (aman dibuka di Excel).

Cara pakai (dari folder mana pun):
    python scraping/code_merge_data.py
    python scraping/code_merge_data.py --dry-run     # hanya validasi, tidak menulis
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Konfigurasi
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent

LABEL_DIR = BASE_DIR / "results_label"
FINAL_DIR = BASE_DIR / "results_final"
OUTPUT_FILE = FINAL_DIR / "dataset_labeled_final.csv"

# (nilai kolom Sumber, nama file di results_label)
SOURCES = [
    ("tiktok", "tiktok_comments_labeled.csv"),
    ("x", "x_comments_labeled.csv"),
    ("youtube", "youtube_comments_labeled.csv"),
]

INPUT_COLUMNS = ["id", "text", "Sentimen", "Aspek"]
OUTPUT_COLUMNS = ["id", "text", "Sentimen", "Aspek", "Sumber"]

VALID_SENTIMEN = {"Positif", "Negatif", "Netral"}
VALID_ASPEK = {
    "Ekonomi atau Unit Usaha",
    "Kelembagaan atau Tata Kelola",
    "Regulasi atau Politik",
    "Infrastruktur Fisik",
    "Operasional dan Pengadaan",
}

ENCODING = "utf-8-sig"
LINE_TERMINATOR = "\r\n"


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def read_csv(path: Path) -> tuple[list[str], list[dict]]:
    """Baca CSV dengan dukungan BOM. Mengembalikan (fieldnames, rows)."""
    if not path.is_file():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")

    with path.open("r", encoding=ENCODING, newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)

    return fieldnames, rows


def validate_source(sumber: str, path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    """ Validasi struktur dan isi satu file sumber. """
    missing = [c for c in INPUT_COLUMNS if c not in fieldnames]
    if missing:
        raise ValueError(f"[{sumber}] kolom hilang di {path.name}: {missing}")

    if not rows:
        raise ValueError(f"[{sumber}] file kosong: {path.name}")

    blank_text = [r["id"] for r in rows if not (r.get("text") or "").strip()]
    if blank_text:
        raise ValueError(f"[{sumber}] teks kosong pada {len(blank_text)} baris, contoh id={blank_text[:5]}")

    bad_sentimen = [r["id"] for r in rows if r.get("Sentimen") not in VALID_SENTIMEN]
    if bad_sentimen:
        contoh = [(r["id"], r["Sentimen"]) for r in rows if r.get("Sentimen") not in VALID_SENTIMEN][:5]
        raise ValueError(f"[{sumber}] Sentimen tidak valid ({len(bad_sentimen)} baris): {contoh}")

    bad_aspek = [r["id"] for r in rows if r.get("Aspek") not in VALID_ASPEK]
    if bad_aspek:
        contoh = [(r["id"], r["Aspek"]) for r in rows if r.get("Aspek") not in VALID_ASPEK][:5]
        raise ValueError(f"[{sumber}] Aspek tidak valid ({len(bad_aspek)} baris): {contoh}")

    ids = [r["id"] for r in rows]
    duplicated = [i for i, n in Counter(ids).items() if n > 1]
    if duplicated:
        raise ValueError(f"[{sumber}] ID duplikat di dalam file: {duplicated[:5]}")


# ---------------------------------------------------------------------------
# Proses utama
# ---------------------------------------------------------------------------
def build_merged_rows() -> list[dict]:
    """Baca semua file labeled, validasi, lalu gabungkan sesuai urutan SOURCES."""
    merged: list[dict] = []
    seen_ids: set[str] = set()

    for sumber, filename in SOURCES:
        path = LABEL_DIR / filename
        fieldnames, rows = read_csv(path)
        validate_source(sumber, path, fieldnames, rows)

        for row in rows:
            row_id = row["id"]

            if row_id in seen_ids:
                raise ValueError(f"ID ganda antar sumber: {row_id} (sumber={sumber})")
            seen_ids.add(row_id)

            merged.append(
                {
                    "id": row_id,
                    "text": row["text"],
                    "Sentimen": row["Sentimen"],
                    "Aspek": row["Aspek"],
                    "Sumber": sumber,
                }
            )

        print(f"  {sumber:8s}: {len(rows):4d} baris  <- {filename}")

    return merged


def write_merged(rows: list[dict], output: Path) -> None:
    """Tulis dataset final (UTF-8 BOM + CRLF) secara utuh."""
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", encoding=ENCODING, newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=OUTPUT_COLUMNS,
            lineterminator=LINE_TERMINATOR,
        )
        writer.writeheader()
        writer.writerows(rows)


def print_summary(rows: list[dict]) -> None:
    print("\nRingkasan dataset final:")
    print(f"  total baris : {len(rows)}")
    print(f"  kolom       : {', '.join(OUTPUT_COLUMNS)}")

    per_sumber = Counter(r["Sumber"] for r in rows)
    print("  per sumber  : " + ", ".join(f"{k}={v}" for k, v in per_sumber.items()))

    per_sentimen = Counter(r["Sentimen"] for r in rows)
    print("  sentimen    : " + ", ".join(f"{k}={v}" for k, v in per_sentimen.most_common()))

    per_aspek = Counter(r["Aspek"] for r in rows)
    print("  aspek       : " + ", ".join(f"{k}={v}" for k, v in per_aspek.most_common()))


def main() -> int:
    parser = argparse.ArgumentParser(description="Gabungkan dataset berlabel menjadi dataset final.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validasi dan tampilkan ringkasan tanpa menulis file output.",
    )
    args = parser.parse_args()

    print("Membaca file labeled:")
    try:
        rows = build_merged_rows()
    except (FileNotFoundError, ValueError) as exc:
        print(f"\n[GAGAL] {exc}", file=sys.stderr)
        return 1

    print_summary(rows)

    if args.dry_run:
        print("\n[dry-run] Tidak ada file yang ditulis.")
        return 0

    write_merged(rows, OUTPUT_FILE)
    print(f"\nSelesai. Output: {OUTPUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
