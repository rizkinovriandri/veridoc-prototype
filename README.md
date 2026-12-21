# VERIDOC — Prototipe Verifikasi Dokumen Impor/Ekspor & Kepatuhan Kepabeanan Berbasis Generative AI

(100% Data Transaksi Sintetis)

- **Demo Web Interaktif:** https://veridoc-prototype-inl.vercel.app
- **Repositori Kode Sumber:** https://github.com/rizkinovriandri/veridoc-prototype

## Struktur Berkas
- `index.html` & `docs/index.html` — Aplikasi web demo interaktif (menjalankan *Hybrid RAG* BM25 + TF-IDF Char N-Gram + RRF dan *Rule Engine* deterministik langsung di browser).
- `veridoc_engine.py` — Mesin utama Python (*Hybrid Retrieval*, *Rule Engine*, normalisasi entitas, *Prompt Builder* RCTICO + CoT, dan *guardrail* sitasi/injeksi).
- `eval_benchmark.py` — Skrip pengujian aktual pada 18 pertanyaan uji retrieval dan 12 paket dokumen sintetis.
- `kb_regulasi.json` — 16 potongan korpus regulasi terkurasi (15 berlaku, 1 dicabut).
- `dataset_sintetis.json` — 12 paket dokumen sintetis & 18 pertanyaan uji retrieval.
- `hasil/` — Keluaran aktual benchmark (`benchmark_summary.json`, `eval_retrieval.csv`, `arsitektur_veridoc.png`).

## Menjalankan Lokal
```bash
python eval_benchmark.py
```
Atau buka langsung `index.html` di peramban.
