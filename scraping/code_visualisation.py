# -*- coding: utf-8 -*-
"""
code_visualisation.py
=====================
Visualisasi distribusi dataset final hasil pelabelan.

Sumber data : results_final/dataset_labeled_final.csv
Output      : results_visualisation/  (gambar PNG)

Script ini hanya MEMBACA dataset final; tidak mengubah data apa pun.

Cara pakai (dari folder mana pun):
    python scraping/code_visualisation.py
    python scraping/code_visualisation.py --input path/ke/dataset.csv --output-dir path/keluaran

Gambar yang dihasilkan:
    01_distribusi_sentimen.png       Distribusi sentimen keseluruhan
    02_distribusi_aspek.png          Distribusi aspek keseluruhan
    03_sentimen_per_sumber.png       Sentimen per platform (jumlah + komposisi)
    04_aspek_per_sumber.png          Aspek per platform (100% stacked bar)
    05_heatmap_sentimen_aspek.png    Tabulasi silang sentimen x aspek
    06_panjang_teks.png              Sebaran panjang komentar (jumlah kata)
    07_komposisi_sumber.png          Komposisi jumlah data per platform
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend non-interaktif, aman untuk CLI

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ---------------------------------------------------------------------------
# Konfigurasi
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = BASE_DIR / "results_final" / "dataset_labeled_final.csv"
DEFAULT_OUTPUT_DIR = BASE_DIR / "results_visualisation"

REQUIRED_COLUMNS = ["id", "text", "Sentimen", "Aspek", "Sumber"]

SENTIMEN_ORDER = ["Negatif", "Netral", "Positif"]
SENTIMEN_COLORS = {
    "Negatif": "#d9534f",
    "Netral": "#9e9e9e",
    "Positif": "#4caf50",
}

SUMBER_ORDER = ["tiktok", "x", "youtube"]
SUMBER_LABEL = {"tiktok": "TikTok", "x": "X", "youtube": "YouTube"}

ASPEK_COLORS = [
    "#4e79a7",
    "#f28e2b",
    "#59a14f",
    "#b07aa1",
    "#76b7b2",
]

ENCODING = "utf-8-sig"
DPI = 200


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def load_dataset(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Dataset tidak ditemukan: {path}")

    df = pd.read_csv(path, encoding=ENCODING)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Kolom wajib tidak ada: {missing}")

    if df.empty:
        raise ValueError(f"Dataset kosong: {path}")

    return df


def setup_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "savefig.dpi": DPI,
            "savefig.bbox": "tight",
            "savefig.facecolor": "white",
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "font.size": 10,
        }
    )


def save(fig: plt.Figure, output_dir: Path, filename: str) -> None:
    path = output_dir / filename
    fig.savefig(path)
    plt.close(fig)
    print(f"  disimpan: {path.name}")


def annotate_bars(ax, values, horizontal: bool = False, fmt="{:.0f}") -> None:
    """Tambahkan label nilai di ujung bar."""
    for patch, value in zip(ax.patches, values):
        if horizontal:
            x = patch.get_width()
            y = patch.get_y() + patch.get_height() / 2
            ax.text(x, y, " " + fmt.format(value), va="center", ha="left", fontsize=9)
        else:
            x = patch.get_x() + patch.get_width() / 2
            y = patch.get_height()
            ax.text(x, y, fmt.format(value) + "\n", va="bottom", ha="center", fontsize=9)


# ---------------------------------------------------------------------------
# Visualisasi
# ---------------------------------------------------------------------------
def plot_sentimen(df: pd.DataFrame, output_dir: Path) -> None:
    counts = df["Sentimen"].value_counts().reindex(SENTIMEN_ORDER).fillna(0).astype(int)
    total = counts.sum()
    pct = counts / total * 100

    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(
        counts.index,
        counts.values,
        color=[SENTIMEN_COLORS[s] for s in counts.index],
        width=0.6,
        edgecolor="white",
    )

    for bar, n, p in zip(bars, counts.values, pct.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{n:,}\n({p:.1f}%)".replace(",", "."),
            ha="center",
            va="bottom",
            fontsize=10,
        )

    ax.set_title("Distribusi Sentimen Dataset Final (n = {:,})".format(total).replace(",", "."))
    ax.set_xlabel("Sentimen")
    ax.set_ylabel("Jumlah Komentar")
    ax.set_ylim(0, counts.max() * 1.18)
    ax.grid(axis="x", visible=False)
    sns.despine(ax=ax)

    save(fig, output_dir, "01_distribusi_sentimen.png")


def plot_aspek(df: pd.DataFrame, output_dir: Path) -> None:
    counts = df["Aspek"].value_counts().sort_values(ascending=True)
    total = counts.sum()

    fig, ax = plt.subplots(figsize=(9, 5))
    colors = ASPEK_COLORS[: len(counts)][::-1]
    bars = ax.barh(counts.index, counts.values, color=colors, edgecolor="white")

    for bar, n in zip(bars, counts.values):
        p = n / total * 100
        ax.text(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2,
            f"  {n:,} ({p:.1f}%)".replace(",", "."),
            va="center",
            ha="left",
            fontsize=9,
        )

    ax.set_title("Distribusi Aspek Dataset Final (n = {:,})".format(total).replace(",", "."))
    ax.set_xlabel("Jumlah Komentar")
    ax.set_ylabel("")
    ax.set_xlim(0, counts.max() * 1.25)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)

    save(fig, output_dir, "02_distribusi_aspek.png")


def plot_sentimen_per_sumber(df: pd.DataFrame, output_dir: Path) -> None:
    table = (
        df.pivot_table(index="Sumber", columns="Sentimen", values="id", aggfunc="count")
        .reindex(index=SUMBER_ORDER, columns=SENTIMEN_ORDER)
        .fillna(0)
        .astype(int)
    )
    pct = table.div(table.sum(axis=1), axis=0) * 100
    labels = [SUMBER_LABEL[s] for s in table.index]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1.15, 1]})

    # Panel kiri: jumlah absolut
    table.plot(
        kind="bar",
        ax=ax1,
        color=[SENTIMEN_COLORS[s] for s in SENTIMEN_ORDER],
        width=0.78,
        edgecolor="white",
    )
    for container in ax1.containers:
        ax1.bar_label(container, fmt="%d", fontsize=8, padding=2)
    ax1.set_title("Jumlah Komentar")
    ax1.set_xlabel("")
    ax1.set_ylabel("Jumlah Komentar")
    ax1.set_xticklabels(labels, rotation=0)
    ax1.set_ylim(0, table.values.max() * 1.15)
    ax1.grid(axis="x", visible=False)
    sns.despine(ax=ax1)

    # Panel kanan: komposisi 100% (adil antar platform)
    bottom = pd.Series(0.0, index=pct.index)
    for sentimen in SENTIMEN_ORDER:
        values = pct[sentimen]
        ax2.bar(
            labels,
            values,
            bottom=bottom,
            color=SENTIMEN_COLORS[sentimen],
            label=sentimen,
            edgecolor="white",
            width=0.6,
        )
        for x, (v, b) in enumerate(zip(values, bottom)):
            if v >= 5:
                ax2.text(x, b + v / 2, f"{v:.1f}%", ha="center", va="center",
                         fontsize=9, color="white", fontweight="bold")
        bottom += values

    ax2.set_title("Komposisi per Platform (100%)")
    ax2.set_xlabel("")
    ax2.set_ylabel("Persentase (%)")
    ax2.set_ylim(0, 100)
    ax2.grid(axis="x", visible=False)
    ax2.legend(title="Sentimen", loc="upper center",
               bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
    sns.despine(ax=ax2)

    fig.suptitle("Distribusi Sentimen per Platform", fontsize=13, fontweight="bold")
    fig.tight_layout()

    save(fig, output_dir, "03_sentimen_per_sumber.png")


def plot_aspek_per_sumber(df: pd.DataFrame, output_dir: Path) -> None:
    table = (
        df.pivot_table(index="Sumber", columns="Aspek", values="id", aggfunc="count")
        .reindex(index=SUMBER_ORDER)
        .fillna(0)
    )
    table = table[table.sum().sort_values(ascending=False).index]

    pct = table.div(table.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(10, 5))
    left = pd.Series(0.0, index=pct.index)
    colors = ASPEK_COLORS[: len(pct.columns)]

    for color, aspek in zip(colors, pct.columns):
        values = pct[aspek]
        ax.barh(
            [SUMBER_LABEL[s] for s in pct.index],
            values,
            left=left,
            color=color,
            label=aspek,
            edgecolor="white",
        )
        for y, (v, l) in enumerate(zip(values, left)):
            if v >= 6:
                ax.text(l + v / 2, y, f"{v:.1f}%", ha="center", va="center",
                        fontsize=8.5, color="white", fontweight="bold")
        left += values

    ax.set_title("Komposisi Aspek per Platform (100%)")
    ax.set_xlabel("Persentase (%)")
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.legend(title="Aspek", bbox_to_anchor=(1.01, 1), loc="upper left", frameon=True)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)

    save(fig, output_dir, "04_aspek_per_sumber.png")


def plot_heatmap(df: pd.DataFrame, output_dir: Path) -> None:
    table = (
        pd.crosstab(df["Sentimen"], df["Aspek"])
        .reindex(index=SENTIMEN_ORDER)
    )
    table = table[table.sum().sort_values(ascending=False).index]

    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.heatmap(
        table,
        annot=True,
        fmt="d",
        cmap="Blues",
        linewidths=0.6,
        linecolor="white",
        cbar_kws={"label": "Jumlah komentar"},
        ax=ax,
    )
    ax.set_title("Tabulasi Silang Sentimen x Aspek")
    ax.set_xlabel("")
    ax.set_ylabel("Sentimen")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")

    save(fig, output_dir, "05_heatmap_sentimen_aspek.png")


def plot_panjang_teks(df: pd.DataFrame, output_dir: Path) -> None:
    data = df.copy()
    data["jumlah_kata"] = data["text"].astype(str).str.split().str.len()

    hi = int(data["jumlah_kata"].quantile(0.95))
    hi = max(hi, 10)

    fig, axes = plt.subplots(1, len(SUMBER_ORDER), figsize=(13, 4), sharey=True)
    for ax, sumber in zip(axes, SUMBER_ORDER):
        raw = data.loc[data["Sumber"] == sumber, "jumlah_kata"]
        sub = raw.clip(upper=hi)
        ax.hist(sub, bins=30, color="#4e79a7", edgecolor="white", alpha=0.9)
        ax.set_title(SUMBER_LABEL[sumber] + f" (n={len(sub):,})".replace(",", "."))
        ax.set_xlabel(f"Jumlah kata (batang terakhir = >{hi})")
        ax.grid(axis="x", visible=False)
        sns.despine(ax=ax)
    axes[0].set_ylabel("Frekuensi")

    fig.suptitle("Sebaran Panjang Komentar per Platform", fontsize=13, fontweight="bold")
    fig.tight_layout()

    save(fig, output_dir, "06_panjang_teks.png")


def plot_komposisi_sumber(df: pd.DataFrame, output_dir: Path) -> None:
    counts = df["Sumber"].value_counts().reindex(SUMBER_ORDER)
    total = counts.sum()

    fig, ax = plt.subplots(figsize=(6, 5))
    wedges, _, autotexts = ax.pie(
        counts.values,
        labels=[SUMBER_LABEL[s] for s in counts.index],
        autopct=lambda p: f"{p:.1f}%",
        colors=["#4e79a7", "#f28e2b", "#59a14f"],
        startangle=90,
        counterclock=False,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        textprops={"fontsize": 10},
    )
    for t in autotexts:
        t.set_color("white")
        t.set_fontweight("bold")

    ax.set_title("Komposisi Data per Platform (n = {:,})".format(total).replace(",", "."))
    ax.axis("equal")

    save(fig, output_dir, "07_komposisi_sumber.png")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Visualisasi distribusi dataset final.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT,
                        help=f"Path dataset final (default: {DEFAULT_INPUT})")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR,
                        help=f"Folder output (default: {DEFAULT_OUTPUT_DIR})")
    args = parser.parse_args()

    try:
        df = load_dataset(args.input)
    except (FileNotFoundError, ValueError) as exc:
        print(f"[GAGAL] {exc}", file=sys.stderr)
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Data : {args.input}")
    print(f"Baris: {len(df):,}".replace(",", "."))
    print(f"Output: {args.output_dir}\n")

    setup_style()

    print("Membuat gambar:")
    plot_sentimen(df, args.output_dir)
    plot_aspek(df, args.output_dir)
    plot_sentimen_per_sumber(df, args.output_dir)
    plot_aspek_per_sumber(df, args.output_dir)
    plot_heatmap(df, args.output_dir)
    plot_panjang_teks(df, args.output_dir)
    plot_komposisi_sumber(df, args.output_dir)

    print("\nSelesai.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
