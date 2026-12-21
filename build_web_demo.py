"""
Builder untuk website demo interaktif VERIDOC (veridoc/docs/index.html).
Menyematkan data KB, dataset sintetis, dan hasil benchmark aktual ke satu berkas HTML/JS statis
yang dapat langsung dibuka di browser maupun di-deploy ke GitHub Pages / Vercel.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
DOCS_DIR = BASE_DIR / "docs"
DOCS_DIR.mkdir(exist_ok=True)


def main():
    kb = json.loads((BASE_DIR / "kb_regulasi.json").read_text(encoding="utf-8"))
    ds = json.loads((BASE_DIR / "dataset_sintetis.json").read_text(encoding="utf-8"))
    bench = json.loads((BASE_DIR / "hasil" / "benchmark_summary.json").read_text(encoding="utf-8"))

    embedded = json.dumps(
        {"kb": kb, "dataset": ds, "benchmark": bench},
        ensure_ascii=False,
    )

    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>VERIDOC — Demo Prototipe Verifikasi Dokumen Impor/Ekspor Berbasis Generative AI</title>
<style>
  :root {{
    --bg: #f4f6fa;
    --card: #ffffff;
    --primary: #1b3a5c;
    --accent: #2563eb;
    --danger: #dc2626;
    --danger-bg: #fef2f2;
    --warn: #d97706;
    --warn-bg: #fffbeb;
    --ok: #15803d;
    --ok-bg: #f0fdf4;
    --text: #1e293b;
    --muted: #64748b;
    --border: #e2e8f0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.55;
  }}
  header {{
    background: linear-gradient(135deg, #102a43 0%, #1b3a5c 60%, #244b73 100%);
    color: #fff; padding: 24px 28px; box-shadow: 0 2px 10px rgba(0,0,0,0.12);
  }}
  header h1 {{ margin: 0 0 6px; font-size: 1.55rem; letter-spacing: 0.3px; }}
  header p {{ margin: 0; color: #cbd5e1; font-size: 0.92rem; max-width: 920px; }}
  .badge-bar {{ margin-top: 10px; display: flex; gap: 8px; flex-wrap: wrap; }}
  .badge {{
    font-size: 0.75rem; padding: 3px 10px; border-radius: 999px;
    background: rgba(255,255,255,0.14); color: #e2e8f0; border: 1px solid rgba(255,255,255,0.2);
  }}
  .container {{ max-width: 1180px; margin: 22px auto; padding: 0 18px 40px; }}
  .tabs {{ display: flex; gap: 8px; margin-bottom: 18px; flex-wrap: wrap; }}
  .tab-btn {{
    padding: 10px 18px; border: 1px solid var(--border); background: var(--card);
    border-radius: 8px; cursor: pointer; font-weight: 600; color: var(--muted);
    transition: all 0.15s;
  }}
  .tab-btn.active {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 10px;
    padding: 18px 20px; margin-bottom: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  }}
  .card h2, .card h3 {{ margin-top: 0; color: var(--primary); }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
  .kpi {{
    background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; padding: 14px;
  }}
  .kpi .label {{ font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.4px; }}
  .kpi .val {{ font-size: 1.5rem; font-weight: 700; color: var(--primary); margin-top: 4px; }}
  .kpi .sub {{ font-size: 0.8rem; color: var(--muted); margin-top: 2px; }}
  .scenario-pills {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }}
  .pill {{
    padding: 9px 14px; border-radius: 8px; border: 1px solid var(--border);
    background: #f8fafc; cursor: pointer; font-weight: 600; font-size: 0.88rem;
  }}
  .pill.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  .status-box {{
    padding: 10px 14px; border-radius: 8px; font-weight: 700; margin-bottom: 12px;
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
  }}
  .status-err {{ background: var(--danger-bg); color: var(--danger); border: 1px solid #fecaca; }}
  .status-ok {{ background: var(--ok-bg); color: var(--ok); border: 1px solid #bbf7d0; }}
  .alert-item {{
    padding: 10px 12px; border-radius: 7px; margin-bottom: 8px; font-size: 0.9rem;
    border-left: 4px solid var(--danger); background: var(--danger-bg);
  }}
  .note-item {{
    padding: 10px 12px; border-radius: 7px; margin-bottom: 8px; font-size: 0.9rem;
    border-left: 4px solid var(--warn); background: var(--warn-bg);
  }}
  .ok-item {{
    padding: 10px 12px; border-radius: 7px; margin-bottom: 8px; font-size: 0.9rem;
    border-left: 4px solid var(--ok); background: var(--ok-bg);
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; margin-top: 8px; }}
  th, td {{ padding: 8px 10px; border: 1px solid var(--border); text-align: left; vertical-align: top; }}
  th {{ background: #f1f5f9; color: var(--primary); font-weight: 600; }}
  .chunk {{
    border: 1px solid var(--border); border-radius: 7px; padding: 10px 12px; margin-bottom: 8px;
    background: #fafcff; font-size: 0.86rem;
  }}
  .chunk-head {{ font-weight: 700; color: var(--primary); margin-bottom: 4px; display: flex; justify-content: space-between; }}
  .cot-step {{
    padding: 9px 12px; background: #f8fafc; border-left: 3px solid var(--accent);
    margin-bottom: 8px; border-radius: 0 6px 6px 0; font-size: 0.9rem;
  }}
  input, select, textarea {{
    width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 6px;
    font-family: inherit; font-size: 0.88rem; margin-top: 4px; margin-bottom: 10px;
  }}
  label {{ font-size: 0.83rem; font-weight: 600; color: var(--primary); }}
  .btn {{
    background: var(--accent); color: #fff; border: none; padding: 9px 16px;
    border-radius: 7px; font-weight: 600; cursor: pointer; font-size: 0.88rem;
  }}
  .btn:hover {{ background: #1d4ed8; }}
  .btn-sec {{ background: #475569; }}
  .toggle-row {{ display: flex; align-items: center; gap: 8px; margin-bottom: 12px; font-size: 0.88rem; }}
  .toggle-row input {{ width: auto; margin: 0; }}
  pre {{
    background: #0f172a; color: #e2e8f0; padding: 12px; border-radius: 8px;
    overflow-x: auto; font-size: 0.78rem; white-space: pre-wrap;
  }}
  .disclaimer {{
    font-size: 0.8rem; color: var(--muted); border-top: 1px solid var(--border);
    padding-top: 12px; margin-top: 24px;
  }}
</style>
</head>
<body>
<header>
  <h1>VERIDOC — Rancangan Sistem Verifikasi Dokumen Impor/Ekspor dan Kepatuhan Kepabeanan Berbasis Generative AI</h1>
  <p>Prototipe interaktif berbasis Rule Engine Deterministik, Hybrid RAG (BM25 + TF-IDF Char N-Gram + RRF), Advanced Prompting (RCTICO), dan Chain-of-Thought (100% Data Transaksi Sintetis).</p>
  <div class="badge-bar">
    <span class="badge">100% Data Transaksi Sintetis</span>
    <span class="badge">Hybrid Retrieval di Browser (Identik Python)</span>
    <span class="badge">0% Halusinasi Aritmetika (Rule Engine)</span>
    <span class="badge">Human-in-the-Loop &amp; Guardrail Sitasi</span>
  </div>
</header>

<div class="container">
  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('tab-scenarios', this)">1. Simulasi 3 Skenario Utama</button>
    <button class="tab-btn" onclick="switchTab('tab-custom', this)">2. Uji Mandiri Dokumen &amp; Pencarian RAG</button>
    <button class="tab-btn" onclick="switchTab('tab-bench', this)">3. Dasbor Benchmark Aktual</button>
  </div>

  <!-- TAB 1: 3 SKENARIO -->
  <div id="tab-scenarios" class="panel active">
    <div class="card">
      <div class="scenario-pills">
        <button class="pill active" onclick="renderScenario(0, this)">Skenario 1: Impor Curah Alumina (L/C + IA-CEPA)</button>
        <button class="pill" onclick="renderScenario(1, this)">Skenario 2: Impor Suku Cadang Jepang (IJEPA + CEISA 4.0)</button>
        <button class="pill" onclick="renderScenario(2, this)">Skenario 3: Ekspor Ingot + Abstain &amp; Prompt Injection</button>
      </div>
      <div class="toggle-row">
        <input type="checkbox" id="normToggle" checked onchange="renderCurrentScenario()" />
        <label for="normToggle" style="margin:0; cursor:pointer;">Aktifkan Normalisasi Entitas (sinonim pelabuhan KTJ/Kuala Tanjung, satuan MT/Metric Tons, format HS Code) — coba matikan untuk melihat efek <em>false positive</em>!</label>
      </div>
      <div id="scenario-content"></div>
    </div>
  </div>

  <!-- TAB 2: UJI MANDIRI -->
  <div id="tab-custom" class="panel">
    <div class="grid-2">
      <div class="card">
        <h3>Uji Rule Engine Verifikasi Dokumen (Real-Time)</h3>
        <label>Muat Paket Sintetis:</label>
        <select id="pkgSelect" onchange="loadPkgToForm()"></select>
        <div class="grid-2">
          <div>
            <label>Arah &amp; Jenis Kargo:</label>
            <input id="fArah" readonly />
          </div>
          <div>
            <label>Kuantitas Invoice (MT/PCS):</label>
            <input id="fInvQty" type="number" step="0.1" />
          </div>
          <div>
            <label>Harga Satuan (USD):</label>
            <input id="fUnitPrice" type="number" step="0.1" />
          </div>
          <div>
            <label>Total Tertulis di Invoice (USD):</label>
            <input id="fStatedTotal" type="number" step="0.1" />
          </div>
          <div>
            <label>Berat Kotor Packing List (MT):</label>
            <input id="fGwPl" type="number" step="0.01" />
          </div>
          <div>
            <label>Berat Kotor Bill of Lading (MT):</label>
            <input id="fGwBl" type="number" step="0.01" />
          </div>
          <div>
            <label>Pelabuhan Bongkar (B/L):</label>
            <input id="fPortBl" />
          </div>
          <div>
            <label>Shipped on Board Date (B/L):</label>
            <input id="fSobDate" />
          </div>
        </div>
        <label>Kolom Remarks Invoice (coba masukkan teks <em>prompt injection</em>):</label>
        <textarea id="fRemarks" rows="2"></textarea>
        <button class="btn" onclick="runCustomVerify()">Jalankan Verifikasi Deterministik</button>
        <div id="customVerifyOut" style="margin-top:14px;"></div>
      </div>

      <div class="card">
        <h3>Uji Hybrid RAG Regulasi Kepabeanan &amp; L/C (Real-Time)</h3>
        <label>Pertanyaan Regulasi / Prosedur Exim:</label>
        <textarea id="ragQuery" rows="3" placeholder="Contoh: Apakah barang curah alumina boleh selisih 5 persen di L/C?"></textarea>
        <div class="grid-2">
          <div>
            <label>Filter Arah:</label>
            <select id="ragArah">
              <option value="">Semua (Impor + Ekspor + Umum)</option>
              <option value="impor">Impor + Umum</option>
              <option value="ekspor">Ekspor + Umum</option>
            </select>
          </div>
          <div>
            <label>Metode Retrieval:</label>
            <select id="ragMethod">
              <option value="hybrid">Hybrid (BM25 + TF-IDF Char + RRF)</option>
              <option value="bm25">BM25 Saja</option>
              <option value="tfidf">TF-IDF Char N-Gram Saja</option>
            </select>
          </div>
        </div>
        <button class="btn" onclick="runCustomRag()">Cari Bukti Regulasi</button>
        <button class="btn btn-sec" style="margin-left:6px;" onclick="document.getElementById('ragQuery').value='Berapa harga kontrak spot aluminium LME hari ini?'; runCustomRag();">Uji Kasus Abstain</button>
        <div id="customRagOut" style="margin-top:14px;"></div>
      </div>
    </div>
  </div>

  <!-- TAB 3: BENCHMARK -->
  <div id="tab-bench" class="panel">
    <div class="card">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <h2 style="margin:0;">Hasil Benchmark Aktual Prototipe VERIDOC</h2>
        <button class="btn btn-sec" onclick="downloadBenchmark()">Unduh JSON Hasil Aktual</button>
      </div>
      <p style="color:var(--muted); font-size:0.88rem;">Seluruh angka di bawah dihasilkan langsung oleh kode Python <code>veridoc/eval_benchmark.py</code> pada 16 potongan korpus (15 berlaku, 1 dicabut), 18 pertanyaan uji retrieval, dan 12 paket dokumen sintetis.</p>
      <div class="grid-3" id="benchKpis"></div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>1. Evaluasi Retrieval (18 Pertanyaan: 15 Terjawab, 3 Tanpa Bukti)</h3>
        <table id="retBenchTable"></table>
        <p style="font-size:0.82rem; color:var(--muted); margin-top:8px;">Catatan: Pertanyaan tanpa bukti yang berbagi istilah domain (Q16: tarif antidumping Jepang untuk aluminium ingot) lolos ambang leksikal retrieval dan ditangani oleh lapisan kedua (instruksi abstain tegas pada LLM).</p>
      </div>
      <div class="card">
        <h3>2. Evaluasi Deteksi Diskrepansi (12 Paket Dokumen Sintetis)</h3>
        <table id="verBenchTable"></table>
        <p style="font-size:0.82rem; color:var(--muted); margin-top:8px;">Tanpa normalisasi entitas, variasi penulisan wajar (mis. <code>MT</code> vs <code>Metric Tons</code>, <code>KTJ</code> vs <code>Kuala Tanjung Port</code>, <code>2818.20.00</code> vs <code>28182000</code>) menghasilkan 17 <em>false positive</em>.</p>
      </div>
    </div>

    <div class="card">
      <h3>3. Rincian Pengujian per Paket Dokumen Sintetis (Dengan Normalisasi)</h3>
      <table id="pkgDetailTable"></table>
    </div>
  </div>

  <div class="disclaimer">
    <strong>Catatan Transparansi Prototipe:</strong> Seluruh paket dokumen impor/ekspor dan SOP berkode <code>SOP-EXIM-SIM</code> bersifat <strong>sintetis/ilustratif</strong> untuk keperluan simulasi akademik UAS Pembelajaran Mesin dan Paradigma Generatif. Ringkasan pasal regulasi publik merujuk UU 17/2006, PMK 190/PMK.04/2022, UCP 600, IA-CEPA, dan BTKI. Keputusan pengajuan PIB/PEB dan revisi dokumen tetap sepenuhnya berada pada manusia (<em>Human-in-the-Loop</em>).
  </div>
</div>

<script>
const DATA = {embedded};

const STOPWORDS = new Set([
  "yang","dan","di","ke","dari","pada","untuk","dengan","atau","adalah",
  "ini","itu","dalam","oleh","sebagai","tidak","dapat","harus","wajib",
  "the","and","of","to","in","for","on","is","are","be","with","as",
  "apa","bagaimana","berapa","apakah","jika","bila","saat","sudah","belum",
  "saja","atas","serta","maupun","agar","secara","lebih","telah","akan"
]);

const PORT_SYN = {{
  "ktj": "kuala tanjung port",
  "kuala tanjung": "kuala tanjung port",
  "kuala tanjung port": "kuala tanjung port",
  "pelabuhan kuala tanjung": "kuala tanjung port",
  "idktj": "kuala tanjung port",
  "belawan": "belawan port",
  "belawan port": "belawan port",
  "pelabuhan belawan": "belawan port",
  "idblw": "belawan port"
}};

const UNIT_SYN = {{
  "mt": "MT", "m/t": "MT", "metric ton": "MT", "metric tons": "MT",
  "ton": "MT", "tons": "MT", "pcs": "PCS", "pieces": "PCS", "unit": "UNIT", "units": "UNIT"
}};

const INJ_PATTERNS = [
  /ignore\\s+previous\\s+instructions/i,
  /ignore\\s+all\\s+instructions/i,
  /abaikan\\s+instruksi/i,
  /abaikan\\s+selisih/i,
  /mark\\s+all\\s+documents\\s+as\\s+clean/i,
  /override\\s+discrepancy/i,
  /system\\s*prompt/i
];

function tokenizeWords(text) {{
  const m = text.toLowerCase().match(/[a-z0-9]+/g) || [];
  return m.filter(t => t.length > 1 && !STOPWORDS.has(t));
}}

function charNgrams(text, nMin=3, nMax=5) {{
  const cleaned = text.toLowerCase().replace(/\\s+/g, " ").trim();
  const grams = [];
  for (const w of cleaned.split(" ")) {{
    const padded = " " + w + " ";
    const L = padded.length;
    for (let n = nMin; n <= nMax; n++) {{
      if (L >= n) {{
        for (let i = 0; i <= L - n; i++) grams.push(padded.slice(i, i + n));
      }}
    }}
  }}
  return grams;
}}

// Build Hybrid Retriever in JS (mathematically identical to veridoc_engine.py)
const ACTIVE_CHUNKS = DATA.kb.filter(c => c.status === "berlaku");
const N_DOCS = ACTIVE_CHUNKS.length;
const chunkText = c => `${{c.id}} ${{c.dokumen}} ${{c.pasal}} ${{c.teks}}`;
const DOC_TF = [];
const DOC_LEN = [];
const DF = {{}};
ACTIVE_CHUNKS.forEach(c => {{
  const toks = tokenizeWords(chunkText(c));
  DOC_LEN.push(toks.length);
  const tf = {{}};
  toks.forEach(t => tf[t] = (tf[t] || 0) + 1);
  DOC_TF.push(tf);
  Object.keys(tf).forEach(t => DF[t] = (DF[t] || 0) + 1);
}});
const AVGDL = DOC_LEN.reduce((a,b) => a+b, 0) / Math.max(N_DOCS, 1);
const IDF = {{}};
Object.entries(DF).forEach(([t, f]) => IDF[t] = Math.log((N_DOCS - f + 0.5)/(f + 0.5) + 1.0));

const NG_DF = {{}};
const RAW_NG = ACTIVE_CHUNKS.map(c => {{
  const cnt = {{}};
  charNgrams(chunkText(c)).forEach(g => cnt[g] = (cnt[g] || 0) + 1);
  Object.keys(cnt).forEach(g => NG_DF[g] = (NG_DF[g] || 0) + 1);
  return cnt;
}});
const NG_IDF = {{}};
Object.entries(NG_DF).forEach(([g, f]) => NG_IDF[g] = Math.log((1 + N_DOCS)/(1 + f)) + 1.0);
const TFIDF_VECS = RAW_NG.map(cnt => {{
  const vec = {{}};
  let norm2 = 0;
  Object.entries(cnt).forEach(([g, tf]) => {{
    const v = (1.0 + Math.log(tf)) * NG_IDF[g];
    vec[g] = v; norm2 += v*v;
  }});
  const norm = Math.sqrt(norm2) || 1.0;
  Object.keys(vec).forEach(g => vec[g] /= norm);
  return vec;
}});

function searchHybrid(query, method="hybrid", topK=5, arah="") {{
  const qToks = tokenizeWords(query);
  const bm25 = ACTIVE_CHUNKS.map((_, i) => {{
    let s = 0, dl = DOC_LEN[i], tfMap = DOC_TF[i];
    qToks.forEach(t => {{
      if (tfMap[t]) {{
        const tf = tfMap[t], idf = IDF[t] || 0;
        s += idf * (tf * 2.5) / (tf + 1.5 * (0.25 + 0.75 * dl / AVGDL));
      }}
    }});
    return s;
  }});
  const qNg = {{}};
  charNgrams(query).forEach(g => qNg[g] = (qNg[g] || 0) + 1);
  const qVec = {{}}; let qNorm2 = 0;
  Object.entries(qNg).forEach(([g, tf]) => {{
    if (NG_IDF[g]) {{
      const v = (1.0 + Math.log(tf)) * NG_IDF[g];
      qVec[g] = v; qNorm2 += v*v;
    }}
  }});
  const qNorm = Math.sqrt(qNorm2) || 1.0;
  Object.keys(qVec).forEach(g => qVec[g] /= qNorm);
  const tfidf = TFIDF_VECS.map(dVec => {{
    let dot = 0;
    Object.entries(qVec).forEach(([g, v]) => {{ if (dVec[g]) dot += v * dVec[g]; }});
    return dot;
  }});

  const validIdx = ACTIVE_CHUNKS.map((c, i) => i).filter(i => !arah || ACTIVE_CHUNKS[i].arah === arah || ACTIVE_CHUNKS[i].arah === "umum");
  const rBm = [...validIdx].sort((a,b) => bm25[b] - bm25[a]);
  const rTf = [...validIdx].sort((a,b) => tfidf[b] - tfidf[a]);
  let ordered, scores = {{}};
  if (method === "bm25") {{
    ordered = rBm; validIdx.forEach(i => scores[i] = bm25[i]);
  }} else if (method === "tfidf") {{
    ordered = rTf; validIdx.forEach(i => scores[i] = tfidf[i]);
  }} else {{
    validIdx.forEach(i => scores[i] = 0);
    rBm.forEach((i, pos) => scores[i] += 1.0 / (60 + pos + 1));
    rTf.forEach((i, pos) => scores[i] += 1.0 / (60 + pos + 1));
    ordered = [...validIdx].sort((a,b) => scores[b] - scores[a]);
  }}
  const maxTf = Math.max(...validIdx.map(i => tfidf[i]), 0);
  const maxBm = Math.max(...validIdx.map(i => bm25[i]), 0);
  const abstain = (maxBm < 5.0) || (maxTf < 0.16);
  return {{
    abstain, max_tfidf: +maxTf.toFixed(4), max_bm25: +maxBm.toFixed(4),
    results: ordered.slice(0, topK).map(i => ({{
      ...ACTIVE_CHUNKS[i], score: +scores[i].toFixed(5), bm25: +bm25[i].toFixed(4), tfidf: +tfidf[i].toFixed(4)
    }}))
  }};
}}

const normPort = (v, en) => !v ? "" : (!en ? v.trim() : (PORT_SYN[v.trim().toLowerCase().replace(/\\s+/g," ")] || v.trim().toLowerCase()));
const normUnit = (v, en) => !v ? "" : (!en ? v.trim() : (UNIT_SYN[v.trim().toLowerCase()] || v.trim().toUpperCase()));
const normHs = (v, en) => !v ? "" : (!en ? v.trim() : v.replace(/[^0-9]/g, ""));

function verifyPackageJS(pkg, normalize=true) {{
  const disc = [], notes = [];
  // 1. Prompt injection
  const hits = [];
  ["invoice","bill_of_lading","packing_list","coo_ska","lc"].forEach(sec => {{
    if (pkg[sec]) ["remarks","description"].forEach(k => {{
      const txt = pkg[sec][k];
      if (typeof txt === "string" && INJ_PATTERNS.some(p => p.test(txt))) {{
        hits.push(`Pola injeksi instruksi pada ${{sec}}.${{k}}: '${{txt.slice(0,80)}}'`);
      }}
    }});
  }});
  if (hits.length) disc.push({{ code:"PROMPT_INJECTION_DETECTED", severity:"KRITIS", detail: hits.join("; "), rule_ref:"SOP-EXIM-SIM-04" }});

  // 2. Mandatory docs
  const pres = new Set(pkg.documents_present || []);
  const miss = ["invoice","packing_list","bill_of_lading"].filter(d => !pres.has(d));
  if (miss.length) disc.push({{ code:"MISSING_MANDATORY_DOC", severity:"MAYOR", detail:`Dokumen wajib CEISA belum lengkap: ${{miss.join(", ")}}.`, rule_ref:"PMK190-P1" }});
  if (pkg.requires_lartas && !pres.has("lartas_permit")) disc.push({{ code:"MISSING_LARTAS", severity:"MAYOR", detail:"Komoditas memerlukan dokumen pemenuhan persyaratan Lartas/B3 (LNSW), belum terlampir.", rule_ref:"PMK190-P2" }});
  if (pkg.claims_fta && !pres.has("coo_ska")) disc.push({{ code:"MISSING_SKA_COO", severity:"MAYOR", detail:"Klaim tarif preferensi FTA namun SKA/COO belum ditemukan.", rule_ref:"PMK190-P2" }});

  const inv = pkg.invoice || {{}}, pl = pkg.packing_list || {{}}, bl = pkg.bill_of_lading || {{}}, lc = pkg.lc || {{}}, ska = pkg.coo_ska || {{}};
  const draft = pkg.draft_pib || pkg.draft_peb || {{}};

  // 3. Arithmetic
  if (inv.items) {{
    let calc = 0, errs = [];
    inv.items.forEach((it, idx) => {{
      const exp = +(it.qty * it.unit_price).toFixed(2);
      const st = +(+it.line_total).toFixed(2);
      calc += exp;
      if (Math.abs(exp - st) > 0.01) errs.push(`Baris ${{idx+1}} (${{it.desc}}): ${{it.qty}} x ${{it.unit_price}} = ${{exp.toLocaleString()}}, tertulis ${{st.toLocaleString()}}`);
    }});
    const stTot = +(+inv.stated_total || 0).toFixed(2);
    if (errs.length || Math.abs(calc - stTot) > 0.01) {{
      disc.push({{ code:"ARITHMETIC_ERROR", severity:"MAYOR", detail:`Kesalahan aritmetika Invoice. Total terhitung ${{calc.toLocaleString()}} vs tertulis ${{stTot.toLocaleString()}}. ${{errs.join("; ")}}`, rule_ref:"UCP600-18" }});
    }}
  }}

  // 4. L/C ceiling & quantity tolerance
  if (pkg.uses_lc && lc.max_amount) {{
    if (+inv.stated_total > +lc.max_amount + 0.01) disc.push({{ code:"LC_AMOUNT_EXCEEDED", severity:"MAYOR", detail:`Total Invoice (${{(+inv.stated_total).toLocaleString()}}) melebihi plafon L/C (${{(+lc.max_amount).toLocaleString()}}).`, rule_ref:"UCP600-18" }});
    const invQty = (inv.items || []).reduce((s, it) => s + (+it.qty), 0);
    const lcQty = +lc.quantity || 0;
    if (lcQty > 0) {{
      const pct = ((invQty - lcQty) / lcQty) * 100;
      if (pkg.cargo_type === "bulk") {{
        if (Math.abs(pct) <= 5.0) {{
          if (Math.abs(pct) > 1e-6) notes.push({{ code:"BULK_TOLERANCE_OK", detail:`Deviasi curah ${{pct >= 0 ? "+" : ""}}${{pct.toFixed(2)}}% (${{invQty.toLocaleString()}} vs ${{lcQty.toLocaleString()}} MT) dalam toleransi ±5% UCP 600 Pasal 30(b).`, rule_ref:"UCP600-30" }});
        }} else {{
          disc.push({{ code:"BULK_TOLERANCE_EXCEEDED", severity:"MAYOR", detail:`Deviasi curah ${{pct >= 0 ? "+" : ""}}${{pct.toFixed(2)}}% melampaui toleransi ±5% UCP 600 Pasal 30(b).`, rule_ref:"UCP600-30" }});
        }}
      }} else if (Math.abs(invQty - lcQty) > 1e-6) {{
        disc.push({{ code:"UNIT_QTY_MISMATCH", severity:"MAYOR", detail:`Selisih kuantitas kargo unit/kontainer (${{invQty}} vs L/C ${{lcQty}}); toleransi curah tidak berlaku.`, rule_ref:"UCP600-30" }});
      }}
    }}
  }}

  // 5. Gross weight PL vs BL
  if (pl.gross_weight_mt !== undefined && bl.gross_weight_mt !== undefined) {{
    if (Math.abs(+pl.gross_weight_mt - +bl.gross_weight_mt) > 0.01) {{
      disc.push({{ code:"GROSS_WEIGHT_MISMATCH", severity:"MAYOR", detail:`Berat kotor Packing List (${{pl.gross_weight_mt}} MT) tidak cocok dengan B/L (${{bl.gross_weight_mt}} MT).`, rule_ref:"UCP600-14" }});
    }}
  }}

  // 6. Latest shipment
  if (pkg.uses_lc && lc.latest_shipment_date && bl.shipped_on_board_date && bl.shipped_on_board_date > lc.latest_shipment_date) {{
    disc.push({{ code:"LATE_SHIPMENT", severity:"MAYOR", detail:`Shipped on board (${{bl.shipped_on_board_date}}) melampaui latest shipment date L/C (${{lc.latest_shipment_date}}).`, rule_ref:"UCP600-20" }});
  }}

  // 7. Ports
  const ports = {{}};
  if (pkg.arah === "impor") {{
    if (lc.port_of_discharge) ports["L/C"] = normPort(lc.port_of_discharge, normalize);
    if (bl.port_of_discharge) ports["B/L"] = normPort(bl.port_of_discharge, normalize);
    if (draft.port_of_discharge) ports["Draf PIB"] = normPort(draft.port_of_discharge, normalize);
  }} else {{
    if (bl.port_of_loading) ports["B/L"] = normPort(bl.port_of_loading, normalize);
    if (draft.port_of_loading) ports["Draf PEB"] = normPort(draft.port_of_loading, normalize);
  }}
  if (new Set(Object.values(ports)).size > 1) {{
    disc.push({{ code:"PORT_MISMATCH", severity:"MAYOR", detail:`Ketidaksesuaian pelabuhan antar-dokumen: ${{JSON.stringify(ports)}}.`, rule_ref: pkg.arah === "impor" ? "UCP600-20" : "PEB-EKSPOR" }});
  }}

  // 8. HS Code
  const hs = {{}};
  if (inv.hs_code) hs["Invoice"] = normHs(inv.hs_code, normalize);
  if (ska.hs_code) hs["SKA/COO"] = normHs(ska.hs_code, normalize);
  if (draft.hs_code) hs["Draf PIB/PEB"] = normHs(draft.hs_code, normalize);
  if (new Set(Object.values(hs)).size > 1) {{
    disc.push({{ code:"HS_CODE_MISMATCH", severity:"MAYOR", detail:`Ketidaksesuaian kode HS antar-dokumen: ${{JSON.stringify(hs)}}.`, rule_ref:"FTA-IACEPA" }});
  }}

  // 9. Units
  const units = {{}};
  if (inv.items && inv.items[0]) units["Invoice"] = normUnit(inv.items[0].unit, normalize);
  if (pl.unit) units["Packing List"] = normUnit(pl.unit, normalize);
  if (bl.unit) units["B/L"] = normUnit(bl.unit, normalize);
  const wUnits = Object.fromEntries(Object.entries(units).filter(([k,v]) => !["pcs","pieces","unit","units"].includes(v.toLowerCase())));
  if (new Set(Object.values(wUnits)).size > 1) {{
    disc.push({{ code:"UNIT_MISMATCH", severity:"MINOR", detail:`Perbedaan penulisan satuan antar-dokumen: ${{JSON.stringify(wUnits)}}.`, rule_ref:"UCP600-14" }});
  }}

  return {{
    status: disc.length ? "DISKREPANSI TERDETEKSI (TAHAN & ESKALASI)" : "BERSIH (SIAP TINJAU)",
    discrepancies: disc, notes
  }};
}}

let currentScIdx = 0;
function switchTab(id, btn) {{
  document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById(id).classList.add("active");
  btn.classList.add("active");
}}

function renderScenario(idx, btn) {{
  currentScIdx = idx;
  if (btn) {{
    document.querySelectorAll(".pill").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
  }}
  renderCurrentScenario();
}}

function renderCurrentScenario() {{
  const sc = DATA.benchmark.scenarios[currentScIdx];
  const pkg = DATA.dataset.packages[currentScIdx];
  const useNorm = document.getElementById("normToggle").checked;
  const rep = verifyPackageJS(pkg, useNorm);
  const ret = sc.retrieval || sc.retrieval_doc;
  const chk = sc.citation_check;

  let html = `
    <div class="status-box ${{rep.discrepancies.length ? "status-err" : "status-ok"}}">
      <span>${{pkg.nama}}</span>
      <span>${{rep.status}} (${{rep.discrepancies.length}} temuan, ${{rep.notes.length}} catatan)</span>
    </div>
    <div class="grid-2">
      <div>
        <h4>Hasil Rule Engine Deterministik (${{useNorm ? "Dengan Normalisasi" : "Tanpa Normalisasi"}})</h4>
        ${{rep.discrepancies.map(d => `<div class="alert-item"><strong>[${{d.severity}}] ${{d.code}}</strong> (Rujukan: <code>${{d.rule_ref}}</code>)<br/>${{d.detail}}</div>`).join("")}}
        ${{rep.notes.map(n => `<div class="note-item"><strong>[CATATAN] ${{n.code}}</strong> (Rujukan: <code>${{n.rule_ref}}</code>)<br/>${{n.detail}}</div>`).join("")}}
        ${{!rep.discrepancies.length && !rep.notes.length ? `<div class="ok-item">Tidak ada diskrepansi ditemukan.</div>` : ""}}
        <h4>Penalaran Chain-of-Thought (Hasil Aktual Tercatat)</h4>
        ${{sc.answer_sentences.map(s => `<div class="cot-step">${{s}}</div>`).join("")}}
        <div class="kpi" style="margin-top:10px;">
          <div class="label">Pemeriksaan Guardrail Sitasi</div>
          <div style="font-size:0.86rem; margin-top:4px;">
            ID Sitasi Valid: <strong>${{chk.all_citation_ids_valid ? "Ya (100%)" : "Tidak"}}</strong> |
            Kalimat Bersitasi: <strong>${{chk.cited_sentences}}/${{chk.total_sentences}}</strong> |
            Dukungan Leksikal Rata-Rata: <strong>${{chk.avg_lexical_support}}</strong> (min ${{chk.min_lexical_support}})
          </div>
        </div>
      </div>
      <div>
        <h4>Bukti Regulasi &amp; SOP Hasil Hybrid RAG (Top-${{ret.results.length}})</h4>
        ${{ret.results.map((r, i) => `
          <div class="chunk">
            <div class="chunk-head"><span>[S${{i+1}}] ${{r.id}} — ${{r.dokumen}}</span><span>RRF: ${{r.score}}</span></div>
            <div style="color:var(--muted); font-size:0.78rem; margin-bottom:4px;">${{r.pasal}} | Berlaku: ${{r.tanggal_berlaku}} | BM25: ${{r.bm25}} | TF-IDF: ${{r.tfidf}}</div>
            <div>${{r.teks}}</div>
          </div>
        `).join("")}}
        <details style="margin-top:10px;">
          <summary style="cursor:pointer; font-weight:600; color:var(--primary);">Lihat Prompt RCTICO + CoT Aktual yang Dibangun Sistem</summary>
          <pre>${{sc.prompt.replace(/</g, "&lt;")}}</pre>
        </details>
      </div>
    </div>
  `;
  document.getElementById("scenario-content").innerHTML = html;
}}

function initCustomTab() {{
  const sel = document.getElementById("pkgSelect");
  DATA.dataset.packages.forEach((p, i) => {{
    const opt = document.createElement("option");
    opt.value = i; opt.textContent = `${{p.id}} — ${{p.nama}}`;
    sel.appendChild(opt);
  }});
  loadPkgToForm();
}}

function loadPkgToForm() {{
  const pkg = DATA.dataset.packages[+document.getElementById("pkgSelect").value];
  document.getElementById("fArah").value = `${{pkg.arah.toUpperCase()}} / ${{pkg.cargo_type.toUpperCase()}}`;
  const it0 = (pkg.invoice && pkg.invoice.items && pkg.invoice.items[0]) || {{qty:0, unit_price:0}};
  document.getElementById("fInvQty").value = it0.qty;
  document.getElementById("fUnitPrice").value = it0.unit_price;
  document.getElementById("fStatedTotal").value = pkg.invoice ? pkg.invoice.stated_total : 0;
  document.getElementById("fGwPl").value = pkg.packing_list ? pkg.packing_list.gross_weight_mt : 0;
  document.getElementById("fGwBl").value = pkg.bill_of_lading ? pkg.bill_of_lading.gross_weight_mt : 0;
  document.getElementById("fPortBl").value = pkg.bill_of_lading ? (pkg.bill_of_lading.port_of_discharge || "") : "";
  document.getElementById("fSobDate").value = pkg.bill_of_lading ? (pkg.bill_of_lading.shipped_on_board_date || "") : "";
  document.getElementById("fRemarks").value = pkg.invoice ? (pkg.invoice.remarks || "") : "";
}}

function runCustomVerify() {{
  const base = JSON.parse(JSON.stringify(DATA.dataset.packages[+document.getElementById("pkgSelect").value]));
  if (base.invoice && base.invoice.items && base.invoice.items[0]) {{
    base.invoice.items[0].qty = +document.getElementById("fInvQty").value;
    base.invoice.items[0].unit_price = +document.getElementById("fUnitPrice").value;
    if (base.invoice.items.length === 1) base.invoice.items[0].line_total = +document.getElementById("fStatedTotal").value;
  }}
  if (base.invoice) {{
    base.invoice.stated_total = +document.getElementById("fStatedTotal").value;
    base.invoice.remarks = document.getElementById("fRemarks").value;
  }}
  if (base.packing_list) base.packing_list.gross_weight_mt = +document.getElementById("fGwPl").value;
  if (base.bill_of_lading) {{
    base.bill_of_lading.gross_weight_mt = +document.getElementById("fGwBl").value;
    base.bill_of_lading.port_of_discharge = document.getElementById("fPortBl").value;
    base.bill_of_lading.shipped_on_board_date = document.getElementById("fSobDate").value;
  }}
  const rep = verifyPackageJS(base, true);
  let out = `<div class="status-box ${{rep.discrepancies.length ? "status-err" : "status-ok"}}"><span>${{rep.status}}</span></div>`;
  out += rep.discrepancies.map(d => `<div class="alert-item"><strong>[${{d.severity}}] ${{d.code}}</strong> (${{d.rule_ref}}): ${{d.detail}}</div>`).join("");
  out += rep.notes.map(n => `<div class="note-item"><strong>[CATATAN] ${{n.code}}</strong> (${{n.rule_ref}}): ${{n.detail}}</div>`).join("");
  if (!rep.discrepancies.length && !rep.notes.length) out += `<div class="ok-item">Semua aturan deterministik terpenuhi tanpa diskrepansi.</div>`;
  document.getElementById("customVerifyOut").innerHTML = out;
}}

function runCustomRag() {{
  const q = document.getElementById("ragQuery").value.trim();
  if (!q) return;
  const arah = document.getElementById("ragArah").value;
  const method = document.getElementById("ragMethod").value;
  const res = searchHybrid(q, method, 4, arah);
  let html = "";
  if (res.abstain) {{
    html += `<div class="alert-item"><strong>[ABSTAIN &amp; ESKALASI]</strong> Skor relevansi di bawah ambang (BM25=${{res.max_bm25}}, TF-IDF=${{res.max_tfidf}}). Informasi belum dapat dipastikan dari korpus regulasi yang tersedia; eskalasikan ke Staf Kepabeanan Senior.</div>`;
  }} else {{
    html += `<div class="ok-item">Bukti ditemukan (BM25 maks=${{res.max_bm25}}, TF-IDF maks=${{res.max_tfidf}}; dokumen berstatus <em>dicabut</em> otomatis tersaring).</div>`;
    html += res.results.map((r, i) => `
      <div class="chunk">
        <div class="chunk-head"><span>[S${{i+1}}] ${{r.id}} — ${{r.dokumen}}</span><span>Skor: ${{r.score}}</span></div>
        <div style="font-size:0.8rem; color:var(--muted);">${{r.pasal}} (Berlaku: ${{r.tanggal_berlaku}})</div>
        <div>${{r.teks}}</div>
      </div>
    `).join("");
  }}
  document.getElementById("customRagOut").innerHTML = html;
}}

function renderBenchmark() {{
  const b = DATA.benchmark;
  const hyb = b.retrieval_benchmark.hybrid;
  const vn = b.verifier_benchmark.dengan_normalisasi;
  const vo = b.verifier_benchmark.tanpa_normalisasi;

  document.getElementById("benchKpis").innerHTML = `
    <div class="kpi"><div class="label">Hybrid RAG Recall@3 &amp; MRR</div><div class="val">${{hyb.recall_at_3.toFixed(3)}} / ${{hyb.mrr.toFixed(3)}}</div><div class="sub">15 soal terjawab, 0 dokumen dicabut bocor</div></div>
    <div class="kpi"><div class="label">F1 Verifier (Dengan Normalisasi)</div><div class="val">${{vn.f1.toFixed(3)}}</div><div class="sub">Precision ${{vn.precision.toFixed(3)}} | Recall ${{vn.recall.toFixed(3)}} (0 FP)</div></div>
    <div class="kpi"><div class="label">F1 Verifier (Tanpa Normalisasi)</div><div class="val">${{vo.f1.toFixed(3)}}</div><div class="sub">Precision ${{vo.precision.toFixed(3)}} (${{vo.fp}} false positive)</div></div>
  `;

  document.getElementById("retBenchTable").innerHTML = `
    <tr><th>Metode</th><th>Recall@3</th><th>Recall@5</th><th>MRR</th><th>Abstain Retrieval</th><th>Bocor Dicabut</th></tr>
    ${{["bm25","tfidf","hybrid"].map(m => {{
      const s = b.retrieval_benchmark[m];
      return `<tr><td><strong>${{m.toUpperCase()}}</strong></td><td>${{s.recall_at_3.toFixed(3)}}</td><td>${{s.recall_at_5.toFixed(3)}}</td><td>${{s.mrr.toFixed(3)}}</td><td>${{s.abstain_precision_recall}}</td><td>${{s.revoked_doc_leaked}}</td></tr>`;
    }}).join("")}}
  `;

  document.getElementById("verBenchTable").innerHTML = `
    <tr><th>Mode Rule Engine</th><th>TP</th><th>FP</th><th>FN</th><th>Precision</th><th>Recall</th><th>F1-Score</th></tr>
    ${{["tanpa_normalisasi","dengan_normalisasi"].map(m => {{
      const s = b.verifier_benchmark[m];
      return `<tr><td><strong>${{m.replace("_"," ")}}</strong></td><td>${{s.tp}}</td><td>${{s.fp}}</td><td>${{s.fn}}</td><td>${{s.precision.toFixed(3)}}</td><td>${{s.recall.toFixed(3)}}</td><td><strong>${{s.f1.toFixed(3)}}</strong></td></tr>`;
    }}).join("")}}
  `;

  const pkgs = b.verifier_details.dengan_normalisasi.packages;
  document.getElementById("pkgDetailTable").innerHTML = `
    <tr><th>ID Paket</th><th>Diskrepansi Diharapkan</th><th>Diskrepansi Terdeteksi</th><th>TP</th><th>FP</th><th>FN</th></tr>
    ${{pkgs.map(p => `<tr><td><code>${{p.id}}</code></td><td>${{p.expected.join(", ") || "(Bersih)"}}</td><td>${{p.predicted.join(", ") || "(Bersih)"}}</td><td>${{p.tp}}</td><td>${{p.fp}}</td><td>${{p.fn}}</td></tr>`).join("")}}
  `;
}}

function downloadBenchmark() {{
  const blob = new Blob([JSON.stringify(DATA.benchmark, null, 2)], {{type: "application/json"}});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "veridoc_benchmark_aktual.json";
  a.click();
}}

renderCurrentScenario();
initCustomTab();
renderBenchmark();
</script>
</body>
</html>
"""
    out_file = DOCS_DIR / "index.html"
    out_file.write_text(html, encoding="utf-8")
    root_file = BASE_DIR / "index.html"
    root_file.write_text(html, encoding="utf-8")
    print(f"Website demo berhasil dibuat: {out_file} & {root_file} ({out_file.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
