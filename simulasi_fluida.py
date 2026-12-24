"""
SIMULASI FLUIDA DINAMIS  -  Tugas Fisika Dasar 1
=================================================
Program ini menanyakan angka (input) dari pengguna, lalu menampilkan
simulasi animasi dari dua kasus fluida dinamis:

  1) Tangki bocor          -> Hukum Torricelli  v = sqrt(2 g H)
  2) Pipa yang menyempit   -> Persamaan Kontinuitas + Bernoulli

Cara menjalankan:
  - Komputer / terminal :  python simulasi_fluida.py
  - Google Colab        :  %run simulasi_fluida.py
Tekan ENTER tanpa mengetik apa pun untuk memakai nilai bawaan (default).
"""
import os
import sys

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, PathPatch, Rectangle
from matplotlib.path import Path
from matplotlib.widgets import Button, Slider

G_BUMI = 9.8                      # percepatan gravitasi Bumi (m/s^2)
FPS = 15                          # kecepatan animasi saat disimpan sebagai GIF

# ---------------------------------------------------------------------
# WARNA TERMINAL (tanpa library tambahan; otomatis mati kalau tidak didukung)
# ---------------------------------------------------------------------
if os.name == "nt":
    os.system("")                 # mengaktifkan kode warna di terminal Windows
_KODE = {"biru": "38;5;81", "oranye": "1;38;5;209", "hijau": "38;5;114",
         "merah": "1;38;5;203", "abu": "38;5;245", "tebal": "1", "kuning": "38;5;221"}
_WARNA = False                    # diatur ulang di main()


def c(teks, *gaya):
    """Bungkus teks dengan warna terminal (kalau warna aktif)."""
    if not _WARNA:
        return str(teks)
    return f"\033[{';'.join(_KODE[g] for g in gaya)}m{teks}\033[0m"


def _bisa_unicode():
    try:
        "█═".encode(sys.stdout.encoding or "ascii")
        return True
    except (UnicodeEncodeError, LookupError):
        return False


def _bar(nilai, maks, lebar=26):
    """Batang teks kecil, misalnya  ██████░░░░ , untuk membandingkan angka."""
    penuh, kosong = ("█", "░") if _bisa_unicode() else ("#", ".")
    n = int(round(lebar * max(0.0, min(1.0, nilai / maks)))) if maks > 0 else 0
    return penuh * n + kosong * (lebar - n)


def _judul(teks):
    garis = "═" if _bisa_unicode() else "="
    print("\n" + c(garis * 4 + f" {teks} " + garis * (46 - len(teks)), "biru", "tebal"))


def _baris(label, nilai, satuan="", gaya="oranye"):
    print(f"  {c(label.ljust(30), 'abu')}{c(nilai, gaya)} {c(satuan, 'abu')}")


# ---------------------------------------------------------------------
# BAGIAN 1 : INPUT DARI PENGGUNA
# ---------------------------------------------------------------------
def _tanya(prompt):
    """input() dengan warna. Colab/Jupyter menampilkan kode warna di dalam prompt
    input() sebagai teks mentah, jadi teksnya dicetak dulu lalu input() dipanggil kosong."""
    print(prompt, end="", flush=True)
    return input()


def minta_angka(label, default, batas_bawah=None, batas_atas=None, satuan=""):
    """Minta satu angka dari pengguna. Ulangi terus sampai valid.
    - ENTER kosong  -> pakai nilai default
    - koma desimal (2,5) otomatis dianggap titik (2.5)
    - angka harus LEBIH BESAR dari batas_bawah dan tidak lebih dari batas_atas
    """
    while True:
        teks = _tanya(f"  {c(label, 'biru')} {c(f'[{default}]', 'abu')} {c(satuan, 'abu')}: ").strip().replace(",", ".")
        if teks == "":
            return float(default)
        try:
            nilai = float(teks)
        except ValueError:
            print(c("   ! Masukkan angka saja ya (contoh: 2.5).", "merah"))
            continue
        if nilai != nilai or nilai in (float("inf"), float("-inf")):
            print(c("   ! Masukkan angka biasa, bukan nan atau inf.", "merah"))
            continue
        if batas_bawah is not None and nilai <= batas_bawah:
            print(c(f"   ! Nilainya harus lebih besar dari {batas_bawah}.", "merah"))
            continue
        if batas_atas is not None and nilai > batas_atas:
            print(c(f"   ! Nilainya maksimal {batas_atas}.", "merah"))
            continue
        return nilai


def input_tangki():
    _judul("DATA TANGKI BOCOR  (ENTER = nilai bawaan)")
    H0 = minta_angka("Tinggi air di atas lubang", 2.2, 0, 50, "m")
    y0 = minta_angka("Tinggi lubang dari tanah ", 0.6, 0, 50, "m")
    g = minta_angka("Percepatan gravitasi (Bumi 9.8, Bulan 1.62)", G_BUMI, 0, 30, "m/s^2")
    while True:
        d_cm = minta_angka("Diameter lubang", 8, 0, 100, "cm")
        A = minta_angka("Luas penampang tangki", 1.0, 0, 1000, "m^2")
        a = np.pi * (d_cm / 100 / 2) ** 2
        if a < A:
            break
        print(c("   ! Lubang tidak boleh lebih besar dari tangkinya. Isi ulang diameter dan luas tangki.", "merah"))
    if a / A > 0.1:
        print(c("   (Perhatian: lubang cukup besar dibanding tangki, hasil Torricelli kurang akurat.)", "kuning"))
    return dict(H0=H0, y0=y0, d=d_cm / 100, A=A, g=g)


def input_pipa():
    _judul("DATA PIPA MENYEMPIT  (ENTER = nilai bawaan)")
    P1 = minta_angka("Tekanan awal (di bagian lebar)", 150, 0, 10000, "kPa")
    v1 = minta_angka("Kecepatan awal (di bagian lebar)", 2, 0, 50, "m/s")
    rho = minta_angka("Massa jenis fluida (air 1000, minyak ~800)", 1000, 0, 20000, "kg/m^3")
    r1 = minta_angka("Jari-jari pipa bagian lebar", 8, 0, 100, "cm")
    while True:
        r2 = minta_angka("Jari-jari pipa bagian tersempit", 3.5, 0, 100, "cm")
        if r2 < r1 and r2 >= 0.1 * r1:
            break
        print(f"   ! Harus lebih kecil dari {r1} cm dan minimal {0.1 * r1:.2g} cm (10% dari bagian lebar).")
    return dict(P1_kpa=P1, v1=v1, r1=r1 / 100, r2=r2 / 100, rho=rho)


# ---------------------------------------------------------------------
# BAGIAN 2 : PERHITUNGAN FISIKA
# ---------------------------------------------------------------------
def hitung_tangki(H0, y0, d, A, g):
    a = np.pi * (d / 2) ** 2                       # luas lubang
    v0 = np.sqrt(2 * g * H0)                       # Torricelli
    return dict(a=a, v0=v0, Q0=a * v0, R0=2 * np.sqrt(H0 * y0),
                t_habis=(A / a) * np.sqrt(2 * H0 / g))


def profil_pipa(P1_kpa, v1, r1, r2, rho, L=4.0):
    """Mengembalikan fungsi jari-jari r(x), kecepatan v(x), tekanan P(x)."""
    P1 = P1_kpa * 1000
    r = lambda x: r1 - (r1 - r2) * np.exp(-((x - L / 2) ** 2) / 0.35)
    v = lambda x: v1 * r1 ** 2 / r(x) ** 2                         # kontinuitas
    P = lambda x: P1 + 0.5 * rho * (v1 ** 2 - v(x) ** 2)           # Bernoulli
    return r, v, P


def ringkasan_tangki(p):
    h = hitung_tangki(**p)
    _judul("HASIL: TANGKI BOCOR")
    _baris("Kecepatan air keluar (awal)", f"{h['v0']:.2f}", "m/s")
    _baris("Debit awal", f"{h['Q0'] * 1000:.1f}", "liter/detik")
    _baris("Jangkauan pancaran (awal)", f"{h['R0']:.2f}", "m")
    _baris("Air turun sampai lubang", f"{h['t_habis']:.0f}", f"detik ({h['t_habis'] / 60:.1f} menit)")


def ringkasan_pipa(p):
    r, v, P = profil_pipa(**p)
    v2, P2 = v(2.0), P(2.0) / 1000
    _judul("HASIL: PIPA MENYEMPIT")
    _baris("Perbandingan luas penampang", f"{(p['r1'] / p['r2']) ** 2:.2f}", "kali lebih kecil di bagian sempit")
    _baris("Kecepatan di bagian lebar", f"{p['v1']:.2f}", "m/s")
    print("    " + c(_bar(p["v1"], v2), "hijau"))
    _baris("Kecepatan di bagian sempit", f"{v2:.2f}", "m/s")
    print("    " + c(_bar(v2, v2), "oranye"))
    ada_minus = P2 < 0
    _baris("Tekanan di bagian lebar", f"{p['P1_kpa']:.1f}", "kPa")
    print("    " + c(_bar(p["P1_kpa"], p["P1_kpa"]), "hijau"))
    _baris("Tekanan di bagian sempit", f"{P2:.1f}", "kPa", "merah" if ada_minus else "oranye")
    print("    " + c(_bar(max(P2, 0), p["P1_kpa"]), "merah" if ada_minus else "oranye"))
    if ada_minus:
        print(c("\n  ! PERINGATAN: tekanan bernilai negatif. Di dunia nyata fluida akan menguap (kavitasi),", "merah"))
        print(c("    jadi model Bernoulli tidak lagi berlaku untuk angka seperti ini.", "merah"))


def input_silinder():
    _judul("DATA ALIRAN MELEWATI SILINDER  (ENTER = nilai bawaan)")
    U = minta_angka("Kecepatan aliran jauh dari silinder (U)", 3, 0, 30, "m/s")
    R = minta_angka("Jari-jari silinder", 10, 0, 100, "cm")
    rho = minta_angka("Massa jenis fluida (air 1000, udara 1.2)", 1000, 0, 20000, "kg/m^3")
    P = minta_angka("Tekanan aliran jauh dari silinder (P tak hingga)", 101.3, 0, 2000, "kPa")
    return dict(U=U, R=R / 100, rho=rho, Pinf_kpa=P)


def hitung_silinder(U, rho, Pinf_kpa):
    q = 0.5 * rho * U ** 2                           # tekanan dinamis
    return dict(q=q, P_depan=Pinf_kpa + q / 1000, P_min=Pinf_kpa - 3 * q / 1000, v_maks=2 * U)


def medan_silinder(x, y, U, R, rho, Pinf):
    """Kecepatan (u, v) dan tekanan P di titik (x, y): aliran ideal melewati silinder."""
    r2 = x * x + y * y + 1e-12
    u = U * (1 - R ** 2 * (x * x - y * y) / r2 ** 2)
    v = -2 * U * R ** 2 * x * y / r2 ** 2
    return u, v, Pinf + 0.5 * rho * (U ** 2 - u ** 2 - v ** 2)          # Bernoulli


def ringkasan_silinder(p):
    h = hitung_silinder(p["U"], p["rho"], p["Pinf_kpa"])
    _judul("HASIL: ALIRAN MELEWATI SILINDER")
    _baris("Kecepatan aliran jauh (U)", f"{p['U']:.2f}", "m/s")
    print("    " + c(_bar(p["U"], h["v_maks"]), "hijau"))
    _baris("Kecepatan maksimum (2U)", f"{h['v_maks']:.2f}", "m/s")
    print("    " + c(_bar(h["v_maks"], h["v_maks"]), "oranye"))
    _baris("Tekanan titik depan", f"{h['P_depan']:.1f}", "kPa")
    ada_minus = h["P_min"] < 0
    _baris("Tekanan terendah (sisi)", f"{h['P_min']:.1f}", "kPa", "merah" if ada_minus else "oranye")
    if ada_minus:
        print(c("\n  ! PERINGATAN: tekanan terendah negatif, di dunia nyata terjadi kavitasi.", "merah"))


# ---------------------------------------------------------------------
# BAGIAN 3 : ANIMASI (tema buku catatan: kertas krem, tinta hitam, warna = besaran fisika)
# ---------------------------------------------------------------------
BG, PANEL, TEKS, GARIS = "#F3ECDC", "#FFFAEE", "#1C1A16", "#1C1A16"      # kertas krem, tinta hitam
BIRU, ORANYE, SOFT, DINDING = "#1F4FE0", "#EE4B2B", "#6A6355", "#1C1A16"
SOROT, GRID, TANAH = "#FFE14D", "#E3D8BC", "#D9CFB6"                      # stabilo kuning, garis kotak, tanah
AIR = LinearSegmentedColormap.from_list("air", ["#C4D3FF", "#7197F7", "#2F55D6"])
TEKAN = LinearSegmentedColormap.from_list("tekan", ["#E4EAFF", "#7197F7", "#2F55D6"])


def _tema():
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": PANEL, "savefig.facecolor": BG,
        "axes.edgecolor": GARIS, "axes.linewidth": 2.0, "axes.labelcolor": TEKS, "axes.titlecolor": TEKS,
        "xtick.color": SOFT, "ytick.color": SOFT, "text.color": TEKS,
        "grid.color": GRID, "grid.alpha": 1.0, "grid.linewidth": 0.9, "axes.grid": True,
        "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "font.size": 10, "font.family": ["DejaVu Sans"],
    })


def _slider(fig, kotak, label, lo, hi, nilai):
    ax = fig.add_axes(kotak, facecolor=PANEL)
    s = Slider(ax, label, lo, hi, valinit=nilai, color=BIRU, initcolor="none")
    s.label.set_color(TEKS); s.valtext.set_color(ORANYE)
    return s


def _kontrol(fig, S, ulang, y=0.03):
    """Tombol Jeda / Ulang, slider kecepatan, dan tombol spasi untuk jeda."""
    bp = Button(fig.add_axes((0.68, y, 0.10, 0.045)), "Jeda", color=PANEL, hovercolor=SOROT)
    br = Button(fig.add_axes((0.80, y, 0.10, 0.045)), "Ulang", color=PANEL, hovercolor=SOROT)
    for b in (bp, br):
        b.label.set_color(TEKS)
    sp = _slider(fig, (0.68, y + 0.06, 0.25, 0.03), "Kecepatan ×", 0.2, 3.0, 1.0)

    def jeda(_=None):
        S["jeda"] = not S["jeda"]
        bp.label.set_text("Main" if S["jeda"] else "Jeda")
        fig.canvas.draw_idle()

    def reset(_=None):
        S["jam"] = 0.0
        ulang()
        fig.canvas.draw_idle()

    bp.on_clicked(jeda); br.on_clicked(reset)
    sp.on_changed(lambda v: S.__setitem__("kec", v))
    fig.canvas.mpl_connect("key_press_event", lambda e: jeda() if e.key == " " else None)
    fig._kontrol = (bp, br, sp)                              # jaga supaya tidak dihapus Python


def _maju(S, k, interaktif):
    """Jam animasi dan pengali langkah (0 saat dijeda, sesuai slider kecepatan)."""
    if not interaktif:
        S["jam"] = float(k)
        return S["jam"], 1.0
    langkah = 0.0 if S["jeda"] else S["kec"]
    S["jam"] += langkah
    return S["jam"], langkah


def _piksel(ax, x, y, ev):
    """Jarak (dalam piksel) antara titik data (x, y) dan kursor mouse."""
    px_, py_ = ax.transData.transform((x, y))
    return float(np.hypot(px_ - ev.x, py_ - ev.y))


def _data(ax, ev):
    return ax.transData.inverted().transform((ev.x, ev.y))


def _alat_aktif(fig):
    """True kalau tombol zoom/geser di toolbar sedang dipakai (jangan ganggu)."""
    try:
        return bool(fig.canvas.toolbar.mode)
    except AttributeError:
        return False


def _hapus(art):
    try:
        art.remove()
    except (AttributeError, NotImplementedError):
        for bagian in getattr(art, "collections", []):
            bagian.remove()


def _baru(S):
    S.update(jeda=False, jam=0.0, kec=1.0)
    return S


def animasi_tangki(H0, y0, d, A, g, interaktif=False):
    _tema()
    S = _baru(dict(H0=H0, y0=y0, d=d, A=A, g=g))
    N = 110
    Hcap = H0 * 1.6 if interaktif else H0                  # batas gambar kalau slider dipakai
    ycap = y0 * 1.8 if interaktif else y0
    lebar = 1.6
    atas = ycap + Hcap + 0.3
    Rmaks = 2 * np.sqrt(Hcap * ycap)

    fig = plt.figure(figsize=(12, 6.6 if interaktif else 5.4), dpi=65)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.7, 1], left=0.06, right=0.98, top=0.92,
                          bottom=0.25 if interaktif else 0.1, hspace=0.55, wspace=0.22)
    axT = fig.add_subplot(gs[:, 0]); axH = fig.add_subplot(gs[0, 1]); axV = fig.add_subplot(gs[1, 1])
    axT.set_xlim(-lebar - 0.3, max(Rmaks + 0.8, 2.6)); axT.set_ylim(-0.25, atas + 0.1)
    axT.set_aspect("equal", adjustable="box"); axT.grid(False)
    axT.set_xlabel("x (m)"); axT.set_ylabel("y (m)")
    axT.set_title("Tangki bocor: air memancar dari lubang")
    axH.set_title("Tinggi air H(t)"); axH.set_ylabel("H (m)")
    axV.set_title("Kecepatan keluar v(t)"); axV.set_ylabel("v (m/s)"); axV.set_xlabel("Waktu (detik)")

    # --- bagian bergerak (dibuat sekali)
    air = Rectangle((-lebar, 0), lebar, 1, fc="none", ec="none"); axT.add_patch(air)
    grad = axT.imshow(np.linspace(0, 1, 64)[:, None], cmap=AIR, aspect="auto",
                      extent=(-lebar, 0, 0, 1), zorder=1, alpha=0.95)
    grad.set_clip_path(air)
    permukaan, = axT.plot([], [], color=BIRU, lw=2.5, zorder=3)
    rng = np.random.default_rng(3)
    K = 60
    pos = np.c_[rng.uniform(-lebar + 0.05, -0.05, K), rng.uniform(0.05, 1.0, K)]
    partikel = axT.scatter(pos[:, 0], pos[:, 1], s=10, c="white", alpha=0.55, zorder=2)
    jet_glow, = axT.plot([], [], color=BIRU, lw=11, alpha=0.22, zorder=2, solid_capstyle="round")
    jet, = axT.plot([], [], color=BIRU, lw=3, zorder=3, solid_capstyle="round")
    tetes = axT.scatter([], [], s=30, c=[], cmap="cool", vmin=0, vmax=1, zorder=4)
    cincin = Circle((0, 0), 0.01, fc="none", ec=ORANYE, lw=2, zorder=4); axT.add_patch(cincin)
    jatuh, = axT.plot([], [], "v", color=ORANYE, ms=11, zorder=5)
    knob = Circle((-lebar / 2, 1), 0.08, fc="white", ec=ORANYE, lw=2.5, zorder=8, visible=interaktif)
    axT.add_patch(knob)
    tip = axT.text(0, 0, "", color=TEKS, fontsize=9, family="monospace", zorder=9, visible=False,
                   bbox=dict(boxstyle="round,pad=0.4", fc=BG, ec=ORANYE, alpha=0.95))
    info = axT.text(0.985, 0.97, "", transform=axT.transAxes, va="top", ha="right", family="monospace",
                    color=TEKS, bbox=dict(boxstyle="round,pad=0.5", fc=BG, ec=BIRU, alpha=0.92), zorder=6)
    gH, = axH.plot([], [], color=BIRU, lw=3); tH, = axH.plot([], [], "o", color=ORANYE, ms=9)
    gV, = axV.plot([], [], color=ORANYE, lw=3); tV, = axV.plot([], [], "o", color=BIRU, ms=9)
    statik = []

    def rebuild(*_):
        for art in statik:
            art.remove()
        statik.clear()
        h = hitung_tangki(S["H0"], S["y0"], S["d"], S["A"], S["g"])
        S["h"] = h
        S["t"] = np.linspace(0, h["t_habis"] * 0.999, N)
        S["Harr"] = (np.sqrt(S["H0"]) - (h["a"] / S["A"]) * np.sqrt(S["g"] / 2) * S["t"]) ** 2
        y0_, H0_ = S["y0"], S["H0"]
        celah = min(max(S["d"] / 2, 0.03), y0_ * 0.9)
        statik.append(axT.add_patch(Rectangle((-lebar - 1, -0.25), 40, 0.25, color=TANAH, zorder=0)))
        statik.append(axT.add_patch(Rectangle((0, -0.08), h["R0"], 0.08, color=ORANYE, zorder=1)))
        kw = dict(color=DINDING, lw=6, solid_capstyle="round", zorder=5)
        statik.extend(axT.plot([-lebar, -lebar, 0], [atas, 0, 0], **kw))
        statik.extend(axT.plot([0, 0], [0, y0_ - celah], **kw))
        statik.extend(axT.plot([0, 0], [y0_ + celah, atas], **kw))
        if interaktif:                                         # pegangan lubang (bisa diseret)
            statik.append(axT.add_patch(Circle((0, y0_), 0.08, fc=ORANYE, ec=TEKS, lw=2.5, zorder=8)))
        statik.append(axT.text(h["R0"] / 2, -0.2, f"R = {h['R0']:.2f} m", color=ORANYE, ha="center",
                               va="center", fontsize=10, fontweight="bold", zorder=5))
        t, Harr = S["t"], S["Harr"]
        statik.extend(axH.plot(t, Harr, color=SOFT, lw=1, alpha=0.45))
        statik.append(axH.fill_between(t, Harr, color=BIRU, alpha=0.12))
        varr = np.sqrt(2 * S["g"] * Harr)
        statik.extend(axV.plot(t, varr, color=SOFT, lw=1, alpha=0.45))
        statik.append(axV.fill_between(t, varr, color=ORANYE, alpha=0.12))
        axH.set_xlim(0, t[-1]); axH.set_ylim(0, Hcap * 1.05)
        axV.set_xlim(0, t[-1]); axV.set_ylim(0, np.sqrt(2 * S["g"] * Hcap) * 1.1)
        pos[:, 1] = np.minimum(pos[:, 1], y0_ + H0_ - 0.05)
        fig.canvas.draw_idle()

    def update(k):
        k, langkah = _maju(S, k, interaktif)
        i = int(k) % N
        h, t, Harr = S["h"], S["t"], S["Harr"]
        y0_, g_ = S["y0"], S["g"]
        H = Harr[i]; v = np.sqrt(2 * g_ * H); R = 2 * np.sqrt(H * y0_); tf = np.sqrt(2 * y0_ / g_)
        puncak = y0_ + H
        knob.center = (-lebar / 2, puncak)
        air.set_height(puncak); grad.set_extent((-lebar, 0, 0, puncak)); grad.set_clip_path(air)
        xs = np.linspace(-lebar, 0, 40)
        permukaan.set_data(xs, puncak + 0.025 * np.sin(xs * 7 - k * 0.5))
        # partikel di dalam tangki mengalir menuju lubang
        arah = np.array([0.0, y0_]) - pos
        jarak = np.linalg.norm(arah, axis=1) + 1e-9
        pos[:] = pos + arah / jarak[:, None] * (0.015 + 0.01 * v) * (1 + 0.5 / (jarak[:, None] + 0.3)) * langkah
        lahir = (jarak < 0.12) | (pos[:, 1] > puncak - 0.04)
        pos[lahir, 0] = rng.uniform(-lebar + 0.05, -0.05, lahir.sum())
        pos[lahir, 1] = rng.uniform(0.05, max(puncak - 0.08, 0.06), lahir.sum())
        partikel.set_offsets(pos)
        # pancuran
        tt = np.linspace(0, tf, 60)
        jet.set_data(v * tt, y0_ - 0.5 * g_ * tt ** 2); jet_glow.set_data(v * tt, y0_ - 0.5 * g_ * tt ** 2)
        ph = (k * 0.07 + np.arange(8) / 8) % 1
        tetes.set_offsets(np.c_[v * ph * tf, y0_ - 0.5 * g_ * (ph * tf) ** 2]); tetes.set_array(ph)
        jatuh.set_data([R], [0.0])
        fase = (k * 0.08) % 1
        cincin.set_center((R, 0)); cincin.set_radius(0.03 + 0.25 * fase); cincin.set_alpha(1 - fase)
        info.set_text(f"t = {t[i]:6.1f} s\nH = {H:5.2f} m\nv = {v:5.2f} m/s\n"
                      f"Q = {h['a'] * v * 1000:5.2f} L/s\nR = {R:5.2f} m")
        gH.set_data(t[:i + 1], Harr[:i + 1]); tH.set_data([t[i]], [H])
        gV.set_data(t[:i + 1], np.sqrt(2 * g_ * Harr[:i + 1])); tV.set_data([t[i]], [v])

    if interaktif:
        sl = [_slider(fig, (0.20, 0.13, 0.25, 0.03), "Tinggi air H₀ (m)", 0.2, Hcap, H0),
              _slider(fig, (0.20, 0.08, 0.25, 0.03), "Tinggi lubang y₀ (m)", 0.2, ycap, y0),
              _slider(fig, (0.20, 0.03, 0.25, 0.03), "Diameter lubang (cm)", 0.5,
                      min(30, max(d * 200, 10), np.sqrt(0.4 * A / np.pi) * 200), d * 100)]
        sl.append(_slider(fig, (0.68, 0.13, 0.25, 0.03), "Gravitasi g (m/s²)", 1.0, 25, g))

        def ubah(_):
            S["H0"], S["y0"], S["d"], S["g"] = sl[0].val, sl[1].val, sl[2].val / 100, sl[3].val
            rebuild()
        for s in sl:
            s.on_changed(ubah)
        fig._slider_ref = sl                                  # jaga supaya slider tidak hilang
        _kontrol(fig, S, lambda: None)
        fig.text(0.06, 0.004, "Seret titik oranye (lubang) atau titik putih (permukaan air). "
                 "Arahkan kursor ke air atau pancuran untuk melihat nilainya. Spasi = jeda.",
                 color=SOFT, fontsize=9)
        seret = {"apa": None}

        def sembunyi():
            if tip.get_visible():
                tip.set_visible(False)
                fig.canvas.draw_idle()

        def tekan(ev):
            if _alat_aktif(fig) or ev.button != 1 or ev.inaxes is not axT:
                return
            puncak = S["y0"] + S["Harr"][int(S["jam"]) % N]
            if _piksel(axT, 0, S["y0"], ev) < 16:
                seret["apa"] = "lubang"
            elif _piksel(axT, -lebar / 2, puncak, ev) < 16:
                seret["apa"] = "air"

        def gerak(ev):
            if ev.x is None:
                return
            x, y = _data(axT, ev)
            if seret["apa"] == "lubang":
                sl[1].set_val(min(max(y, sl[1].valmin), sl[1].valmax))
                sembunyi()
            elif seret["apa"] == "air":
                S["jam"] = 0.0
                sl[0].set_val(min(max(y - S["y0"], sl[0].valmin), sl[0].valmax))
                sembunyi()
            elif ev.inaxes is axT:
                H = S["Harr"][int(S["jam"]) % N]
                g_, y0_ = S["g"], S["y0"]
                v = np.sqrt(2 * g_ * H)
                tt = np.linspace(0, np.sqrt(2 * y0_ / g_), 80)
                jx, jy = v * tt, y0_ - 0.5 * g_ * tt ** 2
                dekat = np.hypot(jx - x, jy - y)
                j = int(np.argmin(dekat))
                if dekat[j] < 0.12:
                    vy = g_ * tt[j]
                    tip.set_text(f"Pancuran\n|v| = {np.hypot(v, vy):.2f} m/s\nvx = {v:.2f}  vy = {-vy:.2f}")
                    tip.set_position((jx[j] + 0.12, jy[j] + 0.18)); tip.set_visible(True)
                elif -lebar < x < 0 and 0 < y < y0_ + H:
                    dalam = y0_ + H - y
                    tip.set_text(f"Kedalaman {dalam:.2f} m\nP ukur = ρgh\n= {1000 * g_ * dalam / 1000:.1f} kPa")
                    tip.set_position((x + 0.1, y + 0.1)); tip.set_visible(True)
                else:
                    tip.set_visible(False)
                fig.canvas.draw_idle()
            else:
                sembunyi()

        def lepas(ev):
            seret["apa"] = None

        for nama, fn in (("button_press_event", tekan), ("motion_notify_event", gerak),
                         ("button_release_event", lepas), ("axes_leave_event", lambda e: sembunyi())):
            fig.canvas.mpl_connect(nama, fn)

    rebuild()
    fig._S, fig._rebuild = S, rebuild                         # dipakai untuk pengujian
    return fig, FuncAnimation(fig, update, frames=N, interval=60, blit=False)


def animasi_pipa(P1_kpa, v1, r1, r2, rho, interaktif=False):
    _tema()
    L = 4.0
    S = _baru(dict(P1=P1_kpa, v1=v1, r1=r1, r2=r2, rho=rho))
    rng = np.random.default_rng(1)
    Np = 90
    px = rng.uniform(0, L, Np)                              # posisi x tiap partikel
    pf = rng.uniform(-0.9, 0.9, Np); pf[0] = 0.0            # posisi relatif terhadap jari-jari
    xs = np.linspace(0, L, 400)
    ymaks = 1.25 * r1

    fig = plt.figure(figsize=(11, 8.2 if interaktif else 7.4), dpi=65)
    gs = fig.add_gridspec(3, 2, width_ratios=[40, 1], height_ratios=[1.5, 1, 1], left=0.07, right=0.97,
                          top=0.93, bottom=0.25 if interaktif else 0.09, hspace=0.35, wspace=0.03)
    ax0 = fig.add_subplot(gs[0, 0]); ax1 = fig.add_subplot(gs[1, 0], sharex=ax0)
    ax2 = fig.add_subplot(gs[2, 0], sharex=ax0); cax = fig.add_subplot(gs[0, 1])
    for a in (fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[2, 1])):
        a.axis("off")
    ax0.set_title("Partikel air di pipa: warna = kecepatan, latar = tekanan (biru tua = tekanan tinggi)")
    ax0.set_ylim(-ymaks, ymaks); ax0.set_ylabel("Jari-jari (m)"); ax0.grid(False)
    ax1.set_ylabel("v (m/s)"); ax2.set_ylabel("P (kPa)"); ax2.set_xlabel("Posisi x (m)")
    ax1.set_title("Kecepatan v(x): kontinuitas"); ax2.set_title("Tekanan P(x): Bernoulli")
    ax0.set_xlim(0, L)

    sc = ax0.scatter(px, pf * r1, c=px, cmap="turbo", vmin=0, vmax=1, s=38, zorder=4,
                     edgecolors="white", linewidths=0.3)
    cbar = fig.colorbar(sc, cax=cax); cbar.set_label("v (m/s)"); cbar.outline.set_edgecolor(GARIS)
    tracer, = ax0.plot([], [], "o", color="white", ms=13, zorder=5, mec=ORANYE, mew=3)
    dv, = ax1.plot([], [], "o", color="white", ms=10, mec=ORANYE, mew=2.5, zorder=5)
    dP, = ax2.plot([], [], "o", color="white", ms=10, mec=BIRU, mew=2.5, zorder=5)
    info = ax1.text(0.02, 0.82, "", transform=ax1.transAxes, family="monospace", color=TEKS,
                    bbox=dict(boxstyle="round,pad=0.4", fc=BG, ec=BIRU, alpha=0.92))
    kav = ax0.text(0.5, 0.88, "", transform=ax0.transAxes, ha="center", va="center", color="white",
                   fontsize=15, fontweight="bold", bbox=dict(boxstyle="round,pad=0.4", fc="#C0392B", ec="none"),
                   zorder=7)
    grip, = ax0.plot([], [], "o", ms=14, color=ORANYE, mec=TEKS, mew=2.5, zorder=8, visible=interaktif)
    garis = [a.axvline(0, color=TEKS, lw=1.2, alpha=0.5, zorder=6, visible=False) for a in (ax0, ax1, ax2)]
    tip = ax0.text(0, 0, "", color=TEKS, fontsize=9, family="monospace", zorder=9, visible=False,
                   bbox=dict(boxstyle="round,pad=0.4", fc=BG, ec=ORANYE, alpha=0.95))
    statik = []

    def fungsi():
        return profil_pipa(S["P1"], S["v1"], S["r1"], S["r2"], S["rho"], L)

    def rebuild(*_):
        for art in statik:
            art.remove()
        statik.clear()
        r, v, P = fungsi()
        vx, Px = v(xs), P(xs) / 1000
        z = np.tile(Px, (2, 1))
        im = ax0.imshow(z, cmap=TEKAN, aspect="auto", extent=(0, L, -ymaks, ymaks), zorder=1,
                        vmin=min(Px.min(), 0) - 0.15 * abs(Px.max()), vmax=Px.max() * 1.05, alpha=0.9)
        statik.append(im)
        # potong gambar tekanan sesuai bentuk pipa
        verts = np.r_[np.c_[xs, r(xs)], np.c_[xs[::-1], -r(xs)[::-1]]]
        tepi = PathPatch(Path(verts), fc="none", ec=DINDING, lw=4, zorder=3); ax0.add_patch(tepi); statik.append(tepi)
        im.set_clip_path(tepi)
        ax0.set_xlim(0, L); ax0.set_ylim(-ymaks, ymaks)
        statik.extend(ax1.plot(xs, vx, color=ORANYE, lw=2.5))
        statik.append(ax1.fill_between(xs, vx, color=ORANYE, alpha=0.15))
        statik.extend(ax2.plot(xs, Px, color=BIRU, lw=2.5))
        statik.append(ax2.fill_between(xs, Px, color=BIRU, alpha=0.15))
        if Px.min() < 0:
            statik.append(ax2.axhline(0, color="#FF5C5C", ls="--", lw=1.5))
            statik.append(ax2.fill_between(xs, Px, where=Px < 0, color="#FF5C5C", alpha=0.45))
        ax1.set_ylim(0, vx.max() * 1.25)
        sisi = 0.1 * (Px.max() - Px.min() + 1)
        ax2.set_ylim(Px.min() - sisi, Px.max() + sisi)
        sc.set_clim(S["v1"], max(vx.max(), S["v1"] + 1e-6))
        kav.set_text("⚠ KAVITASI: tekanan negatif" if Px.min() < 0 else "")
        grip.set_data([L / 2, L / 2], [S["r2"], -S["r2"]])
        fig.canvas.draw_idle()

    def ulang():
        px[:] = rng.uniform(0, L, Np); px[0] = 0.0

    def update(k):
        k, langkah = _maju(S, k, interaktif)
        r, v, P = fungsi()
        dt = min(0.025 / S["v1"], 0.15 / v(L / 2)) * langkah
        px[:] = px + v(px) * dt                             # tiap partikel bergerak sesuai v lokal
        px[:] = np.where(px > L, px - L, px)                # keluar kanan -> masuk lagi dari kiri
        sc.set_offsets(np.c_[px, pf * r(px)]); sc.set_array(v(px))
        xt = px[0]
        tracer.set_data([xt], [0]); dv.set_data([xt], [v(xt)]); dP.set_data([xt], [P(xt) / 1000])
        info.set_text(f"x = {xt:4.2f} m   v = {v(xt):5.2f} m/s   P = {P(xt) / 1000:6.1f} kPa")

    if interaktif:
        sl = [_slider(fig, (0.22, 0.14, 0.25, 0.03), "Jari-jari sempit (cm)", r1 * 10, r1 * 99, r2 * 100),
              _slider(fig, (0.22, 0.09, 0.25, 0.03), "Kecepatan awal v₁ (m/s)", 0.2, max(v1 * 2, 6), v1),
              _slider(fig, (0.22, 0.04, 0.25, 0.03), "Tekanan awal P₁ (kPa)", 20, max(P1_kpa * 2, 300), P1_kpa)]
        sl.append(_slider(fig, (0.68, 0.14, 0.25, 0.03), "Massa jenis ρ (kg/m³)", 500, 14000, rho))

        def ubah(_):
            S["r2"], S["v1"], S["P1"], S["rho"] = sl[0].val / 100, sl[1].val, sl[2].val, sl[3].val
            rebuild()
        for s in sl:
            s.on_changed(ubah)
        fig._slider_ref = sl
        _kontrol(fig, S, ulang)
        fig.text(0.07, 0.004, "Seret dua titik oranye di bagian sempit untuk mengubah pipa. "
                 "Arahkan kursor ke pipa atau grafik untuk melihat nilainya. Spasi = jeda.",
                 color=SOFT, fontsize=9)
        seret = {"ya": False}

        def sembunyi():
            if tip.get_visible():
                tip.set_visible(False)
                for gl in garis:
                    gl.set_visible(False)
                fig.canvas.draw_idle()

        def tekan(ev):
            if _alat_aktif(fig) or ev.button != 1 or ev.inaxes is not ax0:
                return
            if min(_piksel(ax0, L / 2, S["r2"], ev), _piksel(ax0, L / 2, -S["r2"], ev)) < 18:
                seret["ya"] = True

        def gerak(ev):
            if ev.x is None:
                return
            if seret["ya"]:
                y = _data(ax0, ev)[1]
                sl[0].set_val(min(max(abs(y) * 100, sl[0].valmin), sl[0].valmax))
                sembunyi()
            elif ev.inaxes in (ax0, ax1, ax2) and ev.xdata is not None and 0 <= ev.xdata <= L:
                x = ev.xdata
                r, v, P = fungsi()
                tip.set_text(f"x = {x:.2f} m\nr = {r(x) * 100:.1f} cm\nv = {v(x):.2f} m/s\nP = {P(x) / 1000:.1f} kPa")
                tip.set_position((x + 0.06 if x < L * 0.75 else x - 0.06, 0))
                tip.set_ha("left" if x < L * 0.75 else "right"); tip.set_va("center")
                for gl in garis:
                    gl.set_xdata([x, x]); gl.set_visible(True)
                tip.set_visible(True)
                fig.canvas.draw_idle()
            else:
                sembunyi()

        def lepas(ev):
            seret["ya"] = False

        for nama, fn in (("button_press_event", tekan), ("motion_notify_event", gerak),
                         ("button_release_event", lepas), ("axes_leave_event", lambda e: sembunyi())):
            fig.canvas.mpl_connect(nama, fn)

    rebuild()
    fig._S, fig._rebuild = S, rebuild
    return fig, FuncAnimation(fig, update, frames=150, interval=40, blit=False)


def animasi_silinder(U, R, rho, Pinf_kpa, interaktif=False):
    _tema()
    S = _baru(dict(U=U, R=R, rho=rho, Pinf=Pinf_kpa * 1000))
    Rmaks = R * 1.8 if interaktif else R
    Dx, Dy = 4.2 * Rmaks, 2.4 * Rmaks
    X, Y = np.meshgrid(np.linspace(-Dx, Dx, 240), np.linspace(-Dy, Dy, 140))
    rng = np.random.default_rng(5)
    Np = 150
    pp = np.c_[rng.uniform(-Dx, Dx, Np), rng.uniform(-Dy, Dy, Np)]
    phi = np.linspace(0, 180, 200)
    peta = TEKAN.copy(); peta.set_bad(PANEL)

    fig = plt.figure(figsize=(12, 6.6 if interaktif else 5.4), dpi=60)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.9, 1], left=0.05, right=0.97, top=0.92,
                          bottom=0.25 if interaktif else 0.1, hspace=0.55, wspace=0.2)
    axC = fig.add_subplot(gs[:, 0]); axP = fig.add_subplot(gs[0, 1]); axS = fig.add_subplot(gs[1, 1])
    axC.set_xlim(-Dx, Dx); axC.set_ylim(-Dy, Dy); axC.set_aspect("equal", adjustable="box"); axC.grid(False)
    axC.set_title("Aliran melewati silinder\n(partikel = kecepatan, latar = tekanan)")
    axC.set_xlabel("x (m)"); axC.set_ylabel("y (m)")
    axP.set_title("Tekanan di permukaan silinder"); axP.set_ylabel("P (kPa)")
    axS.set_title("Kecepatan di permukaan silinder"); axS.set_ylabel("v (m/s)")
    axS.set_xlabel("Sudut dari titik depan (derajat)")

    sc = axC.scatter(pp[:, 0], pp[:, 1], c=np.zeros(Np), cmap="turbo", s=26, zorder=4,
                     edgecolors="white", linewidths=0.3)
    cb = fig.colorbar(sc, ax=axC, fraction=0.03, pad=0.01); cb.set_label("|v| (m/s)")
    cb.outline.set_edgecolor(GARIS)
    mark_c, = axC.plot([], [], "o", ms=12, color="white", mec=ORANYE, mew=3, zorder=7)
    mark_P, = axP.plot([], [], "o", ms=10, color="white", mec=BIRU, mew=2.5, zorder=5)
    mark_S, = axS.plot([], [], "o", ms=10, color="white", mec=ORANYE, mew=2.5, zorder=5)
    info = axC.text(0.985, 0.97, "", transform=axC.transAxes, va="top", ha="right", family="monospace",
                    color=TEKS, bbox=dict(boxstyle="round,pad=0.5", fc=BG, ec=BIRU, alpha=0.92), zorder=8)
    kav = axC.text(0.5, 0.06, "", transform=axC.transAxes, ha="center", va="center", color="white",
                   fontsize=13, fontweight="bold", zorder=9,
                   bbox=dict(boxstyle="round,pad=0.4", fc="#C0392B", ec="none"))
    tip = axC.text(0, 0, "", color=TEKS, fontsize=9, family="monospace", zorder=9, visible=False,
                   bbox=dict(boxstyle="round,pad=0.4", fc=BG, ec=ORANYE, alpha=0.95))
    hover = {"phi": None}
    statik = []

    def rebuild(*_):
        for art in statik:
            _hapus(art)
        statik.clear()
        U_, R_, rho_, Pinf = S["U"], S["R"], S["rho"], S["Pinf"]
        h = hitung_silinder(U_, rho_, Pinf / 1000)
        S["h"] = h
        dalam = X ** 2 + Y ** 2 < R_ ** 2
        _, _, P = medan_silinder(X, Y, U_, R_, rho_, Pinf)
        im = axC.imshow(np.where(dalam, np.nan, P / 1000), extent=(-Dx, Dx, -Dy, Dy), origin="lower",
                        cmap=peta, vmin=h["P_min"], vmax=h["P_depan"], aspect="equal", zorder=1, alpha=0.9)
        statik.append(im)
        psi = np.where(dalam, np.nan, U_ * Y * (1 - R_ ** 2 / (X ** 2 + Y ** 2 + 1e-12)))
        cs = axC.contour(X, Y, psi, levels=np.linspace(-0.95, 0.95, 17) * U_ * Dy, colors=TEKS,
                         linewidths=0.8, alpha=0.25, zorder=2)
        statik.append(cs)
        statik.append(axC.add_patch(Circle((0, 0), R_, fc=TANAH, ec=DINDING, lw=4, zorder=5)))
        if interaktif:
            statik.append(axC.add_patch(Circle((0, R_), 0.09 * Rmaks, fc=ORANYE, ec=TEKS, lw=2.5, zorder=8)))
        axC.set_xlim(-Dx, Dx); axC.set_ylim(-Dy, Dy); axC.set_aspect("equal", adjustable="box")
        sin2 = np.sin(np.radians(phi)) ** 2
        Ps = Pinf / 1000 + 0.5 * rho_ * U_ ** 2 * (1 - 4 * sin2) / 1000
        vs = 2 * U_ * np.sqrt(sin2)
        statik.extend(axP.plot(phi, Ps, color=BIRU, lw=2.5))
        statik.append(axP.fill_between(phi, Ps, Ps.min(), color=BIRU, alpha=0.15))
        statik.extend(axS.plot(phi, vs, color=ORANYE, lw=2.5))
        statik.append(axS.fill_between(phi, vs, color=ORANYE, alpha=0.15))
        if h["P_min"] < 0:
            statik.append(axP.axhline(0, color="#FF5C5C", ls="--", lw=1.5))
        sisi = 0.1 * (h["P_depan"] - h["P_min"] + 1)
        axP.set_xlim(0, 180); axP.set_ylim(min(h["P_min"], 0 if h["P_min"] < 0 else h["P_min"]) - sisi,
                                           h["P_depan"] + sisi)
        axS.set_xlim(0, 180); axS.set_ylim(0, 2 * U_ * 1.2)
        sc.set_clim(0, 2 * U_)
        kav.set_text("⚠ KAVITASI: tekanan negatif" if h["P_min"] < 0 else "")
        fig.canvas.draw_idle()

    def ulang():
        pp[:] = np.c_[rng.uniform(-Dx, Dx, Np), rng.uniform(-Dy, Dy, Np)]

    def update(k):
        k, langkah = _maju(S, k, interaktif)
        U_, R_, rho_, Pinf = S["U"], S["R"], S["rho"], S["Pinf"]
        dt = 0.03 * Rmaks / U_ * langkah
        for _ in range(2):                                   # dua langkah kecil supaya stabil
            u, v, _P = medan_silinder(pp[:, 0], pp[:, 1], U_, R_, rho_, Pinf)
            pp[:, 0] += u * dt; pp[:, 1] += v * dt
        jauh = np.hypot(pp[:, 0], pp[:, 1])
        masuk = jauh < R_ * 1.02                              # jangan menembus silinder
        pp[masuk] *= (R_ * 1.02 / jauh[masuk])[:, None]
        lahir = (pp[:, 0] > Dx) | (np.abs(pp[:, 1]) > Dy)
        pp[lahir, 0] = -Dx
        pp[lahir, 1] = rng.uniform(-Dy, Dy, lahir.sum())
        u, v, _P = medan_silinder(pp[:, 0], pp[:, 1], U_, R_, rho_, Pinf)
        sc.set_offsets(pp); sc.set_array(np.hypot(u, v))
        f = hover["phi"] if hover["phi"] is not None else (k * 1.5) % 180
        rad = np.radians(f)
        q = 0.5 * rho_ * U_ ** 2
        Ps = (Pinf + q * (1 - 4 * np.sin(rad) ** 2)) / 1000
        vs = 2 * U_ * np.sin(rad)
        mark_c.set_data([-R_ * np.cos(rad)], [R_ * np.sin(rad)])
        mark_P.set_data([f], [Ps]); mark_S.set_data([f], [vs])
        info.set_text(f"sudut = {f:5.1f}°\nv     = {vs:5.2f} m/s\nP     = {Ps:6.1f} kPa")

    if interaktif:
        sl = [_slider(fig, (0.20, 0.13, 0.25, 0.03), "Jari-jari silinder (cm)", 2, Rmaks * 100, R * 100),
              _slider(fig, (0.20, 0.08, 0.25, 0.03), "Kecepatan U (m/s)", 0.2, max(U * 2, 6), U),
              _slider(fig, (0.20, 0.03, 0.25, 0.03), "Massa jenis ρ (kg/m³)", 1, 14000, rho),
              _slider(fig, (0.68, 0.13, 0.25, 0.03), "Tekanan P∞ (kPa)", 10, max(Pinf_kpa * 2, 300), Pinf_kpa)]

        def ubah(_):
            S["R"], S["U"], S["rho"], S["Pinf"] = sl[0].val / 100, sl[1].val, sl[2].val, sl[3].val * 1000
            rebuild()
        for s_ in sl:
            s_.on_changed(ubah)
        fig._slider_ref = sl
        _kontrol(fig, S, ulang)
        fig.text(0.05, 0.004, "Seret titik oranye di atas silinder untuk mengubah ukurannya. "
                 "Arahkan kursor ke aliran untuk melihat nilainya. Spasi = jeda.", color=SOFT, fontsize=9)
        seret = {"ya": False}

        def sembunyi():
            if tip.get_visible() or hover["phi"] is not None:
                tip.set_visible(False); hover["phi"] = None
                fig.canvas.draw_idle()

        def tekan(ev):
            if _alat_aktif(fig) or ev.button != 1 or ev.inaxes is not axC:
                return
            if _piksel(axC, 0, S["R"], ev) < 18:
                seret["ya"] = True

        def gerak(ev):
            if ev.x is None:
                return
            x, y = _data(axC, ev)
            if seret["ya"]:
                sl[0].set_val(min(max(np.hypot(x, y) * 100, sl[0].valmin), sl[0].valmax))
                sembunyi()
            elif ev.inaxes is axC and np.hypot(x, y) > S["R"]:
                u, v, P = medan_silinder(x, y, S["U"], S["R"], S["rho"], S["Pinf"])
                tip.set_text(f"x = {x:.2f}  y = {y:.2f} m\n|v| = {np.hypot(u, v):.2f} m/s\nP = {P / 1000:.1f} kPa")
                tip.set_position((x + 0.08 * Rmaks, y + 0.12 * Rmaks)); tip.set_visible(True)
                hover["phi"] = float(np.degrees(np.arctan2(abs(y), -x)))
                fig.canvas.draw_idle()
            else:
                sembunyi()

        def lepas(ev):
            seret["ya"] = False

        for nama, fn in (("button_press_event", tekan), ("motion_notify_event", gerak),
                         ("button_release_event", lepas), ("axes_leave_event", lambda e: sembunyi())):
            fig.canvas.mpl_connect(nama, fn)

    rebuild()
    fig._S, fig._rebuild = S, rebuild
    return fig, FuncAnimation(fig, update, frames=90, interval=40, blit=False)


# ---------------------------------------------------------------------
# BAGIAN 4 : MENAMPILKAN ANIMASI (menyesuaikan tempat program dijalankan)
# ---------------------------------------------------------------------
def _di_notebook():
    try:
        from IPython import get_ipython
        sh = get_ipython()
        return sh is not None and "IPKernelApp" in sh.config      # Jupyter / Google Colab
    except ImportError:
        return False


def _mode():
    if _di_notebook():
        return "notebook"
    if matplotlib.get_backend().lower() in ("agg", "pdf", "svg", "ps", "cairo", "template"):
        return "file"
    return "window"


def tampilkan(fig, anim, nama_file):
    mode = _mode()
    if mode == "notebook":                              # Colab: pemutar animasi (tekan Play)
        from IPython.display import HTML, display
        plt.close(fig)
        print(c("Animasi siap, tekan tombol Play di bawah.", "hijau"))
        display(HTML(anim.to_jshtml()))
    elif mode == "file":
        anim.save(nama_file, writer=PillowWriter(fps=FPS))   # komputer tanpa layar: simpan GIF
        plt.close(fig)
        print(c(f"Tidak ada jendela grafik, animasi disimpan sebagai: {nama_file}", "hijau"))
    else:                                               # komputer biasa: jendela animasi + slider
        print(c("Jendela animasi terbuka: geser slider di bawahnya untuk mengubah angka.", "hijau"))
        print(c("Tutup jendelanya untuk kembali ke menu.", "abu"))
        plt.show()


# ---------------------------------------------------------------------
# BAGIAN 5 : MENU UTAMA
# ---------------------------------------------------------------------
def main():
    global _WARNA
    if os.environ.get("NO_COLOR"):
        _WARNA = False
    else:
        _WARNA = bool(os.environ.get("FORCE_COLOR")) or sys.stdout.isatty() or _di_notebook()
    garis = ("═" if _bisa_unicode() else "=") * 56
    print(c(garis, "biru"))
    print(c("      SIMULASI FLUIDA DINAMIS", "oranye") + c("  -  Fisika Dasar 1", "abu"))
    print(c(garis, "biru"))
    try:
        while True:
            print("\n" + c("MENU", "biru", "tebal"))
            print(f"  {c('1', 'oranye')}  Tangki bocor     {c('(Hukum Torricelli)', 'abu')}")
            print(f"  {c('2', 'oranye')}  Pipa menyempit   {c('(Kontinuitas + Bernoulli)', 'abu')}")
            print(f"  {c('3', 'oranye')}  Aliran melewati silinder  {c('(Bernoulli + tekanan)', 'abu')}")
            print(f"  {c('4', 'oranye')}  Keluar")
            pilihan = _tanya(c("Pilih menu (1/2/3/4): ", "biru")).strip()
            if pilihan == "1":
                p = input_tangki()
                ringkasan_tangki(p)
                tampilkan(*animasi_tangki(**p, interaktif=_mode() == "window"), "hasil_tangki.gif")
            elif pilihan == "2":
                p = input_pipa()
                ringkasan_pipa(p)
                tampilkan(*animasi_pipa(**p, interaktif=_mode() == "window"), "hasil_pipa.gif")
            elif pilihan == "3":
                p = input_silinder()
                ringkasan_silinder(p)
                tampilkan(*animasi_silinder(**p, interaktif=_mode() == "window"), "hasil_silinder.gif")
            elif pilihan == "4":
                break
            else:
                print(c("Pilihan tidak dikenal, ketik 1, 2, 3, atau 4.", "merah"))
    except (EOFError, KeyboardInterrupt):
        print()
    print(c("Terima kasih!", "hijau"))


if __name__ == "__main__":
    main()
