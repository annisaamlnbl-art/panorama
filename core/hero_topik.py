"""Kotak judul berwarna untuk dashboard topik: besar di Ringkasan, ringkas di panel lain."""
import streamlit as st

from core.config import KARTU

CSS = """<style>
.ht {position:relative; overflow:hidden; border-radius:30px; padding:38px 46px; margin:0 0 22px;
  background:linear-gradient(135deg, var(--w1), var(--w2));}
.ht:after {content:""; position:absolute; right:-80px; top:-150px; width:440px; height:440px; border-radius:50%; background:rgba(255,255,255,.16);}
.ht * {color:#fff !important;}
.ht .ht-isi {position:relative; z-index:1; max-width:calc(100% - 360px);}
.ht .ht-no {font-size:13px; font-weight:700; letter-spacing:.14em; text-transform:uppercase; opacity:.85;}
.ht h1 {font-family:'Poppins',sans-serif; font-size:44px; line-height:1.15; margin:8px 0 12px; padding:0;}
.ht p {font-size:16.5px; line-height:1.7; margin:0 0 18px;}
.ht .ht-tag {display:flex; flex-wrap:wrap; gap:10px; margin-bottom:22px;}
.ht .ht-tag span {border:1px solid rgba(255,255,255,.55); background:rgba(255,255,255,.16); border-radius:999px; padding:7px 16px; font-size:13.5px; font-weight:700;}
.ht .ht-stat {display:flex; flex-wrap:wrap; gap:14px;}
.ht .ht-stat div {min-width:170px; border:1px solid rgba(255,255,255,.4); background:rgba(255,255,255,.15); border-radius:22px; padding:16px 22px;}
.ht .ht-stat b {display:block; font-family:'Poppins',sans-serif; font-size:28px; line-height:1.2; white-space:nowrap;}
.ht .ht-stat small {font-size:13.5px;}
.ht img {position:absolute; z-index:1; right:36px; top:50%; transform:translateY(-50%); width:320px; height:320px; object-fit:contain;}
.ht.mini {padding:24px 34px;}
.ht.mini .ht-isi {max-width:100%;}
.ht.mini h1 {font-size:32px; margin:6px 0 4px;}
.ht.mini p {margin:0;}
@media (max-width:1100px) {.ht .ht-isi {max-width:calc(100% - 240px);} .ht img {width:220px; height:220px; right:16px;} .ht.mini .ht-isi {max-width:100%;}}
@media (max-width:800px) {.ht {padding:26px 22px;} .ht .ht-isi {max-width:100%;} .ht img {display:none;} .ht h1 {font-size:30px;} .ht .ht-stat div {min-width:130px;}}
</style>"""


# warna mengikuti tema tiap dashboard (bukan warna kartu di beranda)
TEMA = {"Faktor Kemiskinan": ("#1b3a6b", "#4f84c4"), "Proyeksi Kemiskinan": ("#3d2b72", "#7e5fc4"),
        "Kesenjangan Digital": ("#1f3556", "#4a7ab5")}


def _warna(topik):
    a, b = TEMA[topik]
    return f"--w1:{a};--w2:{b}"


def _kartu(judul):
    return next(k for k in KARTU if k["judul"] == judul)


def besar(topik, deskripsi, tag, angka, gambar):
    """gambar = data-URI; angka = [(nilai, label), ...]."""
    k = _kartu(topik)
    t = "".join(f"<span>{x}</span>" for x in tag)
    a = "".join(f"<div><b>{n}</b><small>{l}</small></div>" for n, l in angka)
    st.markdown(f'<section class="ht" style="{_warna(topik)}"><div class="ht-isi"><div class="ht-no">Topik {k["nomor"]}</div>'
                f'<h1>{topik}</h1><p>{deskripsi}</p><div class="ht-tag">{t}</div><div class="ht-stat">{a}</div></div>'
                f'<img src="{gambar}" alt=""></section>', unsafe_allow_html=True)


def ringkas(topik, panel, keterangan):
    k = _kartu(topik)
    st.markdown(f'<section class="ht mini" style="{_warna(topik)}"><div class="ht-isi"><div class="ht-no">Topik {k["nomor"]} · {topik}</div>'
                f'<h1>{panel}</h1><p>{keterangan}</p></div></section>', unsafe_allow_html=True)
