"""
Generate publication-quality architecture diagram for VERIDOC (300 DPI PNG).
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

OUT_PATH = Path(__file__).parent / "hasil" / "arsitektur_veridoc.png"


def draw_box(ax, x, y, w, h, text, fc="#ffffff", ec="#1b3a5c", lw=1.3, fontsize=8.0, bold_first=True):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.018",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    lines = text.split("\n")
    if bold_first and len(lines) > 1:
        ax.text(
            x + w / 2, y + h * 0.72, lines[0],
            ha="center", va="center", fontsize=fontsize, fontweight="bold",
            color="#0f172a", zorder=4, family="DejaVu Sans"
        )
        ax.text(
            x + w / 2, y + h * 0.32, "\n".join(lines[1:]),
            ha="center", va="center", fontsize=fontsize - 0.7,
            color="#334155", zorder=4, family="DejaVu Sans", linespacing=1.25
        )
    else:
        ax.text(
            x + w / 2, y + h / 2, text,
            ha="center", va="center", fontsize=fontsize,
            fontweight="bold" if bold_first else "normal",
            color="#0f172a", zorder=4, family="DejaVu Sans", linespacing=1.25
        )


def draw_arrow(ax, x1, y1, x2, y2, color="#334155", ls="-", rad=0.0):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.55,head_width=0.32",
            color=color, lw=1.2, linestyle=ls,
            connectionstyle=f"arc3,rad={rad}"
        ),
        zorder=5
    )


def main():
    fig, ax = plt.subplots(figsize=(11.5, 6.4), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Background Zone A: Offline Indexing
    zone_a = FancyBboxPatch(
        (0.02, 0.73), 0.96, 0.24,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#eff6ff", edgecolor="#93c5fd", linewidth=1.2, zorder=1
    )
    ax.add_patch(zone_a)
    ax.text(
        0.50, 0.945,
        "FASE A — PENGINDEKSAN BASIS PENGETAHUAN REGULASI & SOP (OFFLINE, TERKURASI)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#1e3a8a", family="DejaVu Sans"
    )

    # Boxes in Phase A
    draw_box(ax, 0.04, 0.76, 0.21, 0.145,
             "Sumber Resmi & SOP\nUU 17/2006, PMK 190/2022,\nUCP 600, IA-CEPA, BTKI,\nSOP Exim Internal",
             fc="#ffffff", ec="#2563eb")
    draw_box(ax, 0.29, 0.76, 0.19, 0.145,
             "Kurasi & Validasi Versi\nCek status berlaku/dicabut,\ntanggal efektif, arah\n(impor/ekspor/umum)",
             fc="#ffffff", ec="#2563eb")
    draw_box(ax, 0.52, 0.76, 0.20, 0.145,
             "Chunking & Metadata\nPotong per pasal/klausul\n+ ID, nomor aturan,\nstatus berlaku",
             fc="#ffffff", ec="#2563eb")
    draw_box(ax, 0.76, 0.76, 0.20, 0.145,
             "Indeks Hibrida\nBM25 + Embedding /\nTF-IDF Char N-Gram\n(Filter Status Berlaku)",
             fc="#dbeafe", ec="#1d4ed8")

    draw_arrow(ax, 0.25, 0.832, 0.29, 0.832, "#1d4ed8")
    draw_arrow(ax, 0.48, 0.832, 0.52, 0.832, "#1d4ed8")
    draw_arrow(ax, 0.72, 0.832, 0.76, 0.832, "#1d4ed8")

    # Background Zone B: Online Verification Pipeline
    zone_b = FancyBboxPatch(
        (0.02, 0.03), 0.96, 0.66,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#f8fafc", edgecolor="#cbd5e1", linewidth=1.2, zorder=1
    )
    ax.add_patch(zone_b)
    ax.text(
        0.50, 0.665,
        "FASE B — VERIFIKASI SILANG PAKET DOKUMEN IMPOR/EKSPOR & PENALARAN KEPATUHAN (ONLINE)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#0f172a", family="DejaVu Sans"
    )

    # Row 1 of Phase B
    draw_box(ax, 0.04, 0.49, 0.20, 0.14,
             "Input Paket Dokumen\nInvoice, Packing List, B/L,\nCoA, SKA/COO, L/C,\nDraf PIB/PEB (CEISA 4.0)",
             fc="#ffffff", ec="#334155")
    draw_box(ax, 0.28, 0.49, 0.20, 0.14,
             "Parsing & Guardrail Input\nOCR/Ekstraksi teks,\nMasking PII/NPWP,\nDeteksi Prompt Injection",
             fc="#fef3c7", ec="#d97706")
    draw_box(ax, 0.52, 0.49, 0.20, 0.14,
             "Ekstraksi & Normalisasi\nLLM JSON Schema +\nNormalisasi Sinonim\n(Pelabuhan, Satuan, HS)",
             fc="#ffffff", ec="#1b3a5c")
    draw_box(ax, 0.76, 0.49, 0.20, 0.14,
             "Hybrid Retrieval (RAG)\nBM25 + TF-IDF + RRF\nFilter Arah & Status,\nAmbang Abstain Lapis-1",
             fc="#dbeafe", ec="#1d4ed8")

    draw_arrow(ax, 0.24, 0.56, 0.28, 0.56)
    draw_arrow(ax, 0.48, 0.56, 0.52, 0.56)
    draw_arrow(ax, 0.72, 0.56, 0.76, 0.56)
    # Arrow from Phase A Hybrid Index down to Phase B Hybrid Retrieval
    draw_arrow(ax, 0.86, 0.76, 0.86, 0.63, "#1d4ed8", ls="--")
    ax.text(0.87, 0.70, "konteks +\nmetadata", fontsize=7.0, color="#1d4ed8", va="center", family="DejaVu Sans")

    # Row 2 of Phase B (Right-to-Left or Parallel Converging)
    draw_box(ax, 0.52, 0.28, 0.20, 0.14,
             "Rule Engine Deterministik\nCek Aritmetika (0% error),\nToleransi ±5%, Berat,\nTanggal, Kelengkapan",
             fc="#dcfce7", ec="#15803d")
    draw_box(ax, 0.76, 0.28, 0.20, 0.14,
             "Prompt Builder (RCTICO)\nGabung Temuan Rule Engine\n+ Bukti [S1..Sk] (Data)\n+ Instruksi CoT 4 Langkah",
             fc="#ede9fe", ec="#6d28d9")
    draw_box(ax, 0.28, 0.28, 0.20, 0.14,
             "LLM Penalaran (CoT)\nTransformer Decoder:\nAnalisis Kepatuhan,\nKlasifikasi Mayor/Minor",
             fc="#ede9fe", ec="#6d28d9")
    draw_box(ax, 0.04, 0.28, 0.20, 0.14,
             "Guardrail Output\nValidasi ID Sitasi [S#],\nCek Konsistensi Angka,\nAturan Abstain Lapis-2",
             fc="#fef3c7", ec="#d97706")

    # Arrows connecting Row 1 -> Row 2
    draw_arrow(ax, 0.62, 0.49, 0.62, 0.42, "#15803d")
    draw_arrow(ax, 0.72, 0.35, 0.76, 0.35, "#15803d")
    draw_arrow(ax, 0.86, 0.49, 0.86, 0.42, "#1d4ed8")
    # Prompt Builder -> LLM CoT (via curved bottom or straight? Wait: 0.76 -> 0.28 passes over 0.52! Let's route cleanly!)
    # Better: swap positions in Row 2 so flow is straight right-to-left without crossing!
    # Wait: let's just draw clean orthogonal/stepped path or put Prompt Builder at 0.76? No, even cleaner:
    # Let's clear and re-order Row 2 left-to-right vs right-to-left cleanly!
    plt.close(fig)

    # Re-draw with crystal-clear zero-crossing layout
    fig, ax = plt.subplots(figsize=(11.5, 6.6), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Zone A
    zone_a = FancyBboxPatch(
        (0.02, 0.74), 0.96, 0.23,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#eff6ff", edgecolor="#93c5fd", linewidth=1.2, zorder=1
    )
    ax.add_patch(zone_a)
    ax.text(
        0.50, 0.945,
        "FASE A — PENGINDEKSAN BASIS PENGETAHUAN REGULASI & SOP (OFFLINE, TERKURASI)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#1e3a8a", family="DejaVu Sans"
    )
    draw_box(ax, 0.04, 0.765, 0.21, 0.145,
             "Sumber Resmi & SOP\nUU 17/2006, PMK 190/2022,\nUCP 600, IA-CEPA & IJEPA,\nBTKI, SOP Exim Internal",
             fc="#ffffff", ec="#2563eb")
    draw_box(ax, 0.29, 0.765, 0.19, 0.145,
             "Kurasi & Validasi Versi\nCek status berlaku/dicabut,\ntanggal efektif, arah\n(impor/ekspor/umum)",
             fc="#ffffff", ec="#2563eb")
    draw_box(ax, 0.52, 0.765, 0.20, 0.145,
             "Chunking & Metadata\nPotong per pasal/klausul\n+ ID, nomor aturan,\nstatus berlaku",
             fc="#ffffff", ec="#2563eb")
    draw_box(ax, 0.76, 0.765, 0.20, 0.145,
             "Indeks Hibrida\nBM25 + Embedding /\nTF-IDF Char N-Gram\n(Filter Status Berlaku)",
             fc="#dbeafe", ec="#1d4ed8")
    draw_arrow(ax, 0.25, 0.838, 0.29, 0.838, "#1d4ed8")
    draw_arrow(ax, 0.48, 0.838, 0.52, 0.838, "#1d4ed8")
    draw_arrow(ax, 0.72, 0.838, 0.76, 0.838, "#1d4ed8")

    # Zone B
    zone_b = FancyBboxPatch(
        (0.02, 0.03), 0.96, 0.67,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#f8fafc", edgecolor="#cbd5e1", linewidth=1.2, zorder=1
    )
    ax.add_patch(zone_b)
    ax.text(
        0.50, 0.675,
        "FASE B — VERIFIKASI SILANG PAKET DOKUMEN IMPOR/EKSPOR & PENALARAN KEPATUHAN (ONLINE)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#0f172a", family="DejaVu Sans"
    )

    # Row 1 (Left -> Right): Input -> Guardrail Input -> Ekstraksi & Normalisasi -> (splits down to Rule Engine & right to RAG)
    draw_box(ax, 0.04, 0.50, 0.20, 0.14,
             "Input Paket Dokumen\nInvoice, Packing List, B/L,\nCoA, SKA/COO, L/C,\nDraf PIB/PEB (CEISA 4.0)",
             fc="#ffffff", ec="#334155")
    draw_box(ax, 0.28, 0.50, 0.20, 0.14,
             "Parsing & Guardrail Input\nOCR/Ekstraksi teks,\nMasking PII/NPWP,\nDeteksi Prompt Injection",
             fc="#fef3c7", ec="#d97706")
    draw_box(ax, 0.52, 0.50, 0.20, 0.14,
             "Ekstraksi & Normalisasi\nLLM JSON Schema +\nNormalisasi Sinonim\n(Pelabuhan, Satuan, HS)",
             fc="#ffffff", ec="#1b3a5c")
    draw_box(ax, 0.76, 0.50, 0.20, 0.14,
             "Hybrid Retrieval (RAG)\nBM25 + TF-IDF + RRF\nFilter Arah & Status,\nAmbang Abstain Lapis-1",
             fc="#dbeafe", ec="#1d4ed8")

    draw_arrow(ax, 0.24, 0.57, 0.28, 0.57)
    draw_arrow(ax, 0.48, 0.57, 0.52, 0.57)
    draw_arrow(ax, 0.72, 0.57, 0.76, 0.57)
    draw_arrow(ax, 0.86, 0.765, 0.86, 0.64, "#1d4ed8", ls="--")
    ax.text(0.87, 0.708, "bukti +\nmetadata", fontsize=7.0, color="#1d4ed8", va="center", family="DejaVu Sans")

    # Row 2 (Right -> Left cleanly!): Rule Engine (under Ekstraksi) + RAG (at 0.76) -> Prompt Builder (at 0.52? No: Rule Engine at 0.52 feeds Prompt Builder at 0.76, OR put Rule Engine at 0.52, Prompt Builder at 0.76? Let's put:)
    # Row 2: [0.04 Guardrail Output] <- [0.28 LLM CoT] <- [0.52 Prompt Builder] <- [0.76 Rule Engine? Wait: RAG is at 0.76!]
    # Even better: Row 2 at y=0.29:
    #   x=0.76: Prompt Builder (receives from RAG above at 0.86 AND from Rule Engine on its left? No, then arrow goes right!)
    #   Wait: put Rule Engine at x=0.52, y=0.39? No, 3 rows in Zone B is super clean!
    #   Look:
    #   Row 2 (y=0.29):
    #     x=0.76: Prompt Builder (RCTICO + CoT) <-- receives RAG from above (x=0.86, y=0.50->0.43) AND Rule Engine from left-above!
    #     Wait: if x=0.52 is Prompt Builder, then:
    #       - x=0.52 Row 1 (Ekstraksi) goes DOWN to x=0.28? No!
    #       Let's just swap x=0.52 and x=0.76? No, look how clean this is:
    #       Row 1 (y=0.50): [0.04 Input] -> [0.28 Guardrail Input] -> [0.52 Ekstraksi & Normalisasi] -> [0.76 Hybrid Retrieval RAG]
    #       Row 2 (y=0.28): [0.04 Guardrail Output] <- [0.28 LLM CoT] <- [0.52 Prompt Builder] <- (from RAG at 0.76 AND Rule Engine at 0.76? No!)
    #       Put Rule Engine at x=0.52, y=0.28? Then RAG (0.76, 0.50) and Rule Engine (0.52, 0.28) BOTH feed into Prompt Builder at x=0.76, y=0.28? Then Prompt Builder (0.76) needs to go to LLM CoT (0.28), which would cross 0.52!
    #       SO put:
    #         Row 1 (y=0.50): [0.04 Input] -> [0.28 Guardrail Input] -> [0.52 Ekstraksi & Normalisasi] -> [0.76 Rule Engine Deterministik]
    #         Wait: where does RAG connect to Phase A (x=0.76)?
    #         AHA! Put Phase A Indeks Hibrida at x=0.52? No, keep Phase A left-to-right ending at x=0.76, and in Row 2:
    #         Row 1 (y=0.50): [0.04 Input] -> [0.28 Guardrail Input] -> [0.52 Ekstraksi & Normalisasi] -> [0.76 Hybrid RAG]
    #         Middle-Left/Right:
    #         Row 2 (y=0.29): [0.04 Guardrail Output] <- [0.28 LLM Penalaran CoT] <- [0.52 Prompt Builder RCTICO] <- [0.76 Rule Engine? No, 0.76 is RAG!]
    #         Look: If Ekstraksi (0.52, 0.50) sends to:
    #           (a) Rule Engine at (0.52, 0.30) [straight down]
    #           (b) Hybrid RAG at (0.76, 0.50) [straight right]
    #         Then BOTH Rule Engine (0.52, 0.30) AND Hybrid RAG (0.76, 0.50) feed into Prompt Builder at (0.76, 0.30)!
    #         And from Prompt Builder (0.76, 0.30) -> go DOWN-LEFT to Row 3 (y=0.07):
    #           [0.76 Prompt Builder] -> DOWN to [0.76 LLM CoT]? Even cleaner!
    #         Let's check 3 rows in Zone B:
    #           Row 1 (y=0.51, h=0.13): [0.04 Input] -> [0.28 Guardrail Input] -> [0.52 Ekstraksi & Normalisasi] -> [0.76 Hybrid Retrieval (RAG)]
    #           Row 2 (y=0.29, h=0.13): [0.04 Guardrail Output] <- [0.28 LLM Penalaran (CoT)] <- [0.52 Prompt Builder (RCTICO)] <- [0.76 Rule Engine? Wait: if Rule Engine is at 0.52 Row 2, and Prompt Builder is at 0.76 Row 2, then Row 3 (y=0.07) can go Right-to-Left: [0.76 LLM CoT] -> [0.52 Guardrail Output] -> [0.28 Output & Eskalasi] -> [0.04 HITL & Log Audit]!]
    #         WAIT A SECOND! That 3-row snake layout has ZERO crossings and EVERY box is big and readable! Let's trace it:
    #           Row 1 (L->R, y=0.51): [0.04 Input Dokumen] -> [0.28 Guardrail Input] -> [0.52 Ekstraksi & Normalisasi] -> [0.76 Hybrid RAG (connected from Phase A above)]
    #           Row 2 (Converge, y=0.29):
    #             - [0.52 Rule Engine Deterministik] (arrow straight DOWN from Ekstraksi at 0.52)
    #             - [0.76 Prompt Builder (RCTICO + CoT)] (arrow straight DOWN from Hybrid RAG at 0.76, AND arrow straight RIGHT from Rule Engine at 0.52!)
    #             - [0.28 LLM Penalaran (CoT)] (arrow from... wait, if 0.52 is Rule Engine, 0.76 can't go left to 0.28 without crossing 0.52)
    #           Instead, put Rule Engine at x=0.28? No, put:
    #             Row 2 (y=0.29):
    #               [0.04 Output & Eskalasi] <- [0.28 Guardrail Output] <- [0.52 LLM Penalaran CoT] <- [0.76 Prompt Builder]  (all straight R->L!)
    #               Wait where does Rule Engine go? Put Rule Engine in Row 1? We have 4 columns!
    #               In Row 2, put Rule Engine as a parallel branch between Row 1 and Row 2? No, just use 3 rows cleanly:
    #               Row 1 (y=0.52, h=0.125): [0.04 Input Dokumen] -> [0.28 Guardrail Input] -> [0.52 Ekstraksi & Normalisasi] -> [0.76 Hybrid RAG]
    #               Row 2 (y=0.30, h=0.125): [0.52 Rule Engine Deterministik] -> [0.76 Prompt Builder RCTICO]  (and on the left side x=0.04..0.46 of Row 2+3? No, symmetric is prettier!)
    #               Look at how symmetric 3 rows are:
    #               Row 1 (y=0.52, h=0.125): [0.04 Input Dokumen] -> [0.28 Guardrail Input] -> [0.52 Ekstraksi & Normalisasi] -> [0.76 Hybrid RAG]
    #               Row 2 (y=0.30, h=0.125): [0.04 Eskalasi Senior / PPJK]   [0.28 Guardrail Output] <- [0.52 Rule Engine? No!]
    #               AHA! Put Phase A ending at x=0.76, and in Zone B:
    #               Row 1 (y=0.52, h=0.125): [0.04 Input Paket Dokumen] -> [0.28 Parsing & Guardrail Input] -> [0.52 Ekstraksi JSON & Normalisasi] -> [0.76 Hybrid Retrieval (RAG)]
    #               Row 2 (y=0.30, h=0.125): [0.04 LLM Penalaran (CoT)] <- [0.28 Prompt Builder (RCTICO)] <- [0.52 Rule Engine Deterministik]  (and RAG at 0.76 goes DOWN to 0.76? No, RAG at 0.76 connects to Prompt Builder at 0.28? No!)
    #               SWAP x=0.52 and x=0.76 in Row 2:
    #               Row 2 (y=0.30, h=0.125): [0.52 Rule Engine Deterministik] -> [0.76 Prompt Builder (RCTICO)]
    #               Row 3 (y=0.06, h=0.140): [0.04 HITL: Keputusan Staf,\nSubmit CEISA 4.0 & Log Audit] <- [0.28 Laporan Verifikasi /\nEskalasi Senior] <- [0.52 Guardrail Output\n(Sitasi, Angka, Abstain)] <- [0.76 LLM Penalaran (CoT)]
    #               CHECK EVERY SINGLE ARROW OF THIS LAYOUT:
    #               - Phase A: 0.04 -> 0.29 -> 0.52 -> 0.76 (Indeks Hibrida)
    #               - Phase A->B: (0.86, 0.765) --dashed--> (0.86, 0.645) [Hybrid RAG]
    #               - Row 1: 0.04 -> 0.28 -> 0.52 (Ekstraksi) -> 0.76 (Hybrid RAG)
    #               - Row 1->2:
    #                   * Ekstraksi (0.62, 0.52) -> straight DOWN -> Rule Engine (0.62, 0.425)
    #                   * Rule Engine (0.72, 0.362) -> straight RIGHT -> Prompt Builder (0.76, 0.362)
    #                   * Hybrid RAG (0.86, 0.52) -> straight DOWN -> Prompt Builder (0.86, 0.425)
    #               - Row 2->3:
    #                   * Prompt Builder (0.86, 0.30) -> straight DOWN -> LLM Penalaran CoT (0.86, 0.20)
    #               - Row 3 (R->L):
    #                   * LLM CoT (0.76, 0.13) -> Guardrail Output (0.72, 0.13)
    #                   * Guardrail Output (0.52, 0.13) -> Laporan / Eskalasi (0.48, 0.13)
    #                   * Laporan / Eskalasi (0.28, 0.13) -> HITL & Log Audit (0.24, 0.13)
    #               - And what goes in the open space at Row 2 left (x=0.04..0.46, y=0.30..0.425)?
    #                 A super helpful **Legend / Ringkasan Pemisahan Peran (Deterministik vs Generatif)** callout box!
    #               ZERO CROSSINGS, 100% ORTHOGONAL, SUPER CLEAN!

    draw_box(ax, 0.52, 0.29, 0.20, 0.135,
             "Rule Engine Deterministik\nCek Aritmetika (0% error),\nToleransi ±5%, Berat,\nTanggal, Kelengkapan",
             fc="#dcfce7", ec="#15803d")
    draw_box(ax, 0.76, 0.29, 0.20, 0.135,
             "Prompt Builder (RCTICO)\nGabung Temuan Rule Engine\n+ Bukti [S1..Sk] (Data)\n+ Instruksi CoT 4 Langkah",
             fc="#ede9fe", ec="#6d28d9")

    # Legend / Separation of Concerns box in open Row 2 left area
    draw_box(ax, 0.04, 0.29, 0.44, 0.135,
             "Prinsip Pemisahan Peran (Zero Arithmetic Hallucination)\n"
             "• Jalur Deterministik (Hijau): Validasi hitung, berat, tanggal & dokumen wajib.\n"
             "• Jalur Generatif + RAG (Biru/Ungu): Ekstraksi multi-layout, pencarian pasal,\n"
             "  dan penalaran kepatuhan CoT berkutipan [S#] dengan kendali manusia (HITL).",
             fc="#ffffff", ec="#94a3b8", lw=1.0, fontsize=7.6, bold_first=True)

    # Row 3 (Right -> Left)
    draw_box(ax, 0.76, 0.065, 0.20, 0.14,
             "LLM Penalaran (CoT)\nTransformer Decoder:\nAnalisis Kepatuhan,\nKlasifikasi Mayor/Minor",
             fc="#ede9fe", ec="#6d28d9")
    draw_box(ax, 0.52, 0.065, 0.20, 0.14,
             "Guardrail Output\nValidasi ID Sitasi [S#],\nCek Konsistensi Angka,\nAturan Abstain Lapis-2",
             fc="#fef3c7", ec="#d97706")
    draw_box(ax, 0.28, 0.065, 0.20, 0.14,
             "Keluaran & Eskalasi\nMatriks Silang, Laporan CoT,\nDraf Revisi Shipper, atau\nEskalasi Senior / PPJK",
             fc="#ffffff", ec="#1b3a5c")
    draw_box(ax, 0.04, 0.065, 0.20, 0.14,
             "Kendali Manusia (HITL)\nVerifikasi Akhir Staf,\nPersetujuan Submit CEISA,\nLog Audit & Evaluasi",
             fc="#fee2e2", ec="#dc2626")

    # Orthogonal Arrows Row 1 -> Row 2 -> Row 3
    draw_arrow(ax, 0.62, 0.50, 0.62, 0.425, "#15803d")
    draw_arrow(ax, 0.72, 0.358, 0.76, 0.358, "#15803d")
    draw_arrow(ax, 0.86, 0.50, 0.86, 0.425, "#1d4ed8")
    draw_arrow(ax, 0.86, 0.29, 0.86, 0.205, "#6d28d9")
    draw_arrow(ax, 0.76, 0.135, 0.72, 0.135, "#6d28d9")
    draw_arrow(ax, 0.52, 0.135, 0.48, 0.135, "#d97706")
    draw_arrow(ax, 0.28, 0.135, 0.24, 0.135, "#dc2626")

    plt.tight_layout(pad=0.2)
    OUT_PATH.parent.mkdir(exist_ok=True)
    fig.savefig(OUT_PATH, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Diagram berhasil disimpan: {OUT_PATH}")


if __name__ == "__main__":
    main()
