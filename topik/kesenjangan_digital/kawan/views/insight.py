"""Insight Kesenjangan Digital: rangkuman, satu grafik, lima rekomendasi. Angka dan nama wilayah dihitung dari data."""
import pandas as pd
import streamlit as st
from topik.kesenjangan_digital.kawan.utils import analisis as a, charts, data as d, style, ui
from topik.kesenjangan_digital.kawan.utils.data import CL_COLOR, TAHUN, fmt, tanda


def render():
    ui.banner()
    T0, T1 = TAHUN[0], TAHUN[-1]
    mt = d.data().groupby("tahun").total.mean()
    cur = d.tahun_df(T1)
    pola, sr = a.pola(), a.serempak_tabel()
    selalu_r = list(pola[(pola[["c23", "c24", "c25"]] == "Rendah").all(axis=1)].index)
    rendah = cur[cur.cluster == "Rendah"].sort_values("total")
    bawah = cur.sort_values("total").head(10)

    style.insight_card("Rangkuman", [
        f"Rata-rata skor digital Jawa Timur {fmt(mt[T0])} pada {T0} dan {fmt(mt[T1])} pada {T1} ({tanda(mt[T1] - mt[T0])} poin).",
        f"Pada {T1} ada {len(rendah)} wilayah di cluster Rendah, {len(selalu_r)} di antaranya Rendah sejak {T0}."], "b")

    st.subheader(f"10 wilayah dengan skor digital terendah, {T1}")
    st.caption("Makin pendek batang, makin rendah skor total (rata-rata empat pilar). Warna = cluster wilayah.")
    charts.vbar([d.short(w) for w in bawah.wilayah], bawah.total, "ins_bawah", [CL_COLOR[c] for c in bawah.cluster],
                clickable=False, dec=2, bar_name="Skor total")

    def rinci(df, kolom):
        return a._daftar([f"{d.short(r.wilayah)} ({fmt(getattr(r, kolom))})" for r in df.itertuples()], 3)

    utama = cur[cur.wilayah.isin(selalu_r)].sort_values("total")
    lama = len(utama) > 0
    utama = (utama if lama else cur.sort_values("total")).head(3)
    sasar = (rendah if len(rendah) else cur.sort_values("total")).head(3)
    ket, pek = cur.sort_values("ket").head(3), cur.sort_values("pek").head(3)

    recs = [
        ("Diskominfo Jatim",
         (f"Konfirmasi dulu ke penyusun indeks apakah indikator atau metodenya berubah sebelum membandingkan antartahun." if len(sr)
          else "Perbarui data cluster tiap tahun dan pantau wilayah yang berpindah cluster."),
         f"ada {len(sr)} perubahan pilar yang besar dan searah di hampir semua wilayah." if len(sr)
         else "cluster bersifat relatif, jadi posisinya bisa berubah tiap tahun."),
        ("Diskominfo Jatim bersama Dinas Kominfo kabupaten/kota",
         f"Dahulukan pendampingan di {rinci(utama, 'total')}.",
         f"skornya terendah di antara wilayah yang Rendah sejak {T0}." if lama else f"skor totalnya terendah pada {T1}."),
        ("Dinas Kominfo kabupaten/kota",
         "Susun program menurut pilar terlemah: " + ", ".join(f"{d.short(r.wilayah)} pada {d.PILAR.get(r.pilar_terlemah, r.pilar_terlemah)}" for r in sasar.itertuples()) + ".",
         "titik lemah tiap wilayah berbeda, jadi satu paket program untuk semua kurang tepat."),
        ("Dinas Pendidikan",
         f"Adakan pelatihan literasi dan keterampilan digital di {rinci(ket, 'ket')}.",
         "skor pilar Keterampilan Digital wilayah ini paling rendah."),
        ("Dinas Tenaga Kerja",
         f"Adakan pelatihan kerja berbasis digital di {rinci(pek, 'pek')}.",
         "skor pilar Pekerjaan wilayah ini paling rendah."),
    ]
    st.subheader("Rekomendasi untuk instansi")
    for nama, teks, alasan in recs:
        style.insight_card(nama, [teks, f"Alasan dipilih: {alasan}"])

    _rincian()

    tk = a.tabel_konfirmasi()
    if len(tk):
        with st.expander("Data yang perlu dikonfirmasi"):
            ui.tabel(tk)
    st.caption("Cluster membandingkan wilayah dengan wilayah lain pada tahun yang sama, bukan dengan standar tetap. Rekomendasi disusun dari data, bukan hasil evaluasi program.")


def _rincian():
    """Karakter cluster, silhouette, perpindahan, kota vs kabupaten, dan prioritas (rangkuman Project 2 bagian 4-11)."""
    st.subheader("Karakter cluster")
    k = a.karakter_cluster()
    p = k["profil"]
    ui.tabel(pd.DataFrame({"Cluster": p.index, "Observasi": p.n.astype(int).values, **{d.PILAR[x]: p[x].values for x in d.KEYS}, "Skor total": p.total.values}), dec={x: 1 for x in list(d.NAMES) + ["Skor total"]})
    ui.tabel(pd.DataFrame({"Selisih": ["Tinggi − Sedang", "Sedang − Rendah"], **{d.PILAR[x]: [k["tinggi_sedang"][x], k["sedang_rendah"][x]] for x in d.KEYS}}), dec={x: 1 for x in d.NAMES})
    s = a.silhouette()
    style.note("Silhouette " + ", ".join(f"{fmt(v)} ({y})" for y, v in s.items()) +
               ". Nilainya sedang ke lemah, jadi batas antarcluster tidak tegas; perpindahan satu tingkat bisa hanya pergeseran tipis.", kecil=True)

    st.subheader("Perpindahan cluster")
    c = d.data().pivot(index="wilayah", columns="tahun", values="cluster")
    for col, (x, y) in zip(st.columns(3), a.PAIRS):
        m = pd.crosstab(c[x], c[y]).reindex(index=d.CL, columns=d.CL, fill_value=0)
        with col:
            st.markdown(f"**{x} → {y}**")
            ui.tabel(m.rename_axis(None, axis=1).rename_axis("Dari / ke").reset_index())

    st.subheader("Kota dan kabupaten")
    t = a.kota_kab_table()
    t = t[t.Variabel.isin(["Skor total", "Pemberdayaan", "Pekerjaan"])]
    ui.tabel(t[["tahun", "Variabel", "Kota", "Kabupaten", "Selisih"]].rename(columns={"tahun": "Tahun"}))

    st.subheader("Prioritas pembinaan, cluster Rendah 2025")
    pr = a.prioritas(2025)
    g = pr.groupby("kelompok", sort=False).wilayah.apply(lambda w: ", ".join(d.short(x) for x in sorted(w)))
    ui.tabel(pd.DataFrame({"Tingkat prioritas": g.index, "Daerah": g.values}))
