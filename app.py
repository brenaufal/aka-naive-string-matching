# Naive String Matching: Iteratif vs Rekursif
# Tugas Besar Analisis Kompleksitas Algoritma 2026/2027
#
# Jalankan dari folder ini:  python -m streamlit run app.py
# Letakkan indonesian-news-title.csv di folder yang sama dengan app.py
# (atau unggah lewat sidebar).

import html
import io
import os
import sys
import time
from typing import Callable, List, Optional

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.setrecursionlimit(20000)

st.set_page_config(
    page_title="Naive String Matching: Iteratif vs Rekursif",
    layout="wide",
)

# ------------------------------------------------------------------
# Warna
# ------------------------------------------------------------------
INK = "#000000"
CHARCOAL = "#333333"
SLATE = "#595959"
HAIR = "#D8D8D8"
SOFT = "#F0F0F0"
ORANGE = "#FA9000"
PAPER = "#FFFFFF"
ITER_COLOR = INK
REC_COLOR = SLATE

# ------------------------------------------------------------------
# Tema terang: dibuat otomatis jika .streamlit/config.toml belum ada
# (Streamlit membaca file ini saat server dijalankan)
# ------------------------------------------------------------------
THEME_LINES = [
    "[theme]",
    'base = "light"',
    'primaryColor = "#000000"',
    'backgroundColor = "#FFFFFF"',
    'secondaryBackgroundColor = "#F0F0F0"',
    'textColor = "#333333"',
    'font = "sans serif"',
    "",
    "[server]",
    "maxUploadSize = 200",
    "",
]


def ensure_theme_file() -> bool:
    folder = os.path.join(os.getcwd(), ".streamlit")
    path = os.path.join(folder, "config.toml")
    if os.path.exists(path):
        return False
    try:
        os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(THEME_LINES))
        return True
    except OSError:
        return False


THEME_JUST_CREATED = ensure_theme_file()

# ------------------------------------------------------------------
# CSS (ditulis per baris, token @NAMA@ diganti dengan warna)
# ------------------------------------------------------------------
CSS_LINES = [
    "@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;700;900&display=swap');",
    ":root, .stApp { color-scheme: light; }",
    "html, body, .stApp, button, input, textarea, select { font-family: 'Roboto', sans-serif !important; }",
    ".stApp, [data-testid='stAppViewContainer'], [data-testid='stMain'] { background: @PAPER@ !important; color: @CHARCOAL@; }",
    ".block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 4rem; }",
    "h1, h2, h3, h4 { font-family: 'Roboto', sans-serif !important; color: @INK@ !important; font-weight: 700; letter-spacing: 0; }",
    "p, li, label, span { color: @CHARCOAL@; }",

    "[data-testid='stHeader'] { background: @PAPER@ !important; border-bottom: 1px solid @HAIR@; }",
    "[data-testid='stHeader'] * { color: @INK@ !important; }",
    "[data-testid='stAppDeployButton'], .stDeployButton { display: none !important; }",

    ".masthead { display: flex; align-items: center; gap: 14px; padding-bottom: 14px; border-bottom: 1px solid @INK@; margin-bottom: 22px; }",
    ".logo-block { background: @ORANGE@; color: #fff; font-weight: 900; font-size: 15px; width: 52px; height: 52px; display: flex; align-items: center; justify-content: center; }",
    ".masthead .site { font-weight: 900; font-size: 15px; color: @INK@; text-transform: uppercase; line-height: 1.3; }",
    ".masthead .site small { display: block; font-weight: 300; font-size: 12px; color: @SLATE@; letter-spacing: .08em; }",
    ".hero h1 { font-size: 40px; line-height: 1.2; margin: 0 0 10px 0; padding: 0; }",
    ".hero p { font-size: 16px; line-height: 1.55; max-width: 66ch; margin: 0 0 14px 0; color: @CHARCOAL@; }",
    ".key-iter { color: @INK@; font-weight: 700; border-bottom: 3px solid @INK@; }",
    ".key-rec { color: @SLATE@; font-weight: 700; border-bottom: 3px dashed @SLATE@; }",

    ".eyebrow { display: flex; align-items: stretch; gap: 10px; margin: 30px 0 14px 0; }",
    ".eyebrow i { width: 8px; background: @ORANGE@; display: block; }",
    ".eyebrow span { font-weight: 300; font-size: 24px; line-height: 1.2; color: @SLATE@; text-transform: uppercase; letter-spacing: .02em; }",

    ".headline { font-weight: 700; font-size: 18px; line-height: 1.4; color: @INK@; padding: 14px 0; border-bottom: 1px solid @HAIR@; }",
    "mark { background: rgba(250,144,0,.28); color: @INK@; padding: 0 .1em; border-radius: 2px; box-shadow: inset 0 -3px 0 @ORANGE@; }",

    "[data-testid='stWidgetLabel'] p { color: @INK@ !important; font-weight: 700; font-size: 14px; }",
    "[data-testid='stCaptionContainer'] p { color: @SLATE@ !important; }",
    "[data-testid='stTooltipIcon'] svg { color: @SLATE@ !important; }",
    "div[data-baseweb='input'], div[data-baseweb='base-input'], div[data-baseweb='select'] > div { background: #fff !important; border-color: @SLATE@ !important; border-radius: 22px !important; }",
    "[data-testid='stTextInput'] input, [data-testid='stNumberInput'] input, div[data-baseweb='input'] > div, div[data-baseweb='base-input'] { background: #fff !important; }",
    "[data-testid='stAlert'] { background: @SOFT@ !important; border-left: 4px solid @ORANGE@; border-radius: 0; }",
    "[data-testid='stAlert'] * { color: @INK@ !important; }",
    "div[data-baseweb='input'] input, div[data-baseweb='select'] * { color: @INK@ !important; -webkit-text-fill-color: @INK@ !important; }",
    "[data-testid='stNumberInput'] button { background: @SOFT@ !important; color: @INK@ !important; border: 0 !important; }",
    "div[data-baseweb='popover'] ul, div[data-baseweb='popover'] li { background: #fff !important; color: @INK@ !important; }",
    "div[data-baseweb='popover'] li:hover { background: @SOFT@ !important; }",
    "label[data-baseweb='radio'] > div:first-child { background-color: #fff !important; border: 2px solid @INK@ !important; }",
    "label[data-baseweb='radio']:has(input:checked) > div:first-child { background-color: @INK@ !important; }",
    "label[data-baseweb='checkbox'] > span:first-child { background-color: #fff !important; border: 2px solid @INK@ !important; }",
    "label[data-baseweb='checkbox']:has(input:checked) > span:first-child { background-color: @INK@ !important; }",
    "[data-testid='stSliderThumbValue'] { color: @INK@ !important; }",
    "div[data-baseweb='slider'] div[role='slider'] { background: @INK@ !important; }",

    ".stButton > button, .stDownloadButton > button { border-radius: 18px; padding: 6px 18px; background: #fff; border: 1px solid @INK@; box-shadow: none; }",
    ".stButton > button p, .stDownloadButton > button p { color: @INK@ !important; font-weight: 400; }",
    ".stButton > button:hover, .stDownloadButton > button:hover { background: @SOFT@; border-color: @INK@; }",
    ".stButton > button[kind='primary'] { background: @INK@ !important; border-color: @INK@; }",
    ".stButton > button[kind='primary'] p { color: #fff !important; }",
    ".stButton > button[kind='primary']:hover { background: @CHARCOAL@ !important; }",
    "button:focus-visible { outline: 3px solid @INK@ !important; outline-offset: 2px; }",

    "button[role='tab'] p { color: @SLATE@ !important; font-weight: 700; font-size: 16px; }",
    "button[role='tab'][aria-selected='true'] p { color: @INK@ !important; }",
    "[data-baseweb='tab-highlight'] { background-color: @INK@ !important; }",
    "[data-baseweb='tab-border'] { background-color: @HAIR@ !important; }",

    "[data-testid='stSidebar'] { background: @SOFT@ !important; border-right: 1px solid @HAIR@; }",
    "[data-testid='stSidebar'] h2 { font-size: 14px; text-transform: uppercase; letter-spacing: .08em; color: @SLATE@ !important; }",
    "[data-testid='stSidebar'] h3 { font-size: 16px; }",
    "[data-testid='stFileUploaderDropzone'] { background: #fff !important; border: 1px dashed @SLATE@ !important; border-radius: 12px; }",
    "[data-testid='stFileUploaderDropzone'] * { color: @INK@ !important; }",
    "[data-testid='stFileUploaderDropzone'] button { background: #fff !important; border: 1px solid @INK@ !important; }",

    "div[data-testid='stMetric'] { background: transparent; border: 0; border-top: 2px solid @INK@; border-radius: 0; padding: 10px 0 0 0; }",
    "div[data-testid='stMetricValue'], div[data-testid='stMetricValue'] * { font-weight: 700; color: @INK@ !important; }",
    "div[data-testid='stMetricLabel'] p { color: @SLATE@ !important; font-size: 14px; }",

    ".tbl-wrap { overflow-x: auto; border-top: 2px solid @INK@; margin-bottom: 8px; }",
    "table.tbl { width: 100%; border-collapse: collapse; font-size: 14px; font-variant-numeric: tabular-nums; background: transparent !important; }",
    "table.tbl th { text-align: right; text-transform: uppercase; font-size: 12px; letter-spacing: .04em; color: @SLATE@ !important; font-weight: 700; padding: 10px 12px; border: 0 !important; border-bottom: 1px solid @INK@ !important; background: transparent !important; }",
    "table.tbl td { text-align: right; padding: 9px 12px; border: 0 !important; border-bottom: 1px solid @HAIR@ !important; color: @INK@ !important; background: transparent !important; }",
    "table.tbl th:first-child, table.tbl td:first-child { text-align: left; }",
    "table.tbl tbody tr:hover td { background: @SOFT@ !important; }",
]

COLORS = {
    "@INK@": INK, "@CHARCOAL@": CHARCOAL, "@SLATE@": SLATE, "@HAIR@": HAIR,
    "@SOFT@": SOFT, "@ORANGE@": ORANGE, "@PAPER@": PAPER,
}
css_text = "\n".join(CSS_LINES)
for token, value in COLORS.items():
    css_text = css_text.replace(token, value)
st.markdown("<style>" + css_text + "</style>", unsafe_allow_html=True)


def eyebrow(text: str):
    st.markdown(
        "<div class='eyebrow'><i></i><span>" + html.escape(text) + "</span></div>",
        unsafe_allow_html=True,
    )


def show_table(df: pd.DataFrame):
    table = df.to_html(index=False, border=0, classes="tbl", na_rep="-").replace("\n", "")
    st.markdown("<div class='tbl-wrap'>" + table + "</div>", unsafe_allow_html=True)


# ------------------------------------------------------------------
# Algoritma
# ------------------------------------------------------------------
def naive_search_iterative(text: str, pattern: str) -> List[int]:
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []
    matches = []
    for i in range(n - m + 1):
        is_match = True
        for j in range(m):
            if text[i + j] != pattern[j]:
                is_match = False
                break
        if is_match:
            matches.append(i)
    return matches


def _match_chars_recursive(text: str, pattern: str, start_idx: int, pat_idx: int) -> bool:
    if pat_idx == len(pattern):
        return True
    if text[start_idx + pat_idx] != pattern[pat_idx]:
        return False
    return _match_chars_recursive(text, pattern, start_idx, pat_idx + 1)


def _scan_text_recursive(text: str, pattern: str, current_idx: int, matches: List[int]):
    n, m = len(text), len(pattern)
    if current_idx > n - m:
        return
    if _match_chars_recursive(text, pattern, current_idx, 0):
        matches.append(current_idx)
    _scan_text_recursive(text, pattern, current_idx + 1, matches)


def naive_search_recursive(text: str, pattern: str) -> List[int]:
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []
    matches: List[int] = []
    _scan_text_recursive(text, pattern, 0, matches)
    return matches


# ------------------------------------------------------------------
# Dataset
# ------------------------------------------------------------------
CSV_NAME = "indonesian-news-title.csv"


def find_csv() -> Optional[str]:
    here = os.path.dirname(os.path.abspath(__file__))
    for folder in (here, os.getcwd()):
        path = os.path.join(folder, CSV_NAME)
        if os.path.exists(path):
            return path
    return None


def _titles_from_df(df: pd.DataFrame) -> List[str]:
    col = "title" if "title" in df.columns else df.select_dtypes("object").columns[0]
    return df[col].dropna().astype(str).tolist()


@st.cache_data(show_spinner="Memuat dataset...")
def load_titles_from_path(path: str) -> List[str]:
    return _titles_from_df(pd.read_csv(path))


@st.cache_data(show_spinner="Memuat dataset...")
def load_titles_from_bytes(data: bytes) -> List[str]:
    return _titles_from_df(pd.read_csv(io.BytesIO(data)))


# ------------------------------------------------------------------
# Pengukuran
# ------------------------------------------------------------------
def measure(fn: Callable, texts: List[str], pattern: str, repeats: int) -> float:
    # Rata-rata waktu (ms) menjalankan fn pada semua teks, diulang `repeats` kali.
    samples = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        for t in texts:
            fn(t, pattern)
        samples.append((time.perf_counter() - t0) * 1000)
    return sum(samples) / len(samples)


def results_identical(texts: List[str], pattern: str) -> bool:
    return all(
        naive_search_iterative(t, pattern) == naive_search_recursive(t, pattern)
        for t in texts
    )


def parse_sizes(raw: str, upper: Optional[int] = None) -> List[int]:
    vals = set()
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit() and int(part) > 0:
            v = int(part)
            vals.add(min(v, upper) if upper else v)
    return sorted(vals)


def plot_runtime(df: pd.DataFrame, xcol: str, xlabel: str, title: str, log: bool):
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)
    if "Iteratif (ms)" in df and df["Iteratif (ms)"].notna().any():
        ax.plot(df[xcol], df["Iteratif (ms)"], marker="o", color=ITER_COLOR,
                linewidth=2.2, linestyle="-", label="Iteratif")
    if "Rekursif (ms)" in df and df["Rekursif (ms)"].notna().any():
        ax.plot(df[xcol], df["Rekursif (ms)"], marker="s", color=REC_COLOR,
                linewidth=2.2, linestyle="--", label="Rekursif")
    if log:
        ax.set_xscale("log")
        ax.set_yscale("log")
    ax.set_title(title, color=INK, fontsize=12, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel, color=INK)
    ax.set_ylabel("Running time (ms)", color=INK)
    ax.tick_params(colors=INK)
    ax.grid(True, color=HAIR, linewidth=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK)
    ax.legend(frameon=False)
    fig.tight_layout()
    return fig


def highlight(title: str, pattern: str, case: bool) -> str:
    hay = title if case else title.lower()
    pat = pattern if case else pattern.lower()
    spans = naive_search_iterative(hay, pat)
    out, last = [], 0
    for s in spans:
        if s < last:
            continue
        out.append(html.escape(title[last:s]))
        out.append("<mark>" + html.escape(title[s:s + len(pat)]) + "</mark>")
        last = s + len(pat)
    out.append(html.escape(title[last:]))
    return "".join(out)


# ------------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------------
with st.sidebar:
    st.header("Pengaturan")
    repeats = st.slider(
        "Ulangi pengukuran", 1, 10, 3,
        help="Waktu yang ditampilkan adalah rata-rata dari beberapa kali pengukuran.",
    )
    case_sensitive = st.checkbox("Bedakan huruf besar/kecil", value=False)
    st.divider()
    st.subheader("Dataset")
    uploaded = st.file_uploader(
        "Unggah CSV judul berita", type="csv",
        help="Kolom yang dipakai: title. Kosongkan jika file sudah ada di folder aplikasi.",
    )

titles: List[str] = []
csv_path = find_csv()
if uploaded is not None:
    titles = load_titles_from_bytes(uploaded.getvalue())
elif csv_path:
    titles = load_titles_from_path(csv_path)

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
if THEME_JUST_CREATED:
    st.warning(
        "File tema .streamlit/config.toml baru dibuat. Hentikan aplikasi "
        "(Ctrl+C di terminal), lalu jalankan ulang agar tema terang aktif sepenuhnya."
    )

st.markdown(
    "<div class='masthead'>"
    "<div class='logo-block'>AKA</div>"
    "<div class='site'>Analisis Kompleksitas Algoritma<small>TUGAS BESAR 2026/2027</small></div>"
    "</div>"
    "<div class='hero'>"
    "<h1>Naive String Matching: Iteratif vs Rekursif</h1>"
    "<p>Cari kata kunci di judul-judul berita Indonesia, lalu lihat berapa lama versi "
    "<span class='key-iter'>iteratif</span> dan versi <span class='key-rec'>rekursif</span> "
    "menyelesaikannya saat jumlah data bertambah.</p>"
    "</div>",
    unsafe_allow_html=True,
)

tab_data, tab_synth, tab_theory = st.tabs(
    ["Judul berita", "Kasus terbaik dan terburuk", "Kompleksitas"]
)

# ==================================================================
# TAB 1: Dataset berita
# ==================================================================
with tab_data:
    if not titles:
        st.info(
            "Dataset belum ditemukan. Letakkan " + CSV_NAME + " di folder aplikasi "
            "atau unggah file CSV lewat sidebar."
        )
    else:
        st.caption(f"{len(titles):,} judul siap dipakai.")
        kw_raw = st.text_input(
            "Kata kunci",
            value="ekonomi, presiden, xyzqwv",
            help="Pisahkan dengan koma. Campur kata yang sering, jarang, dan tidak pernah muncul agar variasinya terlihat.",
        )
        c1, c2, c3 = st.columns([2.4, 2, 1.2], vertical_alignment="bottom")
        with c1:
            sizes_raw = st.text_input(
                "Ukuran input (jumlah judul)",
                value="10, 100, 500, 1000, 5000, 10000",
                help=f"Pisahkan dengan koma. Maksimum {len(titles):,}.",
            )
        with c2:
            mode = st.radio("Algoritma", ["Keduanya", "Iteratif", "Rekursif"], horizontal=True)
        with c3:
            run_data = st.button("Jalankan pengujian", type="primary", key="run_data")

        if run_data:
            keywords = [k.strip() for k in kw_raw.split(",") if k.strip()]
            sizes = parse_sizes(sizes_raw, upper=len(titles))
            if not keywords:
                st.error("Isi minimal satu kata kunci.")
            elif not sizes:
                st.error("Isi minimal satu ukuran input berupa angka positif.")
            else:
                prepared = titles[: max(sizes)]
                if not case_sensitive:
                    prepared = [t.lower() for t in prepared]
                rows, checks = [], {}
                bar = st.progress(0.0, text="Mengukur...")
                total = len(keywords) * len(sizes)
                done = 0
                for kw in keywords:
                    pat = kw if case_sensitive else kw.lower()
                    for sz in sizes:
                        subset = prepared[:sz]
                        it_ms = measure(naive_search_iterative, subset, pat, repeats) if mode in ("Keduanya", "Iteratif") else None
                        rc_ms = measure(naive_search_recursive, subset, pat, repeats) if mode in ("Keduanya", "Rekursif") else None
                        matched = sum(1 for t in subset if naive_search_iterative(t, pat))
                        rows.append({
                            "Kata kunci": kw,
                            "Input size (n)": sz,
                            "Iteratif (ms)": None if it_ms is None else round(it_ms, 3),
                            "Rekursif (ms)": None if rc_ms is None else round(rc_ms, 3),
                            "Rasio rekursif/iteratif": None if (it_ms is None or rc_ms is None or it_ms == 0) else round(rc_ms / it_ms, 2),
                            "Judul cocok": matched,
                        })
                        done += 1
                        bar.progress(done / total, text=f"Mengukur... {done}/{total}")
                    checks[kw] = results_identical(prepared[: sizes[-1]], pat) if mode == "Keduanya" else None
                bar.empty()
                st.session_state["data_res"] = pd.DataFrame(rows)
                st.session_state["data_checks"] = checks
                st.session_state["data_meta"] = {"case": case_sensitive, "keywords": keywords}

        if "data_res" in st.session_state:
            res: pd.DataFrame = st.session_state["data_res"]
            checks = st.session_state["data_checks"]
            meta = st.session_state["data_meta"]

            eyebrow("Hasil")
            if all(v is None for v in checks.values()):
                pass
            elif all(v for v in checks.values() if v is not None):
                st.success("Kedua algoritma menemukan posisi yang sama pada semua judul yang diuji.")
            else:
                bad = [k for k, v in checks.items() if v is False]
                st.error("Hasil berbeda untuk kata kunci: " + ", ".join(bad) + ". Periksa implementasi.")

            kw_sel = st.selectbox("Tampilkan untuk kata kunci", meta["keywords"])
            sub = res[res["Kata kunci"] == kw_sel].reset_index(drop=True)
            last = sub.iloc[-1]
            m1, m2, m3 = st.columns(3)
            m1.metric("Iteratif pada n terbesar", "-" if pd.isna(last["Iteratif (ms)"]) else f"{last['Iteratif (ms)']:.1f} ms")
            m2.metric("Rekursif pada n terbesar", "-" if pd.isna(last["Rekursif (ms)"]) else f"{last['Rekursif (ms)']:.1f} ms")
            m3.metric("Judul cocok", f"{int(last['Judul cocok']):,}")

            st.write("")
            log = st.checkbox("Skala logaritmik", key="log_data")
            col_t, col_g = st.columns([1, 1.15])
            with col_t:
                show_table(sub.drop(columns=["Kata kunci"]))
            with col_g:
                st.pyplot(plot_runtime(sub, "Input size (n)", "Jumlah judul (n)",
                                       "Running time untuk '" + kw_sel + "'", log))

            st.download_button("Unduh semua hasil (CSV)", res.to_csv(index=False).encode(),
                               file_name="hasil_running_time.csv", mime="text/csv")

            eyebrow("Contoh judul yang cocok")
            shown = 0
            for t in titles:
                hay = t if meta["case"] else t.lower()
                pat_show = kw_sel if meta["case"] else kw_sel.lower()
                if naive_search_iterative(hay, pat_show):
                    st.markdown("<div class='headline'>" + highlight(t, kw_sel, meta["case"]) + "</div>",
                                unsafe_allow_html=True)
                    shown += 1
                    if shown == 5:
                        break
            if shown == 0:
                st.write("Tidak ada judul yang memuat kata kunci ini. Ini contoh kasus pencarian tanpa hasil.")

# ==================================================================
# TAB 2: Sintetis
# ==================================================================
with tab_synth:
    st.markdown(
        "Data berita mewakili kasus rata-rata. Untuk melihat batas bawah dan atas, "
        "pengujian ini memakai teks buatan:"
    )
    st.markdown(
        "- **Terbaik:** teks `aaaa…a`, pola `bbb…b`. Setiap posisi gagal pada karakter pertama.\n"
        "- **Terburuk:** teks `aaaa…a`, pola `aaa…ab`. Setiap posisi membandingkan hampir seluruh pola."
    )
    s1, s2 = st.columns(2)
    with s1:
        vary = st.radio("Yang divariasikan", ["Panjang teks (n)", "Panjang pola (m)"], horizontal=True)
        syn_mode = st.radio("Algoritma", ["Keduanya", "Iteratif", "Rekursif"], horizontal=True, key="syn_mode")
    with s2:
        if vary == "Panjang teks (n)":
            fixed = st.number_input("Panjang pola tetap (m)", 1, 500, 20)
            syn_raw = st.text_input("Panjang teks (n)", "100, 250, 500, 1000, 2000, 3000")
        else:
            fixed = st.number_input("Panjang teks tetap (n)", 10, 3000, 2000)
            syn_raw = st.text_input("Panjang pola (m)", "1, 5, 10, 50, 100, 500, 1000")
    st.caption("Panjang dibatasi maksimum 3000 karakter agar kedalaman rekursi tetap aman.")

    if st.button("Jalankan pengujian", type="primary", key="run_syn"):
        xs = parse_sizes(syn_raw, upper=3000)
        rows = []
        bar = st.progress(0.0, text="Mengukur...")
        total, done = len(xs) * 2, 0
        for scenario in ("Terbaik", "Terburuk"):
            for x in xs:
                n_len, m_len = (x, int(fixed)) if vary == "Panjang teks (n)" else (int(fixed), x)
                if m_len > n_len:
                    done += 1
                    continue
                text = "a" * n_len
                pat = "b" * m_len if scenario == "Terbaik" else "a" * (m_len - 1) + "b"
                it_ms = measure(naive_search_iterative, [text], pat, repeats) if syn_mode in ("Keduanya", "Iteratif") else None
                rc_ms = measure(naive_search_recursive, [text], pat, repeats) if syn_mode in ("Keduanya", "Rekursif") else None
                rows.append({
                    "Skenario": scenario, "n": n_len, "m": m_len,
                    "Iteratif (ms)": None if it_ms is None else round(it_ms, 4),
                    "Rekursif (ms)": None if rc_ms is None else round(rc_ms, 4),
                })
                done += 1
                bar.progress(done / total, text=f"Mengukur... {done}/{total}")
        bar.empty()
        st.session_state["syn_res"] = pd.DataFrame(rows)
        st.session_state["syn_x"] = "n" if vary == "Panjang teks (n)" else "m"

    if "syn_res" in st.session_state and not st.session_state["syn_res"].empty:
        syn: pd.DataFrame = st.session_state["syn_res"]
        xcol = st.session_state["syn_x"]
        log_s = st.checkbox("Skala logaritmik", key="log_syn")
        for scenario in ("Terbaik", "Terburuk"):
            part = syn[syn["Skenario"] == scenario].reset_index(drop=True)
            if part.empty:
                continue
            eyebrow("Kasus " + scenario.lower())
            ct, cg = st.columns([1, 1.15])
            with ct:
                show_table(part.drop(columns=["Skenario"]))
            with cg:
                st.pyplot(plot_runtime(part, xcol,
                                       "Panjang teks (n)" if xcol == "n" else "Panjang pola (m)",
                                       "Kasus " + scenario.lower(), log_s))
        st.download_button("Unduh hasil (CSV)", syn.to_csv(index=False).encode(),
                           file_name="hasil_kasus_sintetis.csv", mime="text/csv")

# ==================================================================
# TAB 3: Teori
# ==================================================================
with tab_theory:
    eyebrow("Cara kerja")
    st.write(
        "Naive string matching menggeser pola sepanjang teks satu posisi demi satu posisi. "
        "Di setiap posisi, pola dibandingkan karakter demi karakter sampai ada yang berbeda "
        "atau seluruh pola cocok."
    )
    show_table(pd.DataFrame({
        "Skenario": ["Terbaik", "Rata-rata (teks bahasa alami)", "Terburuk"],
        "Waktu untuk satu teks": ["O(n)", "mendekati O(n)", "O(n·m)"],
        "Kapan terjadi": [
            "Karakter pertama pola hampir selalu berbeda dari teks",
            "Ketidakcocokan biasanya muncul di 1-2 karakter pertama",
            "Teks dan pola mirip hampir di seluruh panjang pola",
        ],
    }))
    st.write("")
    st.write(
        "Untuk N judul dengan panjang rata-rata n, total waktunya O(N·n·m), jadi tumbuh "
        "linear terhadap jumlah judul."
    )
    eyebrow("Iteratif dan rekursif")
    st.write(
        "Kedua versi masuk kelas kompleksitas waktu yang sama. Bedanya ada di dua hal: "
        "versi rekursif memakai ruang stack tambahan (sedalam n untuk pemindaian, m untuk "
        "pembandingan) dan setiap pemanggilan fungsi menambah overhead waktu. Karena itu grafik "
        "kedua versi cenderung sejajar, dengan rekursif sedikit lebih tinggi. "
        "Rekursi yang sangat dalam juga dibatasi oleh batas rekursi Python."
    )
