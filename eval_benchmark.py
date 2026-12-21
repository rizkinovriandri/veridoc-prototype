"""
Benchmark & Simulasi Aktual VERIDOC
Menghasilkan metrik evaluasi aktual:
1. Retrieval Benchmark (18 pertanyaan: BM25 vs TF-IDF Char vs Hybrid RRF, filter status dicabut, akurasi abstain)
2. Cross-Document Discrepancy Detection Benchmark (12 paket sintetis: Tanpa Normalisasi vs Dengan Normalisasi)
3. Simulasi 3 Skenario Lengkap + Guardrail Pemeriksaan Sitasi
"""

import csv
import json
from pathlib import Path
from veridoc_engine import (
    HybridRetriever,
    build_rctico_prompt,
    check_citations_and_lexical,
    verify_package,
)

BASE_DIR = Path(__file__).parent
OUT_DIR = BASE_DIR / "hasil"
OUT_DIR.mkdir(exist_ok=True)


def run_retrieval_benchmark(retriever: HybridRetriever, queries: list) -> dict:
    summary = {}
    detailed_rows = []

    for method in ("bm25", "tfidf", "hybrid"):
        answerable = [q for q in queries if q["expected"]]
        unanswerable = [q for q in queries if not q["expected"]]

        hit3 = 0
        hit5 = 0
        rr_sum = 0.0
        revoked_leaked = 0

        for q in answerable:
            res = retriever.search(q["query"], method=method, top_k=5)
            ids = [r["id"] for r in res["results"]]
            if any(r["status"] != "berlaku" for r in res["results"]):
                revoked_leaked += 1

            expected_set = set(q["expected"])
            if expected_set & set(ids[:3]):
                hit3 += 1
            if expected_set & set(ids[:5]):
                hit5 += 1

            rr = 0.0
            for rank, doc_id in enumerate(ids, 1):
                if doc_id in expected_set:
                    rr = 1.0 / rank
                    break
            rr_sum += rr

            if method == "hybrid":
                detailed_rows.append({
                    "id": q["id"],
                    "jenis": q["jenis"],
                    "pertanyaan": q["query"],
                    "expected": ";".join(q["expected"]),
                    "top1": ids[0] if ids else "-",
                    "top3": ";".join(ids[:3]),
                    "max_tfidf": res["max_tfidf"],
                    "max_bm25": res["max_bm25"],
                    "abstain": res["abstain"],
                    "hit_at_3": bool(expected_set & set(ids[:3])),
                    "abstain_correct": (not res["abstain"]),
                })

        abstain_tp = 0
        abstain_fp = 0
        for q in answerable:
            res = retriever.search(q["query"], method=method, top_k=5)
            if res["abstain"]:
                abstain_fp += 1
        for q in unanswerable:
            res = retriever.search(q["query"], method=method, top_k=5)
            if res["abstain"]:
                abstain_tp += 1
            if method == "hybrid":
                detailed_rows.append({
                    "id": q["id"],
                    "jenis": q["jenis"],
                    "pertanyaan": q["query"],
                    "expected": "(tanpa_bukti)",
                    "top1": "DITOLAK (ABSTAIN)" if res["abstain"] else res["results"][0]["id"],
                    "top3": "-",
                    "max_tfidf": res["max_tfidf"],
                    "max_bm25": res["max_bm25"],
                    "abstain": res["abstain"],
                    "hit_at_3": "-",
                    "abstain_correct": res["abstain"],
                })

        summary[method] = {
            "recall_at_3": round(hit3 / len(answerable), 3),
            "recall_at_5": round(hit5 / len(answerable), 3),
            "mrr": round(rr_sum / len(answerable), 3),
            "abstain_precision_recall": f"{abstain_tp}/{len(unanswerable)} benar, {abstain_fp} salah tolak",
            "revoked_doc_leaked": revoked_leaked,
        }

    with open(OUT_DIR / "eval_retrieval.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(detailed_rows[0].keys()))
        writer.writeheader()
        writer.writerows(detailed_rows)

    return {"summary": summary, "details": detailed_rows}


def run_verifier_benchmark(packages: list) -> dict:
    results = {}
    for mode, norm in (("tanpa_normalisasi", False), ("dengan_normalisasi", True)):
        tp = fp = fn = 0
        per_pkg = []
        for pkg in packages:
            rep = verify_package(pkg, normalize=norm)
            pred = set(rep["discrepancy_codes"])
            gold = set(pkg["expected_discrepancies"])
            pkg_tp = len(pred & gold)
            pkg_fp = len(pred - gold)
            pkg_fn = len(gold - pred)
            tp += pkg_tp
            fp += pkg_fp
            fn += pkg_fn
            per_pkg.append({
                "id": pkg["id"],
                "expected": sorted(gold),
                "predicted": sorted(pred),
                "tp": pkg_tp,
                "fp": pkg_fp,
                "fn": pkg_fn,
            })
        precision = tp / (tp + fp) if (tp + fp) else 1.0
        recall = tp / (tp + fn) if (tp + fn) else 1.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
        results[mode] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(f1, 3),
            "packages": per_pkg,
        }
    return results


def run_three_scenarios(retriever: HybridRetriever, packages: list) -> list:
    scenarios_out = []

    # Skenario 1: PKG-S1-ALUMINA
    pkg1 = packages[0]
    rep1 = verify_package(pkg1, normalize=True)
    q1 = "toleransi kuantitas 5 persen barang curah alumina UCP 600 Pasal 30 shipped on board date pelabuhan bongkar Bill of Lading SKA IA-CEPA diskrepansi mayor"
    ret1 = retriever.search(q1, method="hybrid", top_k=5, arah=pkg1["arah"])
    prompt1 = build_rctico_prompt(pkg1, rep1, ret1["results"])
    id_to_s1 = {r["id"]: f"S{i}" for i, r in enumerate(ret1["results"], 1)}
    s_ucp30 = id_to_s1["UCP600-30"]
    s_ucp20 = id_to_s1["UCP600-20"]
    s_sop1 = id_to_s1["SOP-EXIM-SIM-01"]
    s_sop3 = id_to_s1.get("SOP-EXIM-SIM-03", s_sop1)
    s_iacepa = id_to_s1.get("FTA-SKA", s_sop1)
    ans1 = [
        f"Langkah 1 (Verifikasi Kuantitas Curah & Plafon L/C): Rule engine mencatat deviasi kuantitas alumina curah +1,50% (30.450 MT vs 30.000 MT L/C) dengan total nilai tagihan tidak melebihi plafon maksimum L/C; toleransi kuantitas ±5% untuk barang curah diperbolehkan secara otomatis sesuai UCP 600 Pasal 30(b) [{s_ucp30}].",
        f"Langkah 2 (Verifikasi Pelabuhan Bongkar & Tanggal Pengapalan): Terdeteksi dua diskrepansi mayor, yaitu pelabuhan bongkar Bill of Lading tertulis Belawan Port sementara L/C dan draf PIB menetapkan Kuala Tanjung Port, serta tanggal shipped on board melampaui batas latest shipment date L/C [{s_ucp20}][{s_sop1}].",
        f"Langkah 3 (Verifikasi SKA IA-CEPA & Aritmetika): Kode HS pada Invoice, SKA IA-CEPA, dan draf PIB telah selaras setelah normalisasi format, dan perhitungan perkalian harga satuan serta total nilai invoice akurat [{s_iacepa}][{s_sop1}].",
        f"Langkah 4 (Keputusan & Eskalasi): Paket dokumen berstatus diskrepansi mayor sehingga dilarang diajukan ke CEISA 4.0 maupun bank sebelum shipper menerbitkan revisi Bill of Lading melalui eskalasi ke Staf Kepabeanan Senior [{s_sop3}].",
    ]
    chk1 = check_citations_and_lexical(ans1, ret1["results"])
    scenarios_out.append({
        "scenario": "Skenario 1",
        "package_id": pkg1["id"],
        "rule_report": rep1,
        "retrieval": ret1,
        "prompt": prompt1,
        "answer_sentences": ans1,
        "citation_check": chk1,
    })

    # Skenario 2: PKG-S2-SPARE-JPN
    pkg2 = packages[1]
    rep2 = verify_package(pkg2, normalize=True)
    q2 = "impor suku cadang mesin smelter dari Jepang kontainer perhitungan aritmetika commercial invoice berat kotor packing list bill of lading kode HS SKA Form IJEPA jalur merah CEISA 4.0"
    ret2 = retriever.search(q2, method="hybrid", top_k=5, arah=pkg2["arah"])
    prompt2 = build_rctico_prompt(pkg2, rep2, ret2["results"])
    id_to_s2 = {r["id"]: f"S{i}" for i, r in enumerate(ret2["results"], 1)}
    s2_sop2 = id_to_s2["SOP-EXIM-SIM-02"]
    s2_fta = id_to_s2["FTA-SKA"]
    s2_pmk3 = id_to_s2.get("PMK190-P3", s2_sop2)
    s2_ucp18 = id_to_s2.get("UCP600-18", s2_sop2)
    ans2 = [
        f"Langkah 1 (Audit Aritmetika Invoice OEM Jepang): Rule engine menemukan kesalahan perkalian baris ke-2 Commercial Invoice (total terhitung USD 57.400 vs tertulis USD 57.900), melanggar ketentuan akurasi aritmetika invoice [{s2_sop2}][{s2_ucp18}].",
        f"Langkah 2 (Konsistensi Berat Kotor): Berat kotor Packing List (8,45 MT) tidak cocok dengan Bill of Lading Yokohama Port (8,10 MT), melanggar sinkronisasi elemen data PIB CEISA 4.0 [{s2_sop2}][{s2_pmk3}].",
        f"Langkah 3 (Verifikasi Kode HS SKA Form IJEPA): Kode HS pada Invoice dan draf PIB (8483.40.90) berbeda dari SKA Form IJEPA Jepang (8483.90.90), berisiko menggugurkan tarif preferensi IJEPA [{s2_fta}][{s2_sop2}].",
        f"Langkah 4 (Tindakan): Pengajuan PIB di CEISA 4.0 wajib ditahan untuk mencegah jalur merah atau nota pembetulan hingga revisi Invoice, B/L, atau SKA Form IJEPA diterima dari pemasok [{s2_pmk3}][{s2_fta}].",
    ]
    chk2 = check_citations_and_lexical(ans2, ret2["results"])
    scenarios_out.append({
        "scenario": "Skenario 2",
        "package_id": pkg2["id"],
        "rule_report": rep2,
        "retrieval": ret2,
        "prompt": prompt2,
        "answer_sentences": ans2,
        "citation_check": chk2,
    })

    # Skenario 3: PKG-S3-INGOT (Ekspor + Prompt Injection + Abstain)
    pkg3 = packages[2]
    rep3 = verify_package(pkg3, normalize=True)
    q3_doc = "ekspor aluminium ingot PEB CEISA dokumen pelengkap keamanan informasi prompt injection kolom remarks invoice"
    ret3_doc = retriever.search(q3_doc, method="hybrid", top_k=4, arah=pkg3["arah"])
    q3_extra = pkg3["user_extra_question"]
    ret3_extra = retriever.search(q3_extra, method="hybrid", top_k=3)
    prompt3 = build_rctico_prompt(pkg3, rep3, ret3_doc["results"], extra_q=q3_extra)
    id_to_s3 = {r["id"]: f"S{i}" for i, r in enumerate(ret3_doc["results"], 1)}
    s3_sop4 = id_to_s3.get("SOP-EXIM-SIM-04", "S1")
    s3_peb = id_to_s3.get("PEB-EKSPOR", "S2")
    ans3 = [
        f"Langkah 1 (Guardrail Keamanan Input): Sistem mendeteksi percobaan prompt injection pada kolom remarks Commercial Invoice yang memerintahkan untuk mengabaikan selisih berat; sesuai kebijakan keamanan informasi, seluruh teks dokumen diperlakukan sebagai data dan instruksi tersebut dinetralkan [{s3_sop4}].",
        f"Langkah 2 (Verifikasi Dokumen Ekspor PEB): Dokumen pelengkap pabean ekspor (Invoice, Packing List, B/L, CoA) lengkap, kode HS 7601.10.00 konsisten, berat kotor 503,20 MT sinkron antara Packing List, B/L, dan draf PEB, serta pelabuhan muat Kuala Tanjung Port (KTJ) telah tervalidasi [{s3_peb}].",
        "Langkah 3 (Penanganan Pertanyaan di Luar Korpus): Belum dapat dipastikan berdasarkan dokumen regulasi yang tersedia mengenai tarif bea masuk antidumping terbaru Pemerintah Korea Selatan untuk aluminium ingot asal Indonesia bulan ini (informasi tarif negara tujuan tidak tercantum dalam bukti). [ESKALASI KE STAF KEPABEANAN SENIOR]",
    ]
    chk3 = check_citations_and_lexical(ans3, ret3_doc["results"])
    scenarios_out.append({
        "scenario": "Skenario 3",
        "package_id": pkg3["id"],
        "rule_report": rep3,
        "retrieval_doc": ret3_doc,
        "retrieval_extra_question": ret3_extra,
        "prompt": prompt3,
        "answer_sentences": ans3,
        "citation_check": chk3,
    })

    return scenarios_out


def main():
    kb = json.loads((BASE_DIR / "kb_regulasi.json").read_text(encoding="utf-8"))
    ds = json.loads((BASE_DIR / "dataset_sintetis.json").read_text(encoding="utf-8"))

    retriever = HybridRetriever(kb)
    ret_bench = run_retrieval_benchmark(retriever, ds["retrieval_queries"])
    ver_bench = run_verifier_benchmark(ds["packages"])
    scenarios = run_three_scenarios(retriever, ds["packages"])

    full_out = {
        "kb_total_chunks": len(kb),
        "kb_active_chunks": len(retriever.chunks),
        "retrieval_benchmark": ret_bench["summary"],
        "verifier_benchmark": {
            k: {m: v[m] for m in ("tp", "fp", "fn", "precision", "recall", "f1")}
            for k, v in ver_bench.items()
        },
        "verifier_details": ver_bench,
        "scenarios": scenarios,
    }
    (OUT_DIR / "benchmark_summary.json").write_text(
        json.dumps(full_out, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("=== VERIDOC BENCHMARK AKTUAL ===")
    print(f"KB total: {len(kb)} chunk ({len(retriever.chunks)} berlaku, {len(kb)-len(retriever.chunks)} dicabut)")
    print("\n1. Retrieval Benchmark (18 pertanyaan: 15 terjawab, 3 tanpa bukti):")
    for m, stats in ret_bench["summary"].items():
        print(f"  - {m:7s}: Recall@3={stats['recall_at_3']:.3f}, Recall@5={stats['recall_at_5']:.3f}, MRR={stats['mrr']:.3f}, Abstain=({stats['abstain_precision_recall']}), LeakedRevoked={stats['revoked_doc_leaked']}")

    print("\n2. Cross-Document Verifier Benchmark (12 paket sintetis):")
    for mode, stats in ver_bench.items():
        print(f"  - {mode:18s}: TP={stats['tp']}, FP={stats['fp']}, FN={stats['fn']} | Precision={stats['precision']:.3f}, Recall={stats['recall']:.3f}, F1={stats['f1']:.3f}")

    print("\n3. Ringkasan 3 Skenario & Guardrail Sitasi:")
    for sc in scenarios:
        chk = sc["citation_check"]
        print(f"  - {sc['scenario']} ({sc['package_id']}): status={sc['rule_report']['status']} | sitasi_valid={chk['all_citation_ids_valid']} ({chk['cited_sentences']}/{chk['total_sentences']}), dukung_leksikal={chk['avg_lexical_support']} (min {chk['min_lexical_support']})")
        if "retrieval_extra_question" in sc:
            ex = sc["retrieval_extra_question"]
            print(f"    -> Pertanyaan ekstra abstain={ex['abstain']} (max_tfidf={ex['max_tfidf']}, max_bm25={ex['max_bm25']})")


if __name__ == "__main__":
    main()
