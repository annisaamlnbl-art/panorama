"""Kalimat kesimpulan singkat di bawah tiap visual. Semua angka dihitung dari data aktif (ikut berubah dengan filter)."""
import numpy as np
import pandas as pd

from topik.kesehatan_lansia import data as D
from topik.kesehatan_lansia.calc import IND, MULTI_YEARS, TEMPAT, ALASAN, has, ind_label
from topik.kesehatan_lansia.gaya import num


def _arah(d, tol=0.5):
    return "relatif tetap" if abs(d) < tol else ("naik" if d > 0 else "turun")


def kpi(c):
    y = c.y; j = D.jatim(c, y)
    L = D.lansia_jumlah(); tot = float(L[L.tahun == y].jumlah_ribu.sum()) if len(L) else 0.0
    org = f" (± {num(tot * float(j.tak100) / 100000, 2)} juta orang)" if tot > 0 and has(j.tak100) else ""
    return (f"Pada {y}, {num(j.keluhan)}% lansia Jawa Timur berkeluhan kesehatan. Dari yang berkeluhan, {num(j.tidak_berobat)}% tidak berobat jalan, "
            f"sehingga {num(j.tak100, 1)}% dari seluruh lansia sakit tetapi tidak berobat{org}.")


def tempat(c):
    y = c.y; j = D.jatim(c, y)
    t = sorted([(n, float(j[k])) for n, k in [("praktik dokter/bidan", "ke_dokter_bidan"), ("puskesmas/pustu", "ke_puskesmas"), ("rumah sakit", "ke_rs"), ("klinik", "ke_klinik")] if has(j[k])], key=lambda x: -x[1])
    if len(t) < 2:
        return ""
    s = f"Lansia yang berobat jalan paling banyak ke {t[0][0]} ({num(t[0][1])}%), lalu {t[1][0]} ({num(t[1][1])}%)."
    return s + (" Pada 2021–2023 jawaban ganda, jadi angka tidak sebanding dengan 2024–2025." if y in MULTI_YEARS else "")


def klaster(c):
    if not len(c.K):
        return ""
    tipe = c.kab.drop_duplicates("kode").set_index("kode").tipe
    tk = lambda g: float((g.keluhan * (100 - g.berobat_jalan) / 100).mean())
    P = {lv: c.K[c.K.kode.map(c.KLV) == lv] for lv in ["Tinggi", "Sedang", "Rendah"]}
    T, rest = P["Tinggi"], pd.concat([P["Sedang"], P["Rendah"]])
    kota = int((T.kode.map(tipe) == "Kota").sum())
    s = (f"{len(T)} wilayah masuk prioritas tinggi ({'tidak ada kota' if kota == 0 else f'{kota} kota'}), dengan rata-rata sakit tak berobat {num(tk(T), 1)}% "
         f"dibanding {num(tk(rest), 1)}% pada wilayah lain.")
    if len(P["Sedang"]) and len(P["Rendah"]) and abs(tk(P["Sedang"]) - tk(P["Rendah"])) < 1:
        s += " Prioritas sedang dan rendah hampir sama, jadi yang jelas terpisah hanya prioritas tinggi."
    return s


def spm(c, d):
    med = {lv: float(d[d.klaster.map(c.kLv) == lv].persen_skrining.median()) for lv in ["Tinggi", "Sedang", "Rendah"] if (d.klaster.map(c.kLv) == lv).any()}
    T = d[d.klaster.map(c.kLv) == "Tinggi"]
    if "Tinggi" not in med:
        return ""
    s = f"Median skrining lansia prioritas tinggi {num(med['Tinggi'], 1)}%" + "".join(f", {lv.lower()} {num(m, 1)}%" for lv, m in med.items() if lv != "Tinggi") + ". "
    s += f"{int((T.persen_skrining < 95).sum())} dari {len(T)} wilayah prioritas tinggi masih di bawah 95%. "
    s += "Urutannya searah dengan klaster, tetapi skrining mengukur layanan yang diberikan, bukan perilaku berobat lansia." if len(med) == 3 and med["Tinggi"] <= med["Sedang"] <= med["Rendah"] else "Skrining mengukur layanan yang diberikan, bukan perilaku berobat lansia."
    return s


def posisi(c, r):
    y = c.y; j = D.jatim(c, y); n = D.nm(r)
    lh = lambda v, jv: "di atas" if v >= jv else "di bawah"
    return (f"{n} ({y}): keluhan {num(r.keluhan)}% ({lh(r.keluhan, j.keluhan)} Jawa Timur {num(j.keluhan)}%), berobat jalan {num(r.berobat_jalan)}% ({lh(r.berobat_jalan, j.berobat_jalan)} {num(j.berobat_jalan)}%), "
            f"sakit tak berobat {num(r.tak100, 1)}% dari seluruh lansia ({lh(r.tak100, j.tak100)} {num(j.tak100, 1)}%).")


_PEND = {"keluhan": "berkeluhan", "berobat_jalan": "berobat jalan", "tak100": "sakit tak berobat", "tidak_berobat": "tidak berobat jalan", "mengobati_sendiri": "mengobati sendiri"}


def tren(c, val, sel, inds, umum):
    out = []
    if umum:
        n = sel[0]; bag = []
        for ik in ["keluhan", "berobat_jalan", "tak100"]:
            pts = [(y, val(c, n, y, ik)) for y in c.years]; pts = [(y, v) for y, v in pts if v is not None and has(v)]
            if len(pts) >= 2:
                bag.append(f"{_PEND[ik]} {num(pts[0][1])}% ke {num(pts[-1][1])}% ({_arah(pts[-1][1] - pts[0][1])})")
        return f"{n}, {c.years[0]}–{c.years[-1]}: " + "; ".join(bag) + "." if bag else ""
    for n in sel[:3]:
        ik = inds[0]
        pts = [(y, val(c, n, y, ik)) for y in c.years]; pts = [(y, v) for y, v in pts if v is not None and has(v)]
        if len(pts) < 2:
            continue
        (y0, a), (y1, b) = pts[0], pts[-1]
        out.append(f"{n}: {_PEND.get(ik, IND[ik].lower())} {_arah(b - a)} dari {num(a)}% ({y0}) ke {num(b)}% ({y1}), selisih {num(abs(b - a))} poin.")
    return " ".join(out)


def proyeksi(c, n, ind, pts, f, tg):
    if not f:
        return ""
    ly = pts[-1][1]
    return (f"Jika pola {pts[0][0]}–{pts[-1][0]} berlanjut, {IND[ind].lower()} di {n} sekitar {num(f[0]['y'])}% pada {tg[0]} (terakhir {num(ly)}%). "
            "Ini arah tren, bukan prediksi pasti.")


def drill1(c, d, lbl):
    k, o = d.set_index("tipe").nilai.get("Kabupaten"), d.set_index("tipe").nilai.get("Kota")
    if k is None or o is None:
        return ""
    return f"Rata-rata {lbl.lower()} di kabupaten {num(k)}% dan di kota {num(o)}% (kota {'lebih tinggi' if o >= k else 'lebih rendah'} {num(abs(o - k))} poin)."


def drill2(c, d, ik, lbl, tipe):
    if not len(d):
        return ""
    jv = float(D.jatim(c, c.y)[ik]); hi, lo = d.iloc[0], d.iloc[-1]
    return (f"Di antara {len(d)} {tipe.lower()}, tertinggi {D.nm(hi)} ({num(hi[ik])}%) dan terendah {D.nm(lo)} ({num(lo[ik])}%). "
            f"{int((d[ik] > jv).sum())} wilayah berada di atas angka Jawa Timur ({num(jv)}%).")


def drill3(nama, lbl, vl, vp, jl, jp):
    if not (has(vl) and has(vp)):
        return ""
    return (f"{nama}, {lbl}: perempuan {num(vp)}% dan laki-laki {num(vl)}% "
            f"(perempuan {'lebih tinggi' if vp >= vl else 'lebih rendah'} {num(abs(vp - vl))} poin). Jawa Timur: perempuan {num(jp)}%, laki-laki {num(jl)}%.")


def drill4(nama, sex, tempat_df, alasan_df, kode):
    out = []
    for df, mp, kal in [(tempat_df, TEMPAT, "Lansia berobat terbanyak ke"), (alasan_df, ALASAN, "Alasan terbanyak tidak berobat adalah")]:
        x = df[df.kode == kode]
        if not len(x):
            continue
        v = sorted([(lab, float(x[k].iloc[0])) for k, lab in mp.items() if k in x and has(x[k].iloc[0]) and k != "lainnya"], key=lambda t: -t[1])
        if v:
            out.append(f"{kal} {v[0][0].lower()} ({num(v[0][1])}%).")
    return f"{nama} ({sex}): " + " ".join(out) if out else ""


def whatif(n, mP0, mP1, best, g):
    arah = "turun" if mP1 < mP0 else "naik" if mP1 > mP0 else "tidak berubah"
    return (f"Dengan skenario ini, indeks kerentanan {n} wilayah terpilih {arah} {num(abs(mP1 - mP0), 1)} poin. "
            f"Wilayah dengan perbaikan peringkat terbesar: {best} ({'+' if g > 0 else ''}{g} posisi). Ini simulasi asumsi, bukan target program.")
