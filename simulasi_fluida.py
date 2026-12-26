"""
SIMULASI FLUIDA DINAMIS
=======================
Tugas Fisika Dasar 1, Kelompok 7.

Tiga simulasi dalam satu jendela:
  1) Pipa menyempit           -> persamaan kontinuitas dan Bernoulli
  2) Tangki bocor             -> hukum Torricelli dan gerak parabola
  3) Aliran melewati silinder -> Bernoulli, tekanan di sekitar benda

Cara menjalankan (Windows, Mac, Linux). Tkinter sudah ikut Python, tidak perlu menginstal apa pun:
    python simulasi_fluida.py

Angka  : geser slider, atau ketik angka di kotak sebelahnya lalu tekan Enter.
Mouse  : seret titik oranye (penyempitan pipa, lubang tangki, ukuran silinder) dan titik putih
         (permukaan air). Arahkan kursor ke air, pancuran, pipa, atau aliran untuk membaca
         kecepatan dan tekanan di titik itu.
Tombol : Spasi = jeda, 1 2 3 = ganti simulasi, R = angka bawaan, A = demo otomatis, H = hitungan,
         F1 = panduan, D = tampilkan FPS di judul jendela, F11 = layar penuh, Esc = tutup panel.
"""
import math
import os
import random
import sys
import time
import tkinter as tk
import tkinter.font as tkfont

# ---------------------------------------------------------------------
# WARNA (tema buku catatan, sama seperti lab web)
# ---------------------------------------------------------------------
BG, PANEL, INK, SOFT = "#F3ECDC", "#FFFAEE", "#1C1A16", "#6A6355"
BIRU, ORANYE, HIJAU, PINK = "#1F4FE0", "#EE4B2B", "#0B8A5A", "#D4247C"
SOROT, GRID, TANAH, MERAH = "#FFE14D", "#E3D8BC", "#D9CFB6", "#C0392B"
RAMP = [(91, 124, 250), (34, 184, 207), (245, 197, 66), (239, 91, 79)]      # biru > cyan > kuning > merah
TEKAN = [(228, 234, 255), (113, 151, 247), (47, 85, 214)]                   # tekanan rendah > tinggi
AIR = [(196, 211, 255), (47, 85, 214)]

G_BUMI = 9.8


DEMO = [("pipa", 0), ("pipa", 1), ("pipa", 2), ("tangki", 0), ("tangki", 1), ("tangki", 2),
        ("sil", 0), ("sil", 1), ("sil", 2)]

PANDUAN = [
    ("k", "Cara pakai"),
    ("t", "\u2022 Geser slider, atau ketik angka di kotaknya lalu tekan Enter."),
    ("t", "\u2022 Seret titik oranye di simulasi: lubang dan permukaan air (tangki), dinding pipa, jari-jari silinder."),
    ("t", "\u2022 Arahkan kursor ke aliran, pancuran, atau pipa untuk membaca kecepatan dan tekanan di titik itu."),
    ("t", "\u2022 Tombol Coba skenario menggeser slider ke contoh siap pakai dan menjelaskannya di bilah kuning."),
    ("t", "\u2022 Tombol Hitungan menampilkan rumus yang sudah diisi angka dari simulasi."),
    ("t", "\u2022 Tombol Demo menjalankan semua skenario berurutan. Sentuh apa saja untuk menghentikannya."),
    ("k", "Tombol keyboard"),
    ("t", "Spasi: jeda        R: angka bawaan"),
    ("t", "1 2 3: ganti simulasi        A: demo otomatis"),
    ("t", "H: hitungan        F1: panduan ini"),
    ("t", "D: tampilkan FPS        F11: layar penuh"),
    ("t", "Esc: tutup panel"),
    ("k", "Tiga simulasi"),
    ("t", "01 Pipa menyempit: kontinuitas dan Bernoulli."),
    ("t", "02 Tangki bocor: Torricelli dan gerak parabola."),
    ("t", "03 Aliran melewati silinder: tekanan di sekitar benda dan kavitasi."),
    ("k", "Tentang"),
    ("t", "Fisika Dasar 1, Kelompok 7"),
    ("t", "Dosen pengampu: ALDO NOVAZNURSYAH COSTRADA, S.Si, M.Si"),
    ("t", "Muhammad Julanda Azizi (2611513021)"),
    ("t", "Sabrina Aulia (2611512025)"),
    ("t", "Nazhifah Zahra Andela (2611513023)"),
    ("t", "Muhammad Daffa' Alfiros (2611511009)"),
    ("t", "Muhammad Faiz Sufy (2611513013)"),
]


def muat_font_bawaan():
    """Pasang font di folder fonts/ (Fraunces, DM Sans, DM Mono) untuk program ini saja. Hanya Windows;
    sistem lain memakai font cadangan yang mirip."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
        for nama in sorted(os.listdir(folder)):
            if nama.lower().endswith((".ttf", ".otf")):
                ctypes.windll.gdi32.AddFontResourceExW(os.path.join(folder, nama), 0x10, 0)   # 0x10 = hanya proses ini
    except Exception:
        pass


def hex_(c):
    return "#%02x%02x%02x" % (int(c[0]), int(c[1]), int(c[2]))


def lerp_ramp(stops, t):
    """Warna di antara beberapa titik warna, t antara 0 dan 1."""
    t = 0.0 if t != t else max(0.0, min(1.0, t))
    pos = t * (len(stops) - 1)
    i = min(int(pos), len(stops) - 2)
    f = pos - i
    a, b = stops[i], stops[i + 1]
    return hex_((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f))


def campur(hex_awal, hex_akhir, f):
    """Campur dua warna heksa (f = 0 warna awal, f = 1 warna akhir)."""
    a = [int(hex_awal[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex_akhir[i:i + 2], 16) for i in (1, 3, 5)]
    return hex_([a[k] + (b[k] - a[k]) * f for k in range(3)])


def n(v, d=2):
    """Angka berkoma desimal (gaya Indonesia): 3,14."""
    s = f"{v:.{d}f}".replace("-", "\u2212")
    return s.replace(".", ",")


def tick_bagus(lo, hi, jumlah=5):
    """Nilai sumbu yang rapi (kelipatan 1, 2, 5)."""
    if hi <= lo:
        return [lo]
    kasar = (hi - lo) / jumlah
    pangkat = 10 ** math.floor(math.log10(kasar))
    for k in (1, 2, 5, 10):
        langkah = k * pangkat
        if langkah >= kasar:
            break
    awal = math.ceil(lo / langkah) * langkah
    hasil, v = [], awal
    while v <= hi + 1e-9:
        hasil.append(round(v, 10))
        v += langkah
    return hasil


# ---------------------------------------------------------------------
# ALAT GAMBAR: pemetaan dunia -> piksel, dan grafik kecil
# ---------------------------------------------------------------------
class Pandang:
    """Memetakan koordinat dunia (meter) ke piksel kanvas."""

    def __init__(self, W, H, xmin, xmax, ymin, ymax, equal=False, ml=58, mr=16, mt=34, mb=38):
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax
        aw, ah = max(W - ml - mr, 40), max(H - mt - mb, 40)
        sx, sy = aw / (xmax - xmin), ah / (ymax - ymin)
        if equal:
            sx = sy = min(sx, sy)
        self.sx, self.sy = sx, sy
        pw, ph = sx * (xmax - xmin), sy * (ymax - ymin)
        self.l = ml + (aw - pw) / 2
        self.t = mt + (ah - ph) / 2
        self.r, self.b = self.l + pw, self.t + ph

    def X(self, x):
        return self.l + (x - self.xmin) * self.sx

    def Y(self, y):
        return self.b - (y - self.ymin) * self.sy

    def x_dari(self, px):
        return self.xmin + (px - self.l) / self.sx

    def y_dari(self, py):
        return self.ymin + (self.b - py) / self.sy


class Plot:
    """Grafik kecil di kanvas grafik: kotak, kisi, kurva, dan penanda yang bergerak."""

    def __init__(self, box, xlim, ylim, judul, xlabel="", ylabel=""):
        self.box, self.xlim, self.ylim = box, xlim, ylim
        self.judul, self.xlabel, self.ylabel = judul, xlabel, ylabel

    def px(self, x):
        l, t, r, b = self.box
        return l + (x - self.xlim[0]) / (self.xlim[1] - self.xlim[0]) * (r - l)

    def py(self, y):
        l, t, r, b = self.box
        return b - (y - self.ylim[0]) / (self.ylim[1] - self.ylim[0]) * (b - t)

    def static(self, c, F):
        l, t, r, b = self.box
        c.create_rectangle(l, t, r, b, fill=PANEL, outline="", tags="gs")
        for v in tick_bagus(*self.xlim, 5):
            x = self.px(v)
            c.create_line(x, t, x, b, fill=GRID, tags="gs")
            c.create_text(x, b + 4, text=n(v, 0 if abs(v) >= 10 or v == int(v) else 1), anchor="n", fill=SOFT,
                          font=F["kecil"], tags="gs")
        for v in tick_bagus(*self.ylim, 4):
            y = self.py(v)
            c.create_line(l, y, r, y, fill=GRID, tags="gs")
            c.create_text(l - 5, y, text=n(v, 0 if abs(v) >= 10 or v == int(v) else 1), anchor="e", fill=SOFT,
                          font=F["kecil"], tags="gs")
        c.create_text(l, t - 8, text=self.judul, anchor="sw", fill=INK, font=F["judul_kecil"], tags="gs")
        if self.xlabel:
            c.create_text((l + r) / 2, b + 29, text=self.xlabel, fill=INK, font=F["kecil"], tags="gs")
        if self.ylabel:
            c.create_text(l - 40, (t + b) / 2, text=self.ylabel, fill=INK, font=F["kecil"], angle=90, tags="gs")

    def kurva(self, c, xs, ys, warna, isi=None, tags="gs"):
        pts = []
        for x, y in zip(xs, ys):
            pts += [self.px(x), self.py(y)]
        if isi:
            dasar = self.py(max(self.ylim[0], min(0, self.ylim[1])) if self.ylim[0] < 0 < self.ylim[1] else self.ylim[0])
            c.create_polygon(pts + [self.px(xs[-1]), dasar, self.px(xs[0]), dasar], fill=isi, outline="", tags=tags)
        c.create_line(*pts, fill=warna, width=3, capstyle="round", joinstyle="round", tags=tags)

    def bingkai(self, c):
        l, t, r, b = self.box
        c.create_rectangle(l, t, r, b, outline=INK, width=2, tags="gs")


# ---------------------------------------------------------------------
# DASAR SIMULASI
# ---------------------------------------------------------------------
class Sim:
    kunci, no, nama, aksen = "", "", "", BIRU
    lede = ""
    petunjuk = ""
    spek = []                                          # (kunci, label, lo, hi, resolusi, satuan, desimal)

    def __init__(self, app):
        self.app = app
        self.p = {k[0]: k[-1] for k in self.spek}
        self.clock = 0.0
        self.tip = None                                # (x_px, y_px, teks)
        self.seret = None
        self.recalc()

    def reset_param(self):
        self.p = {k[0]: k[-1] for k in self.spek}
        self.recalc()
        self.mulai_ulang()

    def recalc(self):
        pass

    def mulai_ulang(self):
        pass

    def step(self, dt):
        self.clock += dt

    # tampilan
    def stage_static(self, c, W, H, F):
        pass

    def stage_dyn(self, c, F):
        pass

    def graf_static(self, g, W, H, F):
        pass

    def graf_dyn(self, g, F):
        pass

    def tiles(self):
        return []

    def status(self):
        return "", "baik"

    # mouse (koordinat piksel)
    def tekan(self, x, y):
        pass

    def gerak(self, x, y, menyeret):
        pass

    def lepas(self):
        self.seret = None

    def keluar(self):
        self.tip = None

    def set_param(self, kunci, nilai, dari_slider=False):
        self.app.set_param(kunci, nilai)

    # bantuan
    def kotak_info(self, c, teks, F, kanan=True, warna=BIRU):
        """Kotak informasi kecil (monospace) di pojok kanvas."""
        v = self.vw
        t = c.create_text(v.r - 10 if kanan else v.l + 10, v.t + 10, text=teks, anchor="ne" if kanan else "nw",
                          font=F["mono"], fill=INK, justify="left", tags="dy")
        x0, y0, x1, y1 = c.bbox(t)
        r = c.create_rectangle(x0 - 7, y0 - 5, x1 + 7, y1 + 5, fill=BG, outline=warna, width=2, tags="dy")
        c.tag_lower(r, t)

    def gambar_tip(self, c, F):
        if not self.tip:
            return
        x, y, teks = self.tip
        t = c.create_text(x + 14, y - 12, text=teks, anchor="sw", font=F["mono"], fill=INK, justify="left", tags="dy")
        x0, y0, x1, y1 = c.bbox(t)
        dx = -(x1 - c.winfo_width() + 14) if x1 > c.winfo_width() - 8 else 0
        if dx:
            c.move(t, dx, 0)
            x0, x1 = x0 + dx, x1 + dx
        r = c.create_rectangle(x0 - 6, y0 - 4, x1 + 6, y1 + 4, fill=BG, outline=ORANYE, width=2, tags="dy")
        c.tag_lower(r, t)

    def pegangan(self, c, x, y, isi=ORANYE, tepi=INK, r=9):
        c.create_oval(x - r, y - r, x + r, y + r, fill=isi, outline=tepi, width=2.5, tags="dy")


# ---------------------------------------------------------------------
# 1. PIPA MENYEMPIT
# ---------------------------------------------------------------------
class Pipa(Sim):
    kunci, no, nama, aksen = "pipa", "01", "Pipa menyempit", BIRU
    lede = ("Air lewat pipa yang di tengahnya menyempit. Jumlah air yang lewat tetap sama, jadi air ngebut "
            "di bagian sempit (kontinuitas). Makin ngebut, tekanannya makin turun (Bernoulli).")
    petunjuk = "Tarik dua titik jingga di dinding pipa buat mengatur sesempit apa pipanya. Gerakkan kursor di sepanjang pipa untuk membaca nilainya."
    spek = [("r2", "Jari-jari bagian sempit r\u2082", 0.8, 7.9, 0.1, "cm", 1, 3.5),
            ("v1", "Kecepatan awal v\u2081", 0.2, 6.0, 0.1, "m/s", 1, 2.0),
            ("P1", "Tekanan awal P\u2081", 20, 300, 1, "kPa", 0, 150),
            ("rho", "Massa jenis fluida \u03c1", 500, 14000, 10, "kg/m\u00b3", 0, 1000)]
    skenario = [
        ("Selang dipencet", "Ujung selang menyempit",
         "Ujung selang dipencet jadi 3 cm. Air naik ke sekitar 7 m/s dan tekanan turun sekitar 25 kPa. Masih aman.",
         {"r2": 3.0, "v1": 1.0, "P1": 150}),
        ("Hampir kavitasi", "Tekanan jatuh negatif",
         "Leher pipa dipersempit jadi 2 cm. Kecepatan di leher 32 m/s dan tekanannya negatif. Air mulai menguap jadi gelembung.",
         {"r2": 2.0, "v1": 2.0, "P1": 150}),
        ("Minyak, bukan air", "Fluida lebih ringan",
         "Massa jenis turun ke 800 kg/m\u00b3. Tekanan turun 42 kPa di leher, lebih kecil dari 53 kPa untuk air di pipa yang sama.",
         {"rho": 800}),
    ]
    L, R1 = 4.0, 0.08
    Np = 80

    def __init__(self, app):
        self.rng = random.Random(7)
        self.px = [self.rng.uniform(0, self.L) for _ in range(self.Np)]
        self.px[0] = 0.0
        self.pf = [self.rng.uniform(-0.9, 0.9) for _ in range(self.Np)]
        self.pf[0] = 0.0
        self.pd = [0.0] * self.Np
        self.tabung = []
        self.hover_x = None
        super().__init__(app)

    def mulai_ulang(self):
        self.px = [self.rng.uniform(0, self.L) for _ in range(self.Np)]
        self.px[0] = 0.0

    def recalc(self):
        p = self.p
        self.r2, self.v1, self.P1, self.rho = p["r2"] / 100, p["v1"], p["P1"] * 1000, p["rho"]
        xs = [self.L * i / 160 for i in range(161)]
        self.xs = xs
        self.vx = [self.v(x) for x in xs]
        self.Px = [self.P(x) / 1000 for x in xs]
        self.vmax = max(self.vx)

    def r(self, x):
        return self.R1 - (self.R1 - self.r2) * math.exp(-((x - self.L / 2) ** 2) / 0.35)

    def v(self, x):
        return self.v1 * self.R1 ** 2 / self.r(x) ** 2

    def P(self, x):
        return self.P1 + 0.5 * self.rho * (self.v1 ** 2 - self.v(x) ** 2)

    # ---- gambar
    def stage_static(self, c, W, H, F):
        ym = 1.25 * self.R1
        self.htub = 0.15
        yatas = self.R1 + 0.02 + self.htub + 0.02
        v = self.vw = Pandang(W, H, 0, self.L, -ym, yatas, ml=58, mr=62)
        c.create_rectangle(v.l, v.t, v.r, v.b, fill=PANEL, outline="", tags="st")
        for t in tick_bagus(0, self.L, 8):
            c.create_line(v.X(t), v.t, v.X(t), v.b, fill=GRID, tags="st")
            c.create_text(v.X(t), v.b + 5, text=n(t, 1), anchor="n", fill=SOFT, font=F["kecil"], tags="st")
        for t in tick_bagus(-ym, ym, 4):
            c.create_line(v.l, v.Y(t), v.X(self.L), v.Y(t), fill=GRID, tags="st")
            c.create_text(v.l - 6, v.Y(t), text=n(t, 2), anchor="e", fill=SOFT, font=F["kecil"], tags="st")
        c.create_text(v.l, v.t - 9, text="Pipa menyempit: warna partikel = kecepatan, latar = tekanan", anchor="sw",
                      fill=INK, font=F["judul_kecil"], tags="st")
        c.create_text(v.l + (v.r - v.l) / 2, v.b + 24, text="Posisi x (m)", fill=INK, font=F["kecil"], tags="st")
        c.create_text(14, (v.t + v.b) / 2, text="Jari-jari (m)", fill=INK, font=F["kecil"], angle=90, tags="st")
        # latar tekanan, dipotong mengikuti bentuk pipa
        Pmin, Pmax = min(self.Px), max(self.Px)
        rentang = max(Pmax - Pmin, 1e-9)
        N = 90
        for i in range(N):
            xa, xb = self.L * i / N, self.L * (i + 1) / N
            xm = (xa + xb) / 2
            col = lerp_ramp(TEKAN, (self.P(xm) / 1000 - Pmin) / rentang)
            ra, rb = self.r(xa), self.r(xb)
            c.create_polygon(v.X(xa), v.Y(ra), v.X(xb), v.Y(rb), v.X(xb), v.Y(-rb), v.X(xa), v.Y(-ra),
                             fill=col, outline=col, tags="st")
        atas, bawah = [], []
        for i in range(0, 161):
            x = self.xs[i]
            atas += [v.X(x), v.Y(self.r(x))]
            bawah += [v.X(x), v.Y(-self.r(x))]
        c.create_line(*atas, fill=INK, width=5, capstyle="round", joinstyle="round", tags="st")
        c.create_line(*bawah, fill=INK, width=5, capstyle="round", joinstyle="round", tags="st")
        self.tabung = []
        for x in (0.8, self.L / 2):
            self.gambar_tabung(c, v, x, F)
        c.create_rectangle(v.l, v.t, v.r, v.b, outline=INK, width=2, tags="st")
        # batang warna kecepatan
        bx = v.r + 18
        c.create_text(bx + 7, v.t - 9, text="v (m/s)", anchor="s", fill=INK, font=F["kecil"], tags="st")
        h = v.b - v.t
        for i in range(30):
            c.create_rectangle(bx, v.t + h * i / 30, bx + 14, v.t + h * (i + 1) / 30 + 1,
                               fill=lerp_ramp(RAMP, 1 - (i + 0.5) / 30), outline="", tags="st")
        c.create_rectangle(bx, v.t, bx + 14, v.b, outline=INK, width=2, tags="st")
        for t in tick_bagus(self.v1, max(self.vmax, self.v1 + 1e-6), 4):
            yy = v.b - (t - self.v1) / max(self.vmax - self.v1, 1e-9) * h
            c.create_text(bx + 18, yy, text=n(t, 0), anchor="w", fill=SOFT, font=F["kecil"], tags="st")
        if min(self.Px) < 0:
            tx = c.create_text(v.l + (v.r - v.l) / 2, v.t + 24, text="\u26a0 KAVITASI: tekanan negatif", fill="white",
                               font=F["tebal"], tags="st")
            x0, y0, x1, y1 = c.bbox(tx)
            rr = c.create_rectangle(x0 - 10, y0 - 5, x1 + 10, y1 + 5, fill=MERAH, outline="", tags="st")
            c.tag_lower(rr, tx)

    def gambar_tabung(self, c, v, x, F):
        """Tabung kaca di atas pipa: tinggi air di tabung menunjukkan tekanan di titik itu."""
        P = self.P(x) / 1000
        w = 0.05
        yb = self.r(x)
        yatas = self.R1 + 0.02 + self.htub
        isi = max(P, 0) / 300.0 * self.htub
        X0, X1, Yb = v.X(x - w), v.X(x + w), v.Y(yb)
        c.create_rectangle(X0, v.Y(yb + isi), X1, Yb, fill="#7C9BFF", outline="", tags="st")
        c.create_line(X0, Yb, X0, v.Y(yatas), fill=INK, width=3, tags="st")
        c.create_line(X1, Yb, X1, v.Y(yatas), fill=INK, width=3, tags="st")
        for k in range(1, 4):
            yy = v.Y(yb + self.htub * k / 4)
            c.create_line(X1 - 7, yy, X1, yy, fill=INK, width=1, tags="st")
        c.create_rectangle(X0 + 2, Yb - 4, X1 - 2, Yb + 4, fill="#7C9BFF" if P > 0 else "#F6C6C0", outline="", tags="st")
        if P > 0:
            c.create_text(X1 + 8, v.Y(yb + isi), text=f"{n(P, 0)} kPa", anchor="w", fill=INK, font=F["tebal_kecil"], tags="st")
        else:
            c.create_text(X1 + 8, Yb - 14, text="P < 0", anchor="w", fill=MERAH, font=F["tebal_kecil"], tags="st")
        self.tabung.append((x, yb + isi))

    def stage_dyn(self, c, F):
        v = self.vw
        vmin = self.v1
        rg = max(self.vmax - vmin, 1e-9)
        w = 0.05
        for x, yl in self.tabung:
            Yl = v.Y(yl) + 1.6 * math.sin(self.clock * 5 + x * 3)
            c.create_line(v.X(x - w) + 2, Yl, v.X(x + w) - 2, Yl, fill=BIRU, width=3, tags="dy")
        for i, x in enumerate(self.px):
            y = self.pf[i] * self.r(x)
            col = lerp_ramp(RAMP, (self.v(x) - vmin) / rg)
            X, Y = v.X(x), v.Y(y)
            ekor = min(self.pd[i] * 3 * v.sx, 55)
            if ekor > 4:
                c.create_line(X - ekor, Y, X, Y, fill=campur(col, "#FFFFFF", 0.45), width=3, capstyle="round", tags="dy")
            c.create_oval(X - 3.5, Y - 3.5, X + 3.5, Y + 3.5, fill=col, outline=INK, width=1, tags="dy")
        xt = self.hover_x if self.hover_x is not None else self.px[0]
        c.create_line(v.X(xt), v.Y(self.r(xt)), v.X(xt), v.Y(-self.r(xt)), fill=INK, dash=(4, 4), tags="dy")
        xr = self.px[0]
        X0 = v.X(xr)
        c.create_oval(X0 - 6, v.Y(0) - 6, X0 + 6, v.Y(0) + 6, fill="white", outline=ORANYE, width=3, tags="dy")
        self.pegangan(c, v.X(self.L / 2), v.Y(self.r2), r=9)
        self.pegangan(c, v.X(self.L / 2), v.Y(-self.r2), r=9)
        xi = xt
        self.kotak_info(c, f"x = {n(xi, 2)} m\nv = {n(self.v(xi), 2)} m/s\nP = {n(self.P(xi) / 1000, 1)} kPa", F, kanan=True)
        self.gambar_tip(c, F)

    def graf_static(self, g, W, H, F):
        w = (W - 90) / 2
        self.g1 = Plot((54, 30, 54 + w, H - 42), (0, self.L), (0, self.vmax * 1.25), "Kecepatan v(x): kontinuitas", "Posisi x (m)", "v (m/s)")
        sisi = 0.1 * (max(self.Px) - min(self.Px) + 1)
        self.g2 = Plot((54 + w + 56, 30, W - 14, H - 42), (0, self.L), (min(self.Px) - sisi, max(self.Px) + sisi),
                       "Tekanan P(x): Bernoulli", "Posisi x (m)", "P (kPa)")
        for gp, ys, col, isi in ((self.g1, self.vx, ORANYE, "#FBDCD2"), (self.g2, self.Px, BIRU, "#DCE2F3")):
            gp.static(g, F)
            gp.kurva(g, self.xs, ys, col, isi)
        if min(self.Px) < 0:
            y0 = self.g2.py(0)
            g.create_line(self.g2.box[0], y0, self.g2.box[2], y0, fill="#FF5C5C", dash=(5, 3), width=2, tags="gs")
        self.g1.bingkai(g)
        self.g2.bingkai(g)

    def graf_dyn(self, g, F):
        xt = self.hover_x if self.hover_x is not None else self.px[0]
        for gp, y, col in ((self.g1, self.v(xt), ORANYE), (self.g2, self.P(xt) / 1000, BIRU)):
            X, Y = gp.px(xt), gp.py(y)
            g.create_line(X, gp.box[1], X, gp.box[3], fill=INK, dash=(4, 4), tags="gd")
            g.create_oval(X - 6, Y - 6, X + 6, Y + 6, fill="white", outline=col, width=3, tags="gd")

    def step(self, dt):
        super().step(dt)
        f = dt / 0.04
        dasar = 0.025 * (self.v1 / 2.0) ** 0.7        # makin besar v1, makin cepat seluruh partikel
        L = self.L
        for i in range(self.Np):
            rasio = self.v(self.px[i]) / self.v1
            e = rasio if rasio <= 6 else 6 * (rasio / 6) ** 0.3     # rasio ekstrem dipadatkan supaya tidak melompat
            self.pd[i] = dasar * e
            x = self.px[i] + dasar * e * f
            self.px[i] = x - L if x > L else x

    def hitungan(self):
        r1, r2 = self.R1 * 100, self.r2 * 100
        v2, P2 = self.v(self.L / 2), self.P(self.L / 2) / 1000
        return [
            ("h", "1. Kontinuitas (debit air sama besar)"),
            ("f", "A\u2081v\u2081 = A\u2082v\u2082    maka    v\u2082 = v\u2081 (r\u2081 / r\u2082)\u00b2"),
            ("s", f"v\u2082 = {n(self.v1, 2)} \u00d7 ({n(r1, 1)} / {n(r2, 1)})\u00b2"),
            ("r", f"v\u2082 = {n(v2, 2)} m/s     (luas pipa mengecil {n((self.R1 / self.r2) ** 2, 2)} kali)"),
            ("h", "2. Bernoulli (energi per volume tetap)"),
            ("f", "P\u2081 + \u00bd\u03c1v\u2081\u00b2 = P\u2082 + \u00bd\u03c1v\u2082\u00b2"),
            ("s", f"P\u2082 = {n(self.P1 / 1000, 1)} kPa \u2212 \u00bd \u00d7 {n(self.rho, 0)} \u00d7 ({n(v2, 2)}\u00b2 \u2212 {n(self.v1, 2)}\u00b2) / 1000"),
            ("r", f"P\u2082 = {n(P2, 1)} kPa     (turun {n(self.P1 / 1000 - P2, 1)} kPa)"),
            ("c", self.status()[0]),
        ]

    def tiles(self):
        v2 = self.v(self.L / 2)
        P2 = self.P(self.L / 2) / 1000
        return [("Kecepatan di bagian sempit", n(v2, 2), "m/s", True),
                ("Tekanan di bagian sempit", n(P2, 1), "kPa", False),
                ("Perbandingan luas A\u2081 : A\u2082", n((self.R1 / self.r2) ** 2, 2), "\u00d7", False),
                ("Tekanan turun sebanyak", n(self.P1 / 1000 - P2, 1), "kPa", False)]

    def status(self):
        if min(self.Px) < 0:
            return "Tekanan negatif: di dunia nyata terjadi kavitasi (air menguap), model tidak berlaku lagi.", "buruk"
        return "Aman, tidak ada kavitasi di titik mana pun.", "baik"

    def tekan(self, x, y):
        v = self.vw
        X = v.X(self.L / 2)
        if min(math.hypot(x - X, y - v.Y(self.r2)), math.hypot(x - X, y - v.Y(-self.r2))) < 18:
            self.seret = "r2"

    def gerak(self, x, y, menyeret):
        v = self.vw
        if self.seret == "r2":
            lo, hi = self.spek[0][2], self.spek[0][3]
            self.tip = None
            self.set_param("r2", min(max(abs(v.y_dari(y)) * 100, lo), hi))
        elif v.l <= x <= v.r and v.t <= y <= v.b:
            xm = v.x_dari(x)
            self.hover_x = xm
            self.tip = (x, y, f"r = {n(self.r(xm) * 100, 1)} cm")
        else:
            self.keluar()

    def keluar(self):
        self.hover_x = None
        self.tip = None


# ---------------------------------------------------------------------
# 2. TANGKI BOCOR
# ---------------------------------------------------------------------
class Tangki(Sim):
    kunci, no, nama, aksen = "tangki", "02", "Tangki bocor", HIJAU
    lede = ("Air memancar dari lubang di dinding tangki. Makin tinggi air di atas lubang, makin cepat air keluar "
            "(Torricelli, v = \u221a(2gH)). Pancuran lalu jatuh seperti gerak parabola.")
    petunjuk = "Tarik titik oranye (lubang) atau titik putih (permukaan air). Arahkan kursor ke air atau pancuran untuk melihat nilainya."
    spek = [("H0", "Tinggi air di atas lubang H\u2080", 0.2, 3.5, 0.01, "m", 2, 2.2),
            ("y0", "Tinggi lubang dari tanah y\u2080", 0.2, 1.08, 0.01, "m", 2, 0.6),
            ("d", "Diameter lubang", 0.5, 16.0, 0.1, "cm", 1, 8.0),
            ("g", "Gravitasi g", 1.0, 25.0, 0.1, "m/s\u00b2", 1, 9.8)]
    skenario = [
        ("Tangki di Bulan", "g = 1,62 m/s\u00b2",
         "Gravitasi Bulan cuma seperenam Bumi. Air keluar 2,7 m/s di awal dan tangki habis dalam sekitar 328 detik, jauh lebih lama dari 133 detik di Bumi.",
         {"g": 1.62}),
        ("Lubang paling pas", "Jangkauan maksimum",
         "Tinggi air di atas lubang sama dengan tinggi lubang dari tanah. Total air setinggi 2 m, dan semburan awalnya jatuh 2,0 m dari tangki. Itu yang terjauh untuk tinggi segitu.",
         {"H0": 1.0, "y0": 1.0, "d": 8.0}),
        ("Bocor halus", "Lubang kecil 2 cm",
         "Lubang cuma 2 cm. Air menetes pelan dan butuh sekitar 41 menit sampai habis.",
         {"H0": 3.0, "y0": 0.5, "d": 2.0}),
    ]
    A = 1.0
    LEBAR = 1.6
    K = 60

    def __init__(self, app):
        self.rng = random.Random(3)
        self.ts = 0.0
        self.hold = 0.0
        self.pos = []
        self.fase_lalu = 0.0
        super().__init__(app)
        self.pos = [[self.rng.uniform(-self.LEBAR + 0.05, -0.05), self.rng.uniform(0.05, 1.0)] for _ in range(self.K)]

    def mulai_ulang(self):
        self.ts, self.hold = 0.0, 0.0
        self.perc = []

    def recalc(self):
        p = self.p
        self.H0, self.y0, self.d, self.g = p["H0"], p["y0"], p["d"] / 100, p["g"]
        self.a = math.pi * (self.d / 2) ** 2
        self.T = (self.A / self.a) * math.sqrt(2 * self.H0 / self.g)         # waktu air habis
        self.ts = min(self.ts, self.T)
        if self.seret is None:
            self.atur_pandang()

    def atur_pandang(self):
        """Batas gambar mengikuti angka, supaya tangki selalu tampil besar."""
        self.atas = max(self.y0 + self.H0 + 0.4, 1.8)
        self.Rmaks = 2 * math.sqrt(self.H0 * self.y0)

    def lepas(self):
        self.seret = None
        self.atur_pandang()
        self.app.kotor = True

    def Hat(self, t):
        return max(0.0, math.sqrt(self.H0) - self.a / self.A * math.sqrt(self.g / 2) * t) ** 2

    @property
    def H(self):
        return self.Hat(self.ts)

    def percikan(self, dt, v):
        """Tetesan kecil memercik saat pancuran menyentuh tanah."""
        perc = getattr(self, "perc", None)
        if perc is None:
            perc = self.perc = []
        if v > 0.05 and len(perc) < 12 and self.rng.random() < min(1.0, dt * 16):
            R = v * math.sqrt(2 * self.y0 / self.g)
            perc.append([R, 0.01, self.rng.uniform(-0.55, 0.8), self.rng.uniform(1.3, 2.4)])
        for q in perc:
            q[0] += q[2] * dt
            q[3] -= 9.8 * dt
            q[1] += q[3] * dt
        self.perc = [q for q in perc if q[1] > 0]

    def step(self, dt):
        super().step(dt)
        if self.hold > 0:
            self.hold -= dt
            if self.hold <= 0:
                self.ts = 0.0
            return
        self.ts += dt * self.T / 12.0                                       # satu siklus 12 detik
        if self.ts >= self.T:
            self.ts, self.hold = self.T, 0.9
        H = self.H
        v = math.sqrt(2 * self.g * H)
        puncak = self.y0 + H
        f = dt / 0.06
        for q in self.pos:
            ax, ay = 0.0 - q[0], self.y0 - q[1]
            jarak = math.hypot(ax, ay) + 1e-9
            lj = (0.015 + 0.01 * v) * (1 + 0.5 / (jarak + 0.3)) * f
            q[0] += ax / jarak * lj
            q[1] += ay / jarak * lj
            if jarak < 0.12 or q[1] > puncak - 0.04:
                q[0] = self.rng.uniform(-self.LEBAR + 0.05, -0.05)
                q[1] = self.rng.uniform(0.05, max(puncak - 0.08, 0.06))
        self.percikan(dt, v)

    # ---- gambar
    def stage_static(self, c, W, H, F):
        L = self.LEBAR
        v = self.vw = Pandang(W, H, -L - 0.3, max(self.Rmaks + 0.7, 2.3), -0.25, self.atas + 0.1, equal=True, ml=54)
        c.create_rectangle(v.l, v.t, v.r, v.b, fill=PANEL, outline="", tags="st")
        for t in tick_bagus(v.xmin, v.xmax, 6):
            c.create_line(v.X(t), v.t, v.X(t), v.b, fill=GRID, tags="st")
            c.create_text(v.X(t), v.b + 5, text=n(t, 0), anchor="n", fill=SOFT, font=F["kecil"], tags="st")
        for t in tick_bagus(0, self.atas, 5):
            c.create_line(v.l, v.Y(t), v.r, v.Y(t), fill=GRID, tags="st")
            c.create_text(v.l - 6, v.Y(t), text=n(t, 0), anchor="e", fill=SOFT, font=F["kecil"], tags="st")
        c.create_text(v.l, v.t - 9, text="Tangki bocor: air memancar dari lubang", anchor="sw", fill=INK,
                      font=F["judul_kecil"], tags="st")
        c.create_text((v.l + v.r) / 2, v.b + 24, text="x (m)", fill=INK, font=F["kecil"], tags="st")
        c.create_text(14, (v.t + v.b) / 2, text="y (m)", fill=INK, font=F["kecil"], angle=90, tags="st")
        c.create_rectangle(v.l, v.Y(0), v.r, v.b, fill=TANAH, outline="", tags="st")
        c.create_line(v.X(-L), v.Y(self.atas), v.X(-L), v.Y(0), v.X(0), v.Y(0), v.X(0), v.Y(self.atas),
                      fill=INK, width=6, joinstyle="miter", tags="st")
        c.create_rectangle(v.l, v.t, v.r, v.b, outline=INK, width=2, tags="st")

    def stage_dyn(self, c, F):
        v, L = self.vw, self.LEBAR
        H = self.H
        puncak = self.y0 + H
        # air (pita bertingkat dari muda ke tua)
        if puncak > 0.01:
            nb = 14
            for i in range(nb):
                ya, yb = puncak * i / nb, puncak * (i + 1) / nb
                c.create_rectangle(v.X(-L) + 3, v.Y(yb), v.X(0) - 3, v.Y(ya), fill=lerp_ramp(AIR, 1 - (i + 0.5) / nb),
                                   outline=lerp_ramp(AIR, 1 - (i + 0.5) / nb), tags="dy")
            ombak = []
            for i in range(25):
                x = -L + 0.03 + (L - 0.06) * i / 24
                ombak += [v.X(x), v.Y(puncak + 0.025 * math.sin(x * 7 - self.clock * 8))]
            c.create_line(*ombak, fill=BIRU, width=3, tags="dy")
        for q in self.pos:
            X, Y = v.X(q[0]), v.Y(q[1])
            c.create_oval(X - 2, Y - 2, X + 2, Y + 2, fill="white", outline="", tags="dy")
        # pancuran
        vel = math.sqrt(2 * self.g * H)
        tf = math.sqrt(2 * self.y0 / self.g)
        R = vel * tf
        if vel > 0.02:
            pts = []
            for i in range(41):
                t = tf * i / 40
                pts += [v.X(vel * t), v.Y(self.y0 - 0.5 * self.g * t * t)]
            c.create_line(*pts, fill="#C4D3FF", width=12, capstyle="round", tags="dy")
            c.create_line(*pts, fill=BIRU, width=3.5, capstyle="round", tags="dy")
            for i in range(8):
                ph = (self.clock * 1.17 + i / 8) % 1
                t = ph * tf
                X, Y = v.X(vel * t), v.Y(self.y0 - 0.5 * self.g * t * t)
                col = lerp_ramp([(0, 220, 255), (220, 60, 240)], ph)
                c.create_oval(X - 4, Y - 4, X + 4, Y + 4, fill=col, outline="", tags="dy")
            fase = (self.clock * 1.33) % 1
            rr = (0.03 + 0.25 * fase) * v.sx
            Xr = v.X(R)
            c.create_oval(Xr - rr, v.Y(0) - rr, Xr + rr, v.Y(0) + rr, outline=campur(ORANYE, PANEL, fase), width=2, tags="dy")
            c.create_polygon(Xr - 7, v.Y(0) - 12, Xr + 7, v.Y(0) - 12, Xr, v.Y(0) - 1, fill=ORANYE, outline=INK, tags="dy")
            c.create_rectangle(v.X(0), v.Y(0) - 3, Xr, v.Y(0) + 4, fill=ORANYE, outline="", tags="dy")
            c.create_text((v.X(0) + Xr) / 2, v.Y(0) - 14, text=f"R = {n(R, 2)} m", fill=ORANYE, font=F["tebal_kecil"], tags="dy")
        for q in getattr(self, "perc", ()):
            X, Y = v.X(q[0]), v.Y(q[1])
            c.create_oval(X - 2.5, Y - 2.5, X + 2.5, Y + 2.5, fill="#BFD0FF", outline=BIRU, width=1, tags="dy")
        self.pegangan(c, v.X(0), v.Y(self.y0), r=9)
        self.pegangan(c, v.X(-L / 2), v.Y(puncak), isi="white", tepi=ORANYE, r=9)
        self.kotak_info(c, f"t = {n(self.ts, 1):>6} s\nH = {n(H, 2):>6} m\nv = {n(vel, 2):>6} m/s\n"
                           f"Q = {n(self.a * vel * 1000, 2):>6} L/s\nR = {n(R, 2):>6} m", F)
        self.gambar_tip(c, F)

    def graf_static(self, g, W, H, F):
        w = (W - 90) / 2
        N = 100
        ts = [self.T * i / N for i in range(N + 1)]
        Hs = [self.Hat(t) for t in ts]
        Vs = [math.sqrt(2 * self.g * h) for h in Hs]
        self.g1 = Plot((54, 30, 54 + w, H - 42), (0, self.T), (0, max(Hs) * 1.1 + 1e-9), "Tinggi air H(t)", "Waktu (detik)", "H (m)")
        self.g2 = Plot((54 + w + 56, 30, W - 14, H - 42), (0, self.T), (0, max(Vs) * 1.1 + 1e-9), "Kecepatan keluar v(t)", "Waktu (detik)", "v (m/s)")
        for gp, ys, col, isi in ((self.g1, Hs, BIRU, "#DCE2F3"), (self.g2, Vs, ORANYE, "#FBDCD2")):
            gp.static(g, F)
            gp.kurva(g, ts, ys, col, isi)
            gp.bingkai(g)

    def graf_dyn(self, g, F):
        H = self.H
        for gp, y, col in ((self.g1, H, ORANYE), (self.g2, math.sqrt(2 * self.g * H), BIRU)):
            X, Y = gp.px(self.ts), gp.py(y)
            g.create_oval(X - 6, Y - 6, X + 6, Y + 6, fill=col, outline=INK, width=2, tags="gd")

    def hitungan(self):
        H0, y0, g = self.H0, self.y0, self.g
        v = math.sqrt(2 * g * H0)
        tf = math.sqrt(2 * y0 / g)
        return [
            ("h", "1. Torricelli (kecepatan keluar)"),
            ("f", "v = \u221a(2 g H)"),
            ("s", f"v = \u221a(2 \u00d7 {n(g, 1)} \u00d7 {n(H0, 2)})"),
            ("r", f"v = {n(v, 2)} m/s"),
            ("h", "2. Debit (volume tiap detik)"),
            ("f", "Q = a v,    a = \u03c0 (d / 2)\u00b2"),
            ("s", f"a = \u03c0 \u00d7 ({n(self.d, 3)} / 2)\u00b2 = {n(self.a * 10000, 2)} cm\u00b2"),
            ("r", f"Q = {n(self.a * v * 1000, 2)} L/s"),
            ("h", "3. Gerak parabola (jangkauan)"),
            ("f", "t = \u221a(2 y\u2080 / g),    R = v t = 2 \u221a(H y\u2080)"),
            ("s", f"t = \u221a(2 \u00d7 {n(y0, 2)} / {n(g, 1)}) = {n(tf, 2)} s"),
            ("r", f"R = {n(v, 2)} \u00d7 {n(tf, 2)} = {n(v * tf, 2)} m"),
            ("h", "4. Air habis"),
            ("f", "T = (A / a) \u221a(2 H\u2080 / g)"),
            ("r", f"T = {n(self.T, 0)} detik  ({n(self.T / 60, 1)} menit)"),
            ("c", "Dihitung saat air masih penuh (t = 0)."),
        ]

    def tiles(self):
        H = self.H
        vel = math.sqrt(2 * self.g * H)
        return [("Kecepatan air keluar", n(vel, 2), "m/s", True),
                ("Debit", n(self.a * vel * 1000, 2), "L/s", False),
                ("Jangkauan pancuran", n(2 * math.sqrt(H * self.y0), 2), "m", False),
                ("Air habis dalam", n(self.T, 0), "detik", False)]

    def status(self):
        if self.a > 0.2 * self.A:
            return "Lubang terlalu besar dibanding tangki: hukum Torricelli kurang akurat.", "peringatan"
        return "Torricelli berlaku: lubang jauh lebih kecil dari tangki.", "baik"

    def tekan(self, x, y):
        v = self.vw
        puncak = self.y0 + self.H
        if math.hypot(x - v.X(0), y - v.Y(self.y0)) < 16:
            self.seret = "lubang"
        elif math.hypot(x - v.X(-self.LEBAR / 2), y - v.Y(puncak)) < 16:
            self.seret = "air"

    def gerak(self, x, y, menyeret):
        v = self.vw
        ym = v.y_dari(y)
        xm = v.x_dari(x)
        if self.seret == "lubang":
            self.tip = None
            self.set_param("y0", min(max(ym, self.spek[1][2]), self.spek[1][3]))
        elif self.seret == "air":
            self.tip = None
            self.ts = 0.0
            self.set_param("H0", min(max(ym - self.y0, self.spek[0][2]), self.spek[0][3]))
        else:
            H = self.H
            vel = math.sqrt(2 * self.g * H)
            tf = math.sqrt(2 * self.y0 / self.g)
            dekat = None
            for i in range(41):
                t = tf * i / 40
                d = math.hypot(vel * t - xm, self.y0 - 0.5 * self.g * t * t - ym)
                if dekat is None or d < dekat[0]:
                    dekat = (d, t)
            if vel > 0.02 and dekat[0] < 0.12:
                vy = self.g * dekat[1]
                self.tip = (x, y, f"Pancuran\n|v| = {n(math.hypot(vel, vy), 2)} m/s\nvx = {n(vel, 2)}  vy = {n(-vy, 2)}")
            elif -self.LEBAR < xm < 0 and 0 < ym < self.y0 + H:
                dalam = self.y0 + H - ym
                self.tip = (x, y, f"Kedalaman {n(dalam, 2)} m\nP ukur = \u03c1gh\n= {n(self.g * dalam, 1)} kPa")
            else:
                self.tip = None


# ---------------------------------------------------------------------
# 3. ALIRAN MELEWATI SILINDER
# ---------------------------------------------------------------------
class Silinder(Sim):
    kunci, no, nama, aksen = "sil", "03", "Aliran melewati silinder", PINK
    lede = ("Air ideal mengalir melewati silinder. Di titik paling depan aliran berhenti, tekanannya paling tinggi. "
            "Di sisi atas dan bawah aliran paling cepat (2U), tekanannya paling rendah.")
    petunjuk = "Tarik titik oranye di atas silinder untuk mengubah ukurannya. Arahkan kursor ke aliran untuk membaca kecepatan dan tekanan."
    spek = [("R", "Jari-jari silinder", 2.0, 18.0, 0.5, "cm", 1, 10.0),
            ("U", "Kecepatan aliran jauh U", 0.2, 6.0, 0.1, "m/s", 1, 3.0),
            ("rho", "Massa jenis fluida \u03c1", 1, 14000, 1, "kg/m\u00b3", 0, 1000),
            ("Pinf", "Tekanan jauh P\u221e", 10, 300, 0.1, "kPa", 1, 101.3)]
    skenario = [
        ("Sungai deras", "U = 6 m/s",
         "Arus naik ke 6 m/s. Tekanan terendah di sisi silinder turun ke sekitar 47 kPa dan selisih tekanannya 72 kPa.",
         {"U": 6.0}),
        ("Udara, bukan air", "\u03c1 = 1,2 kg/m\u00b3",
         "Fluidanya udara dengan arus 6 m/s. Kecepatan di sisi silinder tetap 12 m/s, tapi selisih tekanannya cuma sekitar 0,09 kPa.",
         {"rho": 1.2, "U": 6.0}),
        ("Kavitasi di silinder", "Tekanan terendah negatif",
         "Tekanan jauh diturunkan ke 50 kPa dan arus 6 m/s. Di sisi silinder tekanan jadi \u22124 kPa, air menguap.",
         {"Pinf": 50.0, "U": 6.0}),
    ]
    Np = 150

    def __init__(self, app):
        self.rng = random.Random(5)
        self.hover_phi = None
        self.Rmaks = 0.10 * 1.8
        self.Dx, self.Dy = 4.2 * self.Rmaks, 2.4 * self.Rmaks
        self.pp = [[self.rng.uniform(-self.Dx, self.Dx), self.rng.uniform(-self.Dy, self.Dy)] for _ in range(self.Np)]
        super().__init__(app)

    def recalc(self):
        p = self.p
        self.R, self.U, self.rho, self.Pinf = p["R"] / 100, p["U"], p["rho"], p["Pinf"] * 1000
        q = 0.5 * self.rho * self.U ** 2
        self.q = q
        self.P_depan = (self.Pinf + q) / 1000
        self.P_min = (self.Pinf - 3 * q) / 1000

    def hitungan(self):
        U, rho, Pinf, q = self.U, self.rho, self.Pinf / 1000, self.q / 1000
        return [
            ("h", "1. Kecepatan di permukaan"),
            ("f", "v(\u03c6) = 2 U |sin \u03c6|,   \u03c6 = sudut dari titik depan"),
            ("r", f"Sisi (90\u00b0): v = 2 \u00d7 {n(U, 1)} = {n(2 * U, 1)} m/s.  Depan: v = 0"),
            ("h", "2. Tekanan (Bernoulli)"),
            ("f", "P(\u03c6) = P\u221e + \u00bd\u03c1U\u00b2 (1 \u2212 4 sin\u00b2\u03c6)"),
            ("s", f"\u00bd\u03c1U\u00b2 = \u00bd \u00d7 {n(rho, 0)} \u00d7 {n(U, 1)}\u00b2 / 1000 = {n(q, 2)} kPa"),
            ("r", f"Titik depan: P = {n(Pinf, 1)} + {n(q, 1)} = {n(self.P_depan, 1)} kPa"),
            ("r", f"Sisi silinder: P = {n(Pinf, 1)} \u2212 3 \u00d7 {n(q, 1)} = {n(self.P_min, 1)} kPa"),
            ("h", "3. Selisih tekanan depan dan sisi"),
            ("r", f"\u0394P = 4 \u00d7 \u00bd\u03c1U\u00b2 = {n(4 * q, 1)} kPa"),
            ("c", self.status()[0]),
        ]

    def medan(self, x, y):
        r2 = x * x + y * y + 1e-12
        R2, U = self.R ** 2, self.U
        u = U * (1 - R2 * (x * x - y * y) / r2 ** 2)
        v = -2 * U * R2 * x * y / r2 ** 2
        return u, v, self.Pinf + 0.5 * self.rho * (U ** 2 - u * u - v * v)

    def phi_aktif(self):
        return self.hover_phi if self.hover_phi is not None else (self.clock * 37.5) % 180

    def stage_static(self, c, W, H, F):
        Dx, Dy = self.Dx, self.Dy
        v = self.vw = Pandang(W, H, -Dx, Dx, -Dy, Dy, equal=True, ml=54, mr=70)
        c.create_rectangle(v.l, v.t, v.r, v.b, fill=PANEL, outline="", tags="st")
        nx, ny = 64, 36
        rng = max(self.P_depan - self.P_min, 1e-9)
        for j in range(ny):
            for i in range(nx):
                x0 = -Dx + 2 * Dx * i / nx
                x1 = -Dx + 2 * Dx * (i + 1) / nx
                y0 = -Dy + 2 * Dy * j / ny
                y1 = -Dy + 2 * Dy * (j + 1) / ny
                xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
                if xm * xm + ym * ym < self.R ** 2:
                    continue
                col = lerp_ramp(TEKAN, (self.medan(xm, ym)[2] / 1000 - self.P_min) / rng)
                c.create_rectangle(v.X(x0), v.Y(y1), v.X(x1) + 1, v.Y(y0) + 1, fill=col, outline="", tags="st")
        # garis arus
        for k in range(-8, 9):
            if k == 0:
                continue
            y = k / 9 * Dy * 0.95
            x, pts = -Dx, []
            for _ in range(420):
                u, vv, _p = self.medan(x, y)
                s = math.hypot(u, vv) + 1e-9
                if x * x + y * y < (self.R * 1.01) ** 2:
                    break
                pts += [v.X(x), v.Y(y)]
                x += u / s * Dx / 150
                y += vv / s * Dx / 150
                if x > Dx or abs(y) > Dy:
                    break
            if len(pts) > 4:
                c.create_line(*pts, fill="#8E97C4", width=1, tags="st")
        for t in tick_bagus(-Dx, Dx, 6):
            c.create_text(v.X(t), v.b + 5, text=n(t, 2), anchor="n", fill=SOFT, font=F["kecil"], tags="st")
        for t in tick_bagus(-Dy, Dy, 4):
            c.create_text(v.l - 6, v.Y(t), text=n(t, 2), anchor="e", fill=SOFT, font=F["kecil"], tags="st")
        c.create_text(v.l, v.t - 9, text="Aliran melewati silinder (partikel = kecepatan, latar = tekanan)", anchor="sw",
                      fill=INK, font=F["judul_kecil"], tags="st")
        c.create_text((v.l + v.r) / 2, v.b + 24, text="x (m)", fill=INK, font=F["kecil"], tags="st")
        c.create_text(14, (v.t + v.b) / 2, text="y (m)", fill=INK, font=F["kecil"], angle=90, tags="st")
        X0, Y0, rp = v.X(0), v.Y(0), self.R * v.sx
        c.create_oval(X0 - rp, Y0 - rp, X0 + rp, Y0 + rp, fill=TANAH, outline=INK, width=5, tags="st")
        c.create_rectangle(v.l, v.t, v.r, v.b, outline=INK, width=2, tags="st")
        # batang warna kecepatan
        bx = v.r + 14
        h = v.b - v.t
        c.create_text(bx + 7, v.t - 9, text="|v| (m/s)", anchor="s", fill=INK, font=F["kecil"], tags="st")
        for i in range(30):
            c.create_rectangle(bx, v.t + h * i / 30, bx + 14, v.t + h * (i + 1) / 30 + 1,
                               fill=lerp_ramp(RAMP, 1 - (i + 0.5) / 30), outline="", tags="st")
        c.create_rectangle(bx, v.t, bx + 14, v.b, outline=INK, width=2, tags="st")
        for t in tick_bagus(0, 2 * self.U, 4):
            c.create_text(bx + 18, v.b - t / (2 * self.U) * h, text=n(t, 0 if t == int(t) else 1), anchor="w", fill=SOFT,
                          font=F["kecil"], tags="st")
        if self.P_min < 0:
            tx = c.create_text((v.l + v.r) / 2, v.b - 22, text="\u26a0 KAVITASI: tekanan negatif", fill="white",
                               font=F["tebal"], tags="st")
            x0, y0, x1, y1 = c.bbox(tx)
            rr = c.create_rectangle(x0 - 10, y0 - 5, x1 + 10, y1 + 5, fill=MERAH, outline="", tags="st")
            c.tag_lower(rr, tx)

    def stage_dyn(self, c, F):
        v = self.vw
        for q in self.pp:
            u, vv, _ = self.medan(q[0], q[1])
            col = lerp_ramp(RAMP, math.hypot(u, vv) / (2 * self.U))
            X, Y = v.X(q[0]), v.Y(q[1])
            k = 0.05 * self.Dx / self.U
            c.create_line(v.X(q[0] - u * k), v.Y(q[1] - vv * k), X, Y, fill=campur(col, "#FFFFFF", 0.45), width=3,
                          capstyle="round", tags="dy")
            c.create_oval(X - 3.5, Y - 3.5, X + 3.5, Y + 3.5, fill=col, outline=INK, width=1, tags="dy")
        f = self.phi_aktif()
        rad = math.radians(f)
        mx, my = -self.R * math.cos(rad), self.R * math.sin(rad)
        c.create_oval(v.X(mx) - 8, v.Y(my) - 8, v.X(mx) + 8, v.Y(my) + 8, fill="white", outline=ORANYE, width=3.5, tags="dy")
        self.pegangan(c, v.X(0), v.Y(self.R), r=9)
        Ps = (self.Pinf + self.q * (1 - 4 * math.sin(rad) ** 2)) / 1000
        vs = 2 * self.U * math.sin(rad)
        self.kotak_info(c, f"sudut = {n(f, 1):>6}\u00b0\nv     = {n(vs, 2):>6} m/s\nP     = {n(Ps, 1):>6} kPa", F)
        self.gambar_tip(c, F)

    def graf_static(self, g, W, H, F):
        w = (W - 90) / 2
        N = 100
        ph = [180 * i / N for i in range(N + 1)]
        Ps = [(self.Pinf + self.q * (1 - 4 * math.sin(math.radians(a)) ** 2)) / 1000 for a in ph]
        Vs = [2 * self.U * math.sin(math.radians(a)) for a in ph]
        sisi = 0.1 * (self.P_depan - self.P_min + 1)
        self.g1 = Plot((54, 30, 54 + w, H - 42), (0, 180), (self.P_min - sisi, self.P_depan + sisi),
                       "Tekanan di permukaan silinder", "Sudut dari titik depan (derajat)", "P (kPa)")
        self.g2 = Plot((54 + w + 56, 30, W - 14, H - 42), (0, 180), (0, 2.4 * self.U),
                       "Kecepatan di permukaan silinder", "Sudut dari titik depan (derajat)", "v (m/s)")
        for gp, ys, col, isi in ((self.g1, Ps, BIRU, "#DCE2F3"), (self.g2, Vs, ORANYE, "#FBDCD2")):
            gp.static(g, F)
            gp.kurva(g, ph, ys, col, isi)
        if self.P_min < 0:
            y0 = self.g1.py(0)
            g.create_line(self.g1.box[0], y0, self.g1.box[2], y0, fill="#FF5C5C", dash=(5, 3), width=2, tags="gs")
        self.g1.bingkai(g)
        self.g2.bingkai(g)

    def graf_dyn(self, g, F):
        f = self.phi_aktif()
        rad = math.radians(f)
        Ps = (self.Pinf + self.q * (1 - 4 * math.sin(rad) ** 2)) / 1000
        vs = 2 * self.U * math.sin(rad)
        for gp, y, col in ((self.g1, Ps, BIRU), (self.g2, vs, ORANYE)):
            g.create_oval(gp.px(f) - 6, gp.py(y) - 6, gp.px(f) + 6, gp.py(y) + 6, fill="white", outline=col, width=3, tags="gd")

    def step(self, dt):
        super().step(dt)
        U, R, Dx, Dy = self.U, self.R, self.Dx, self.Dy
        d = 0.03 * self.Rmaks / U * dt / 0.04
        rng = self.rng
        for q in self.pp:
            for _ in range(2):
                u, vv, _p = self.medan(q[0], q[1])
                q[0] += u * d
                q[1] += vv * d
            j = math.hypot(q[0], q[1])
            if j < R * 1.02:
                k = R * 1.02 / max(j, 1e-9)
                q[0] *= k
                q[1] *= k
            if q[0] > Dx or abs(q[1]) > Dy:
                q[0], q[1] = -Dx, rng.uniform(-Dy, Dy)

    def tiles(self):
        return [("Kecepatan terbesar (sisi)", n(2 * self.U, 2), "m/s", True),
                ("Tekanan di titik depan", n(self.P_depan, 1), "kPa", False),
                ("Tekanan terendah (sisi)", n(self.P_min, 1), "kPa", False),
                ("Selisih tekanan", n(self.P_depan - self.P_min, 1), "kPa", False)]

    def status(self):
        if self.P_min < 0:
            return "Tekanan terendah negatif: di dunia nyata terjadi kavitasi, model tidak berlaku lagi.", "buruk"
        return "Aman, tekanan di seluruh permukaan silinder positif.", "baik"

    def tekan(self, x, y):
        v = self.vw
        if math.hypot(x - v.X(0), y - v.Y(self.R)) < 18:
            self.seret = "R"

    def gerak(self, x, y, menyeret):
        v = self.vw
        xm, ym = v.x_dari(x), v.y_dari(y)
        if self.seret == "R":
            self.tip, self.hover_phi = None, None
            lo, hi = self.spek[0][2], self.spek[0][3]
            self.set_param("R", min(max(math.hypot(xm, ym) * 100, lo), hi))
        elif v.l <= x <= v.r and v.t <= y <= v.b and math.hypot(xm, ym) > self.R:
            u, vv, P = self.medan(xm, ym)
            self.tip = (x, y, f"x = {n(xm, 2)}  y = {n(ym, 2)} m\n|v| = {n(math.hypot(u, vv), 2)} m/s\nP = {n(P / 1000, 1)} kPa")
            self.hover_phi = math.degrees(math.atan2(abs(ym), -xm))
        else:
            self.keluar()

    def keluar(self):
        self.tip, self.hover_phi = None, None


# ---------------------------------------------------------------------
# APLIKASI
# ---------------------------------------------------------------------
class Aplikasi:
    def __init__(self, root):
        self.root = root
        root.title("Simulasi Fluida Dinamis")
        root.configure(bg=BG)
        root.minsize(980, 600)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w, h = min(1280, int(sw * 0.94)), min(740, int(sh * 0.9))
        root.geometry(f"{w}x{h}+{(sw - w) // 2}+{max(0, (sh - h) // 2 - 20)}")
        self.F = self.buat_font()
        self.sims = {"pipa": Pipa(self), "tangki": Tangki(self), "sil": Silinder(self)}
        self.urut = ["pipa", "tangki", "sil"]
        self.sim = self.sims["pipa"]
        self.jeda = False
        self.kec = 1.0
        self.fps = {"tampil": False, "n": 0, "t": time.perf_counter(), "judul": "Simulasi Fluida Dinamis"}
        self.W = self.H = self.GW = self.GH = 0
        self.kotor = True
        self.tile_cache = None
        self.penuh = False
        self._tween = None
        self.demo, self._demo_id, self._demo_dalam = None, None, False
        self.tombol_sken = []
        self.bangun()
        self.pasang_tombol()
        self.ganti("pipa", pertama=True)
        self.t_lalu = time.perf_counter()
        root.after(30, self.putar)

    # ---- font
    def buat_font(self):
        ada = set(tkfont.families())
        pilih = lambda *n_: next((x for x in n_ if x in ada), n_[-1])
        ui = pilih("DM Sans", "Segoe UI", "Helvetica Neue", "Helvetica", "Arial")
        serif = pilih("Fraunces Black", "Georgia", "Times New Roman", "Times")
        S = (lambda u: (serif, u)) if serif == "Fraunces Black" else (lambda u: (serif, u, "bold"))
        mono = pilih("DM Mono", "Consolas", "Menlo", "DejaVu Sans Mono", "Courier New")
        return {
            "ui": (ui, 10), "ui_b": (ui, 10, "bold"), "kecil": (ui, 8), "tebal": (ui, 12, "bold"),
            "tebal_kecil": (ui, 9, "bold"), "judul_kecil": (ui, 10, "bold"), "mono": (mono, 10),
            "mono_kecil": (mono, 8), "besar": S(30), "judul": S(14),
            "merek": S(17), "angka": S(17), "angka_kecil": S(13), "lede": (ui, 8),
        }

    # ---- susunan jendela
    def kartu(self, parent, **grid):
        """Panel dengan bingkai tinta dan bayangan keras."""
        luar = tk.Frame(parent, bg=BG)
        luar.grid(**grid)
        tk.Frame(luar, bg=INK).place(x=5, y=5, relwidth=1, relheight=1, width=-5, height=-5)
        muka = tk.Frame(luar, bg=PANEL, highlightbackground=INK, highlightthickness=2)
        muka.place(x=0, y=0, relwidth=1, relheight=1, width=-5, height=-5)
        return muka

    def bangun(self):
        r, F = self.root, self.F
        r.columnconfigure(0, weight=1)
        r.rowconfigure(1, weight=1)
        self.l_hint = tk.Label(r, bg=SOROT, fg=INK, font=F["ui"], justify="left", anchor="w", padx=12, pady=4,
                               highlightthickness=2, highlightbackground=INK)
        self.l_hint.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 10))
        self.bar_sken = tk.Frame(r, bg=BG)
        self.bar_sken.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 6))
        tk.Label(self.bar_sken, text="COBA SKENARIO", bg=BG, fg=SOFT, font=F["mono_kecil"]).pack(side="left", padx=(0, 8))
        self.kotak_sken = tk.Frame(self.bar_sken, bg=BG)
        self.kotak_sken.pack(side="left")
        self.l_kec = tk.Label(self.bar_sken, text="1,0\u00d7", bg=BG, fg=ORANYE, font=F["mono"], width=5)
        self.l_kec.pack(side="right")
        self.s_kec = tk.Scale(self.bar_sken, from_=0.2, to=3.0, resolution=0.1, orient="horizontal", showvalue=False, bd=0,
                              highlightthickness=0, troughcolor=TANAH, bg=BG, activebackground=SOROT, sliderlength=18,
                              width=10, length=150, command=self.ubah_kec)
        self.s_kec.set(1.0)
        self.s_kec.pack(side="right")
        tk.Label(self.bar_sken, text="Kecepatan animasi", bg=BG, fg=INK, font=F["ui_b"]).pack(side="right", padx=(0, 8))
        # bilah atas
        bar = tk.Frame(r, bg=BG)
        bar.grid(row=0, column=0, sticky="ew", padx=16, pady=(10, 4))
        tk.Label(bar, text="LAB", bg=BG, fg=INK, font=F["merek"]).pack(side="left")
        tk.Label(bar, text=" FLUIDA ", bg=SOROT, fg=INK, font=F["merek"]).pack(side="left", padx=4)
        tk.Label(bar, text="DINAMIS", bg=BG, fg=INK, font=F["merek"]).pack(side="left")
        tk.Label(bar, text="  Fisika Dasar 1 \u00b7 Kelompok 7", bg=BG, fg=SOFT, font=F["mono_kecil"]).pack(side="left", pady=(6, 0))
        self.tab = {}
        for i, k in enumerate(reversed(self.urut)):
            s = self.sims[k]
            b = tk.Button(bar, text=f" {s.no}  {s.nama.split(' ')[0] if k != 'sil' else 'Silinder'} ", font=F["ui_b"], relief="flat",
                          bd=0, highlightthickness=2, highlightbackground=INK, bg=PANEL, fg=INK,
                          activebackground=SOROT, cursor="hand2", padx=8, pady=3, command=lambda kk=k: self.ganti(kk))
            b.pack(side="right", padx=(8, 0))
            self.tab[k] = b
        self.tombol_pane = {}
        for kunci_pane, teks in (("panduan", " Panduan "), ("hitung", " Hitungan ")):
            b = tk.Button(bar, text=teks, font=F["ui_b"], relief="flat", bd=0, highlightthickness=2, highlightbackground=INK,
                          bg=BG, fg=INK, activebackground=SOROT, cursor="hand2", padx=6, pady=3,
                          command=lambda kk=kunci_pane: self.buka_pane(kk))
            b.pack(side="right", padx=(8, 0) if kunci_pane == "hitung" else (22, 0))
            self.tombol_pane[kunci_pane] = b
        # badan: kiri simulasi + grafik, kanan panel kontrol
        badan = tk.Frame(r, bg=BG)
        badan.grid(row=1, column=0, sticky="nsew", padx=12, pady=(4, 8))
        badan.columnconfigure(0, weight=1)
        badan.rowconfigure(0, weight=3, uniform="a")
        badan.rowconfigure(1, weight=2, uniform="a")
        badan.columnconfigure(1, weight=0, minsize=340)
        sm = self.kartu(badan, row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 8))
        self.stage = tk.Canvas(sm, bg=PANEL, highlightthickness=0)
        self.stage.pack(fill="both", expand=True)
        gm = self.kartu(badan, row=1, column=0, sticky="nsew", padx=(0, 10))
        self.graf = tk.Canvas(gm, bg=PANEL, highlightthickness=0)
        self.graf.pack(fill="both", expand=True)
        self.kartu_grafik = gm
        self.pane_frame, self.kolom = self.bikin_kolom(gm, False)
        self.kartu_panduan = self.kartu(badan, row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 10))
        self.kartu_panduan.master.grid_remove()
        self.panduan_frame, self.kolom_p = self.bikin_kolom(self.kartu_panduan, True)
        self.panduan_frame.pack(fill="both", expand=True)
        self.pane = None
        pm = self.kartu(badan, row=0, column=1, rowspan=2, sticky="nsew")
        self.bangun_panel(pm)
        self.stage.bind("<Configure>", lambda e: self.ukuran())
        self.graf.bind("<Configure>", lambda e: self.ukuran())
        self.stage.bind("<Button-1>", lambda e: self.sim.tekan(e.x, e.y))
        self.stage.bind("<B1-Motion>", lambda e: self.sim.gerak(e.x, e.y, True))
        self.stage.bind("<Motion>", lambda e: self.sim.gerak(e.x, e.y, False))
        self.stage.bind("<ButtonRelease-1>", lambda e: self.sim.lepas())
        self.stage.bind("<Leave>", lambda e: self.sim.keluar())

    def bikin_kolom(self, parent, besar):
        """Dua kolom teks bergulir untuk panel Hitungan dan Panduan."""
        F = self.F
        fr = tk.Frame(parent, bg=PANEL)
        fr.columnconfigure(0, weight=1, uniform="k")
        fr.columnconfigure(1, weight=1, uniform="k")
        fr.rowconfigure(0, weight=1)
        ui, mono = F["ui"][0], F["mono"][0]
        uk, mk = (12, 11) if besar else (10, 9)
        daftar = []
        for i in range(2):
            t = tk.Text(fr, wrap="word", bd=0, bg=PANEL, fg=INK, padx=22 if besar else 16, pady=14 if besar else 8,
                        state="disabled", cursor="arrow", highlightthickness=0, spacing1=3 if besar else 1,
                        spacing3=3 if besar else 1, font=(mono, mk), insertwidth=0)
            t.grid(row=0, column=i, sticky="nsew")
            t.tag_configure("h", font=(ui, uk, "bold"), foreground=INK, spacing1=8)
            t.tag_configure("k", font=(ui, uk + 2 if besar else uk, "bold"), foreground=self.sim.aksen if hasattr(self, "sim") else INK, spacing1=10)
            t.tag_configure("f", font=(mono, mk), foreground=SOFT, lmargin1=12, lmargin2=12)
            t.tag_configure("s", font=(mono, mk), foreground=INK, lmargin1=12, lmargin2=12)
            t.tag_configure("r", font=(mono, mk, "bold"), foreground=INK, lmargin1=12, lmargin2=12, background=SOROT)
            t.tag_configure("c", font=(ui, uk - 1), foreground=SOFT, spacing1=6)
            t.tag_configure("t", font=(ui, uk), foreground=INK, lmargin1=12, lmargin2=26 if besar else 12)
            daftar.append(t)
        tk.Frame(fr, bg=GRID, width=2).grid(row=0, column=0, sticky="nse")
        return fr, daftar

    def bangun_panel(self, p):
        F = self.F
        p.configure(padx=12, pady=6)
        kop = tk.Frame(p, bg=PANEL)
        kop.pack(fill="x")
        self.l_no = tk.Label(kop, bg=PANEL, font=F["besar"])
        self.l_no.pack(side="left")
        self.l_nama = tk.Label(kop, bg=PANEL, fg=INK, font=F["judul"], justify="left", wraplength=240, anchor="w")
        self.l_nama.pack(side="left", padx=(8, 0))
        self.l_lede = tk.Label(p, bg=PANEL, fg=INK, font=F["lede"], justify="left", wraplength=300, anchor="w")
        self.l_lede.pack(fill="x", pady=(0, 2))
        self.kotak_slider = tk.Frame(p, bg=PANEL)
        self.kotak_slider.pack(fill="x")
        self.kotak_tile = tk.Frame(p, bg=PANEL)
        self.kotak_tile.pack(fill="x", pady=(4, 0))
        self.kotak_tile.columnconfigure(0, weight=1, uniform="t")
        self.kotak_tile.columnconfigure(1, weight=1, uniform="t")
        self.l_status = tk.Label(p, bg=PANEL, fg=INK, font=F["ui_b"], justify="left", anchor="w", wraplength=290,
                                 highlightthickness=2, highlightbackground=INK, padx=8, pady=3)
        self.l_status.pack(fill="x", pady=(5, 0))
        bt = tk.Frame(p, bg=PANEL)
        bt.pack(fill="x", pady=(6, 0))
        for i in range(3):
            bt.columnconfigure(i, weight=1, uniform="b")
        mk = lambda teks, cmd, col: tk.Button(bt, text=teks, command=cmd, font=F["ui_b"], relief="flat", bd=0, bg=PANEL, fg=INK,
                                               activebackground=SOROT, highlightthickness=2, highlightbackground=INK,
                                               cursor="hand2", pady=4).grid(row=0, column=col, sticky="ew", padx=3)
        self.b_jeda = tk.Button(bt, text="Jeda", command=self.toggle_jeda, font=F["ui_b"], relief="flat", bd=0, bg=PANEL, fg=INK,
                                activebackground=SOROT, highlightthickness=2, highlightbackground=INK, cursor="hand2", pady=4)
        self.b_jeda.grid(row=0, column=0, sticky="ew", padx=3)
        tk.Button(bt, text="Ulang", command=self.ulang, font=F["ui_b"], relief="flat", bd=0, bg=PANEL, fg=INK,
                  activebackground=SOROT, highlightthickness=2, highlightbackground=INK, cursor="hand2", pady=4
                  ).grid(row=0, column=1, sticky="ew", padx=3)
        self.b_demo = tk.Button(bt, text="Demo \u25b6", command=self.toggle_demo, font=F["ui_b"], relief="flat", bd=0, bg=PANEL,
                                fg=INK, activebackground=SOROT, highlightthickness=2, highlightbackground=INK,
                                cursor="hand2", pady=4)
        self.b_demo.grid(row=0, column=2, sticky="ew", padx=3)

    def pasang_tombol(self):
        r = self.root

        def aman(fn):
            return lambda e: None if self._fokus_ketik() else fn()
        r.bind("<space>", aman(self.toggle_jeda))
        r.bind("1", aman(lambda: self.ganti("pipa")))
        r.bind("2", aman(lambda: self.ganti("tangki")))
        r.bind("3", aman(lambda: self.ganti("sil")))
        r.bind("<Key-r>", aman(self.atur_ulang))
        r.bind("<Key-a>", aman(self.toggle_demo))
        r.bind("<Key-d>", aman(self.toggle_fps))
        r.bind("<F11>", lambda e: self.layar_penuh(not self.penuh))
        r.bind("<Key-h>", aman(lambda: self.buka_pane("hitung")))
        r.bind("<F1>", lambda e: self.buka_pane("panduan"))
        r.bind("<Escape>", lambda e: self.buka_pane(None) if self.pane else (self.layar_penuh(False) if self.penuh else None))
        self.stage.bind("<Button-1>", lambda e: (self.root.focus_set(), self.sim.tekan(e.x, e.y)))

    # ---- kontrol
    def ganti(self, kunci, pertama=False):
        if not self._demo_dalam:
            self.hentikan_demo()
        self.sim.keluar()
        self.sim = self.sims[kunci]
        s = self.sim
        for k, b in self.tab.items():
            aktif = k == kunci
            b.configure(bg=s.aksen if aktif else PANEL, fg="white" if aktif else INK)
        self.l_no.configure(text=s.no, fg=s.aksen)
        self.l_nama.configure(text=s.nama.upper())
        self.l_lede.configure(text=s.lede)
        self.l_hint.configure(text="Tip: " + s.petunjuk)
        for w in self.kotak_slider.winfo_children():
            w.destroy()
        self.slider = {}
        self.entri = {}
        for kunci_p, label, lo, hi, res, sat, des, awal in s.spek:
            baris = tk.Frame(self.kotak_slider, bg=PANEL)
            baris.pack(fill="x", pady=(3, 0))
            tk.Label(baris, text=label, bg=PANEL, fg=INK, font=self.F["ui"]).pack(side="left")
            tk.Label(baris, text=sat, bg=PANEL, fg=SOFT, font=self.F["mono_kecil"], width=5, anchor="w").pack(side="right")
            var = tk.StringVar()
            en = tk.Entry(baris, textvariable=var, width=7, justify="right", font=self.F["mono"], relief="flat", bd=0,
                          bg=BG, fg=s.aksen, insertbackground=INK, highlightthickness=2, highlightbackground=INK,
                          highlightcolor=s.aksen)
            en.pack(side="right", ipady=1)
            for ev in ("<Return>", "<KP_Enter>", "<FocusOut>"):
                en.bind(ev, lambda e, kk=kunci_p: self.dari_ketik(kk, e))
            en.bind("<Escape>", lambda e, kk=kunci_p: self.batal_ketik(kk))
            self.entri[kunci_p] = en
            sc = tk.Scale(self.kotak_slider, from_=lo, to=hi, resolution=res, orient="horizontal", showvalue=False, bd=0,
                          highlightthickness=0, troughcolor=TANAH, bg=PANEL, activebackground=SOROT, sliderlength=18, width=10,
                          command=lambda v, kk=kunci_p: self.dari_slider(kk, float(v)))
            sc.set(s.p[kunci_p])
            sc.pack(fill="x")
            sc.configure(fg=s.aksen)
            self.slider[kunci_p] = (sc, var, sat, des)
            var.set(n(s.p[kunci_p], des))
        self.tile_widgets = []
        for w in self.kotak_tile.winfo_children():
            w.destroy()
        for i in range(4):
            fr = tk.Frame(self.kotak_tile, bg=BG, highlightbackground=INK, highlightthickness=2)
            fr.grid(row=i // 2, column=i % 2, sticky="nsew", padx=3, pady=2)
            la = tk.Label(fr, bg=BG, fg=SOFT, font=self.F["mono_kecil"], anchor="w", wraplength=122, justify="left")
            la.pack(fill="x", padx=6, pady=(2, 0))
            va = tk.Label(fr, bg=BG, fg=INK, font=self.F["angka"], anchor="w")
            va.pack(fill="x", padx=6, pady=(0, 1))
            self.tile_widgets.append((fr, la, va))
        self._tween = None
        for w in self.kotak_sken.winfo_children():
            w.destroy()
        self.tombol_sken = []
        for i, sk in enumerate(s.skenario):
            b = tk.Button(self.kotak_sken, text=sk[0], font=self.F["ui_b"], relief="flat", bd=0, bg=PANEL, fg=INK,
                          activebackground=SOROT, highlightthickness=2, highlightbackground=INK, cursor="hand2",
                          padx=10, pady=2, command=lambda ii=i: self.jalankan_skenario(ii))
            b.pack(side="left", padx=(0, 8))
            self.tombol_sken.append(b)
        self.tile_cache = None
        self.kotor = True
        self.ukuran()

    def dari_slider(self, kunci, nilai):
        if getattr(self, "_sinkron", False):
            return
        res = next(x[4] for x in self.sim.spek if x[0] == kunci)
        if abs(nilai - self.sim.p[kunci]) < res * 0.5 + 1e-9:     # Tk memanggil slider belakangan, abaikan pembulatannya
            return
        self.hentikan_demo()
        self.set_param(kunci, nilai, dari_slider=True)

    def set_param(self, kunci, nilai, dari_slider=False):
        s = self.sim
        s.p[kunci] = nilai
        self._tulis(kunci, nilai)
        sc = self.slider[kunci][0]
        if not dari_slider:                                # digeser lewat mouse di simulasi
            self._sinkron = True
            sc.set(nilai)
            self._sinkron = False
        s.recalc()
        self.kotor = True

    def jalankan_skenario(self, i):
        if not self._demo_dalam:
            self.hentikan_demo()
        if self._tween is not None:
            return
        s = self.sim
        judul, _, narasi, target = s.skenario[i]
        s.reset_param()
        self.root.focus_set()
        self._segarkan_semua()
        s.clock = 0.0
        self.l_hint.configure(text=f"{judul}. {narasi}")
        spek = {x[0]: x for x in s.spek}
        dari = {k: s.p[k] for k in target}
        ke = {k: min(max(v, spek[k][2]), spek[k][3]) for k, v in target.items()}
        token = object()
        self._tween = token
        for b in self.tombol_sken:
            b.configure(state="disabled")
        N = 36

        def langkah(f=1):
            if self._tween is not token:
                return
            t = f / N
            e = 2 * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2
            for k in ke:
                res = spek[k][4]
                v = ke[k] if f >= N else round((dari[k] + (ke[k] - dari[k]) * e) / res) * res
                self.set_param(k, v)
            if f < N:
                self.root.after(16, langkah, f + 1)
            else:
                self._tween = None
                for b in self.tombol_sken:
                    b.configure(state="normal")
        langkah()

    def buka_pane(self, kunci):
        if kunci == self.pane:
            kunci = None
        self.pane = kunci
        for k, b in self.tombol_pane.items():
            b.configure(bg=SOROT if k == kunci else BG)
        self.pane_frame.place_forget()
        self.kartu_panduan.master.grid_remove()
        if kunci == "hitung":
            self.pane_frame.place(x=0, y=0, relwidth=1, relheight=1)
        elif kunci == "panduan":
            self.kartu_panduan.master.grid()
            self.kartu_panduan.master.tkraise()
        self.isi_teks()

    def isi_teks(self):
        if self.pane is None:
            return
        if self.pane == "hitung":
            baris, kolom = self.sim.hitungan(), self.kolom
        else:
            baris, kolom = PANDUAN, self.kolom_p
        grup = []                                           # tiap langkah = satu kelompok baris
        for jenis, isi in baris:
            if jenis in ("h", "k") or not grup:
                grup.append([])
            grup[-1].append((jenis, isi))
        panjang = [len(g) for g in grup]
        titik = min(range(1, len(grup)), key=lambda i: abs(sum(panjang[:i]) - sum(panjang[i:]))) if len(grup) > 1 else 1
        for t, gs in zip(kolom, (grup[:titik], grup[titik:])):
            t.configure(state="normal")
            t.delete("1.0", "end")
            for g in gs:
                for jenis, isi in g:
                    t.insert("end", isi + "\n", jenis)
            t.configure(state="disabled")
            t.yview_moveto(0)

    def toggle_jeda(self):
        self.jeda = not self.jeda
        self.b_jeda.configure(text="Main" if self.jeda else "Jeda")

    def ulang(self):
        self.sim.mulai_ulang()
        self.sim.clock = 0.0

    def atur_ulang(self):
        self.sim.reset_param()
        self._segarkan_semua()
        self.kotor = True

    def _segarkan_semua(self):
        for kunci, (sc, var, sat, des) in self.slider.items():
            self._sinkron = True
            sc.set(self.sim.p[kunci])
            self._sinkron = False
            var.set(n(self.sim.p[kunci], des))

    def _fokus_ketik(self):
        try:
            return isinstance(self.root.focus_get(), tk.Entry)
        except (KeyError, tk.TclError):
            return False

    def _tulis(self, kunci, nilai):
        sc, var, sat, des = self.slider[kunci]
        try:
            if self.root.focus_get() is self.entri[kunci]:
                return
        except (KeyError, tk.TclError):
            pass
        var.set(n(nilai, des))

    def dari_ketik(self, kunci, e=None):
        if kunci not in self.slider:
            return
        self.hentikan_demo()
        sc, var, sat, des = self.slider[kunci]
        spek = next(x for x in self.sim.spek if x[0] == kunci)
        lo, hi = spek[2], spek[3]
        teks = var.get().strip().replace("\u2212", "-").replace(",", ".")
        teks = "".join(ch for ch in teks if ch in "0123456789.-+eE")
        try:
            nilai = float(teks)
        except ValueError:
            var.set(n(self.sim.p[kunci], des))
            self.l_hint.configure(text=f"Angka tidak terbaca. Ketik angka saja, misalnya {n(spek[-1], des)}.")
            return
        asli = nilai
        nilai = min(max(nilai, lo), hi)
        if nilai != asli:
            self.l_hint.configure(text=f"{spek[1]} dibatasi antara {n(lo, des)} dan {n(hi, des)} {sat}.")
        var.set(n(nilai, des))
        self.set_param(kunci, nilai)
        if e is not None and e.keysym in ("Return", "KP_Enter"):
            self.root.focus_set()

    def batal_ketik(self, kunci):
        sc, var, sat, des = self.slider[kunci]
        var.set(n(self.sim.p[kunci], des))
        self.root.focus_set()

    def toggle_demo(self):
        if self.demo is not None:
            self.hentikan_demo()
            return
        self.demo = 0
        self.b_demo.configure(text="Stop demo", bg=SOROT)
        self.demo_langkah()

    def demo_langkah(self):
        if self.demo is None:
            return
        kunci, i = DEMO[self.demo % len(DEMO)]
        self._demo_dalam = True
        try:
            if self.sim.kunci != kunci:
                self.ganti(kunci)
            self._tween = None
            self.jalankan_skenario(i)
        finally:
            self._demo_dalam = False
        self.demo += 1
        self._demo_id = self.root.after(11000, self.demo_langkah)

    def hentikan_demo(self):
        if self.demo is None:
            return
        self.demo = None
        if self._demo_id is not None:
            self.root.after_cancel(self._demo_id)
            self._demo_id = None
        self.b_demo.configure(text="Demo \u25b6", bg=PANEL)

    def ubah_kec(self, v):
        self.kec = float(v)
        self.l_kec.configure(text=f"{n(self.kec, 1)}\u00d7")

    def toggle_fps(self):
        self.fps["tampil"] = not self.fps["tampil"]
        if not self.fps["tampil"]:
            self.root.title(self.fps["judul"])

    def layar_penuh(self, nyala):
        self.penuh = nyala
        self.root.attributes("-fullscreen", nyala)

    # ---- ukuran dan gambar
    def ukuran(self):
        W, H = self.stage.winfo_width(), self.stage.winfo_height()
        GW, GH = self.graf.winfo_width(), self.graf.winfo_height()
        if W < 50 or H < 50 or GW < 50 or GH < 50:
            return
        if (W, H, GW, GH) != (self.W, self.H, self.GW, self.GH):
            self.W, self.H, self.GW, self.GH = W, H, GW, GH
            self.kotor = True

    def gambar_statis(self):
        s = self.sim
        self.stage.delete("all")
        self.graf.delete("all")
        s.stage_static(self.stage, self.W, self.H, self.F)
        s.graf_static(self.graf, self.GW, self.GH, self.F)
        self.stage.tag_raise("dy")
        self.kotor = False
        if self.pane == "hitung":
            self.isi_teks()

    def perbarui_panel(self):
        s = self.sim
        data = s.tiles()
        st = s.status()
        kunci = (tuple((a, b) for a, b, _, _ in data), st)
        if kunci == self.tile_cache:
            return
        self.tile_cache = kunci
        for (fr, la, va), (lab, val, sat, utama) in zip(self.tile_widgets, data):
            la.configure(text=lab)
            teks_v = f"{val} {sat}"
            va.configure(text=teks_v, fg=ORANYE if utama else INK,
                         font=self.F["angka_kecil"] if len(teks_v) > 10 else self.F["angka"])
        teks, level = st
        warna = {"baik": HIJAU, "peringatan": "#A85F00", "buruk": MERAH}[level]
        self.l_status.configure(text=teks, highlightbackground=warna, fg=INK)

    def putar(self):
        now = time.perf_counter()
        dt = min(now - self.t_lalu, 0.05)
        self.t_lalu = now
        try:
            if self.W:
                if self.kotor:
                    self.gambar_statis()
                s = self.sim
                if not self.jeda:
                    s.step(dt * self.kec)
                self.stage.delete("dy")
                self.graf.delete("gd")
                s.stage_dyn(self.stage, self.F)
                s.graf_dyn(self.graf, self.F)
                self.perbarui_panel()
            self.hitung_fps(now)
        except Exception as err:                       # satu galat tidak boleh mematikan animasi
            if not getattr(self, "_galat", False):
                import traceback
                self._galat = True
                rincian = traceback.format_exc()
                print("Galat gambar di simulasi", self.sim.nama, "\n" + rincian)
                try:
                    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galat.txt"), "w", encoding="utf-8") as f:
                        f.write(rincian)
                except Exception:
                    pass
                self.l_hint.configure(text="Ada galat saat menggambar: " + repr(err) + ". Rinciannya ada di terminal dan galat.txt.")
        sisa = max(1, int((1 / 60 - (time.perf_counter() - now)) * 1000))
        self.root.after(sisa, self.putar)

    def hitung_fps(self, now):
        self.fps["n"] += 1
        if now - self.fps["t"] >= 0.5:
            f = self.fps["n"] / (now - self.fps["t"])
            self.fps["n"], self.fps["t"] = 0, now
            self.fps["nilai"] = f
            if self.fps["tampil"]:
                self.root.title(f"Simulasi Fluida Dinamis  |  {f:.0f} fps")
                print(f"  {f:4.1f} fps")


def main():
    if sys.platform == "win32":                        # tampilan tajam di layar Windows berskala
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    muat_font_bawaan()
    root = tk.Tk()
    Aplikasi(root)
    root.mainloop()


if __name__ == "__main__":
    main()
