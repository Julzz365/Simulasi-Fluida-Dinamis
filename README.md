# SIMULASI FLUIDA DINAMIS

**Tugas Fisika Dasar 1 - Kelompok 7**

**Dosen Pengampu : ALDO NOVAZNURSYAH COSTRADA S.Si, M.Si**

*Repo ini Diperbarui pada 24 Desember 2026. Pada repo terbaru ini membuat tampilan lab web dibuat ulang dan ditambah skenario satu klik, laci grafik, dan mode fokus. Isi tiga simulasinya sama dengan versi yang dipresentasikan. Tampilan yang dipresentasikan masih tersedia di [varian/lab-awal.html]([varian/lab-awal.html](https://Julzz365.github.io/Simulasi-Fluida-Dinamis/varian/lab-awal.html)).*

## ANGGOTA KELOMPOK
| No | Nama | NIM | 
|---|---|---|
| 1 | *Muhammad Julanda Azizi* | *2611513021* | 
| 2 | *Sabrina Aulia* | *2611512025* |
| 3 | *Nazhifah Zahra Andela* | *2611513023* | 
| 4 | *Muhammad Daffa' Alfiros* | *2611511009* |
| 5 | *Muhammad Faiz Sufy* | *2611513013* |

---

Proyek ini punya dua bagian: **lab interaktif di web** (`index.html`) dan **program Python** (`simulasi_fluida.py`). Keduanya menampilkan tiga kasus fluida dinamis:

| Simulasi | Konsep fisika |
|---|---|
| **1. Tangki bocor** | Hukum Torricelli, gerak parabola |
| **2. Pipa menyempit** | Persamaan kontinuitas dan persamaan Bernoulli |
| **3. Aliran melewati silinder** | Persamaan Bernoulli, tekanan di sekitar benda |

## LAB SIMULASI (WEB)

Selain program Python, repositori ini punya **lab simulasi** nya di `index.html`: halaman web yang bisa dibuka langsung di browser (tanpa instal apa pun) dan cocok dipakai saat presentasi.

**▶ Klik Link di samping untuk membuka Web Lab Simulasi Fluida Dinamis nya : [Buka Lab Fluida Dinamis](https://Julzz365.github.io/Simulasi-Fluida-Dinamis/)**  (tanpa instal apa pun, bisa dari laptop atau HP)

Pada Web Lab Simulasi ini dapat di ubah dengan cara tarik sendiri atau ketik angka sendiri, sehingga hasilnya langsung berubah.

Adapun isi dari web lab simulasi fluida dinamis yang kami buat, di antaranya :

- **Tiga simulasi:** pipa menyempit, tangki bocor, dan aliran melewati silinder.
- **Satu layar penuh, tanpa scroll ke bawah:** panel kiri berisi penjelasan singkat dan pengaturan angka, bagian tengah berisi simulasi, panel kanan menampilkan hasil ukur secara langsung. Tampilannya mirip buku catatan praktikum: kertas krem bertitik, tinta hitam, dan satu warna aksen untuk tiap percobaan.
- **Tombol Skenario:** satu klik, slider bergerak sendiri ke kondisi yang menarik, lalu catatan kuning menjelaskan apa yang terjadi. Tiap percobaan punya tiga skenario:
  - *Pipa:* selang taman dipencet, hampir kavitasi, minyak bukan air.
  - *Tangki:* tangki di Bulan, lubang paling pas (jangkauan terjauh), bocor halus.
  - *Silinder:* sungai deras, udara bukan air, kavitasi di silinder.
- **Laci Grafik, Hitungan, dan Panduan:** tiga tombol di bawah simulasi membuka panel dari bawah. *Grafik* menampilkan kurva tekanan dan kecepatan, *Hitungan* menampilkan rumus yang sudah diisi angka, dan *Panduan* berisi cara pakai serta contoh pemakaian nyata.
- **Kontrol waktu:** tombol Jeda atau Putar, kecepatan animasi 0,25×, 0,5×, atau 1×, dan tombol *Kembali ke angka awal* untuk mengembalikan semua angka ke bawaan.
- **Mode fokus dan layar penuh:** panel samping bisa disembunyikan supaya simulasi tampil besar. Cocok untuk presentasi, karena angka terbaca dari kursi paling belakang.
- **Bisa di drag langsung:** tarik penyempitan pipa, pindahkan lubang tangki, ubah tinggi air, atau geser silinder. Angka dan grafik berubah seketika.
- **Bisa diisi angka:** tiap parameter punya slider dan kotak angka. Ketik nilainya langsung kalau mau angka yang tepat.
- **Kursor sebagai alat ukur:** gerakkan kursor di atas pipa atau aliran untuk membaca kecepatan dan tekanan di titik itu.
- **Persamaan dengan angka:** panel kanan menampilkan rumus yang sudah diisi nilai dari simulasi, jadi bisa dijelaskan langkah demi langkah.
- Ada tema terang dan gelap, serta tampilan yang rapi di HP (panel disusun satu per satu dan dipilih lewat tombol navigasi di bawah).
- **Mode pembanding:** tekan *Simpan sebagai pembanding*, lalu ubah angkanya (misalnya air diganti minyak, atau gravitasi Bumi diganti Bulan). Hasil lama muncul sebagai garis putus-putus di grafik dan selisihnya tampil di kartu hasil.
- **Pintasan keyboard:** `Spasi` jeda/putar, `1` `2` `3` ganti simulasi, `B` simpan atau hapus pembanding, `T` ganti tema, `F` mode fokus.

![Lab pipa menyempit](gambar/lab_pipa.png)

![Lab tangki bocor](gambar/lab_tangki.png)

![Lab silinder, tema gelap](gambar/lab_silinder_gelap.png)

Tampilan lain dengan isi yang sama tersedia di folder `varian/`: [Studio](varian/lab-studio.html), [Kebun](varian/lab-kebun.html), [Retro](varian/lab-retro.html), dan [Taman air](varian/lab-taman-air.html). Semuanya memakai mesin simulasi yang sama, hanya tampilannya yang berbeda.

### CARA BUKA

- **Paling cepat:** unduh repositori ini, lalu klik dua kali `index.html`.
- **Lewat link (GitHub Pages):** di repositori GitHub, buka **Settings → Pages**, pada *Build and deployment* pilih **Deploy from a branch**, pilih branch `main` dan folder `/ (root)`, lalu **Save**. Setelah satu sampai dua menit, lab bisa dibuka di `https://Julzz365.github.io/Simulasi-Fluida-Dinamis/`.

## PROGRAM PYTHON (INPUT LEWAT TERMINAL)

### Tampilan

![Simulasi tangki bocor](gambar/demo_tangki.gif)

![Simulasi aliran melewati silinder](gambar/demo_silinder.gif)

![Simulasi pipa menyempit](gambar/demo_pipa.gif)

## Cara Menjalankan

### Opsi A — Google Colab (tanpa instal apa pun)

Jalankan tiga baris berikut di satu cell Colab :

```python
!git clone https://github.com/Julzz365/Simulasi-Fluida-Dinamis.git
%cd Simulasi-Fluida-Dinamis
%run simulasi_fluida.py
```

Ketik angka di kotak input yang muncul, lalu tekan **Play**, sehingga animasi jadi tampil.

### Opsi B — Komputer sendiri

Butuh Python 3.9 atau lebih baru.

```bash
pip install -r requirements.txt
python simulasi_fluida.py
```

Jendela animasi akan terbuka dengan tema kertas krem yang sama seperti lab web: bingkai tinta hitam, biru untuk air dan tekanan, oranye untuk kecepatan. Di jendela itu:

- **Slider** di bagian bawah mengubah angka secara langsung (tinggi air, tinggi lubang, diameter, gravitasi; jari-jari, kecepatan, tekanan, massa jenis; ukuran silinder).
- **Tombol Jeda**, **Ulang**, dan slider **Kecepatan ×** mengatur jalannya animasi. Tombol **spasi** juga untuk jeda.
- **Mouse:** seret titik oranye (lubang tangki, penyempitan pipa, atau ukuran silinder) dan titik putih (permukaan air). Arahkan kursor ke air, pancuran, pipa, atau aliran untuk melihat nilai kecepatan dan tekanan di titik itu.

Tutup jendelanya untuk kembali ke menu. Teks di terminal berwarna otomatis; matikan dengan variabel lingkungan `NO_COLOR=1`. Kalau komputer tidak punya layar grafik, animasi otomatis disimpan sebagai file GIF (`hasil_tangki.gif`, `hasil_pipa.gif`, `hasil_silinder.gif`). Di Google Colab animasi tampil sebagai pemutar (slider dan mouse hanya aktif di jendela komputer).

> Di VS Code, jalankan lewat **terminal** (`python simulasi_fluida.py`), bukan lewat Interactive Window.

## Cara Pakai

Program menampilkan menu. Pilih `1` (tangki bocor), `2` (pipa menyempit), atau `3` (aliran melewati silinder), lalu isi angkanya satu per satu. Tekan **ENTER** tanpa mengetik apa pun untuk memakai nilai bawaan (angka dalam tanda kurung siku). Koma desimal (`2,5`) dan titik (`2.5`) sama-sama diterima, dan angka yang tidak masuk akal akan ditolak dengan pesan yang jelas.

**Input Simulasi 3 (silinder):** kecepatan aliran jauh $U$ (3 m/s), jari-jari silinder (10 cm), massa jenis (1000 kg/m³), dan tekanan $P_\infty$ (101,3 kPa). Titik depan silinder bertekanan $P_\infty + \tfrac12\rho U^2$, sisi atas dan bawahnya paling cepat ($2U$) dengan tekanan $P_\infty - \tfrac32\rho U^2$.

**Input Simulasi 1 (tangki bocor)**

| Input | Satuan | Bawaan |
|---|---|---|
| Tinggi air di atas lubang ($H_0$) | m | 2,2 |
| Tinggi lubang dari tanah ($y_0$) | m | 0,6 |
| Percepatan gravitasi ($g$) | m/s² | 9,8 |
| Diameter lubang | cm | 8 |
| Luas penampang tangki ($A$) | m² | 1,0 |

**Input Simulasi 2 (pipa menyempit)**

| Input | Satuan | Bawaan |
|---|---|---|
| Tekanan awal ($P_1$) | kPa | 150 |
| Kecepatan awal ($v_1$) | m/s | 2 |
| Massa jenis fluida ($\rho$) | kg/m³ | 1000 |
| Jari-jari pipa bagian lebar ($r_1$) | cm | 8 |
| Jari-jari pipa bagian tersempit ($r_2$) | cm | 3,5 |

### Contoh keluaran (semua nilai bawaan)

```
=== HASIL PERHITUNGAN TANGKI BOCOR ===
 Kecepatan air keluar (awal) : 6.57 m/s
 Debit awal                  : 33.0 liter/detik
 Jangkauan pancaran (awal)   : 2.30 m
 Air turun sampai lubang     : 133 detik (2.2 menit)

=== HASIL PERHITUNGAN PIPA MENYEMPIT ===
 Perbandingan luas penampang : 5.22 kali lebih kecil di bagian sempit
 Kecepatan bagian lebar      : 2.00 m/s
 Kecepatan bagian tersempit  : 10.45 m/s
 Tekanan bagian lebar        : 150.0 kPa
 Tekanan bagian tersempit    : 97.4 kPa
```

## Manfaat dan Penerapan

**Adapun manfaat dari simulasi ini**

- **Memahami konsep.** Aliran, kecepatan, dan tekanan terlihat bergerak, jadi rumus kontinuitas, Bernoulli, dan Torricelli tidak hanya dihafalkan.
- **Mencoba tanpa alat.** Pertanyaan "bagaimana kalau?" (air diganti minyak, tangki dibawa ke Bulan, pipa dipersempit) dijawab cukup dengan mengubah satu angka.
- **Mengecek hitungan.** Hasil hitungan tangan dicocokkan dengan angka simulasi dan persamaan yang sudah terisi nilai.

**Fluida dinamis dipakai untuk apa**

| Simulasi | Contoh pemakaian nyata |
|---|---|
| Pipa menyempit | Venturimeter (mengukur debit dari beda tekanan), semprotan, dan karburator memanfaatkan tekanan rendah di bagian sempit. Penyempitan pembuluh darah juga mempercepat aliran dan menurunkan tekanan di titik itu. |
| Tangki bocor | Menghitung kecepatan keluar dan lama kosongnya menara air, tangki bahan bakar, dan wadah bocor. |
| Aliran melewati silinder | Memperkirakan tekanan angin atau arus air pada cerobong, tiang, dan pilar jembatan. |
| Kavitasi (tekanan negatif) | Pompa dan baling-baling kapal rusak oleh gelembung uap bila tekanan setempat terlalu rendah. |

> Simulasi ini memakai fluida ideal, jadi contoh nyata biasanya lebih rumit (ada kekentalan, turbulensi, dan gesekan).

## Landasan Teori

Fluida dianggap **ideal**: tidak termampatkan (massa jenis $\rho$ tetap), tidak kental (tanpa gesekan), dan alirannya tunak (*steady*).

**Persamaan kontinuitas.** Debit di setiap penampang pipa sama, sehingga penampang yang menyempit membuat fluida mengalir lebih cepat:

$$A_1 v_1 = A_2 v_2$$

**Persamaan Bernoulli.** Kekekalan energi pada fluida ideal. Pada pipa mendatar, kecepatan yang besar berarti tekanan yang kecil:

$$P + \tfrac{1}{2}\rho v^2 + \rho g h = \text{konstan}$$

**Hukum Torricelli.** Bernoulli antara permukaan air ($P_0$, $v \approx 0$) dan lubang ($P_0$, $v$) pada kedalaman $H$ memberi:

$$v = \sqrt{2gH}$$

**Tinggi air terhadap waktu.** Air yang keluar lewat lubang (luas $a$) mengurangi air di tangki (luas $A$): $A\,\dfrac{dH}{dt} = -a\sqrt{2gH}$, dengan solusi

$$H(t) = \left(\sqrt{H_0} - \frac{a}{A}\sqrt{\frac{g}{2}}\;t\right)^2$$

**Jangkauan pancaran.** Air keluar mendatar dari ketinggian $y_0$ lalu jatuh seperti gerak parabola, dengan waktu jatuh $t_f = \sqrt{2y_0/g}$:

$$x = v\,t_f = 2\sqrt{H\,y_0}$$

## Penjelasan Hasil Simulasi

### Simulasi 1 — Tangki bocor

- Makin tinggi air di atas lubang, makin cepat air keluar ($v = \sqrt{2gH}$). Karena air terus berkurang, **kecepatan keluar, debit, dan jangkauan pancaran ikut mengecil** selama animasi berjalan.
- Grafik $H(t)$ melengkung mendatar menjelang akhir: **penurunan air makin lambat**, sebab debit yang keluar makin kecil.
- Gambar tangki pada animasi hanyalah skema. Luas tangki ($A$) hanya memengaruhi *seberapa cepat* air turun. Pada ketinggian air yang sama, bentuk pancarannya tidak bergantung pada $A$.

### Simulasi 2 — Pipa menyempit

- Warna partikel menunjukkan kecepatan. Di bagian sempit partikel berubah dari biru ke merah dan jaraknya merenggang, artinya **kecepatan naik** (kontinuitas).
- Pada saat yang sama **tekanan turun** (Bernoulli). Dengan nilai bawaan, kecepatan naik dari 2 menjadi 10,45 m/s dan tekanan turun dari 150 menjadi 97,4 kPa.
- Setelah melewati bagian sempit, kecepatan dan tekanan **kembali ke nilai semula**, karena fluida dianggap ideal (tanpa kehilangan energi akibat gesekan).

### Simulasi 3 — Aliran melewati silinder

- Titik paling depan silinder adalah titik henti: aliran berhenti di sana, jadi **tekanan paling tinggi** ($P_\infty + \tfrac12\rho U^2$).
- Di sisi atas dan bawah silinder aliran paling cepat ($2U$), sehingga **tekanan paling rendah** ($P_\infty - \tfrac32\rho U^2$).
- Tekanan di permukaan hanya bergantung pada sudut, tidak pada ukuran silinder. Ukuran silinder hanya mengubah seberapa lebar aliran terdesak.
- Kalau $U$ dibesarkan sampai tekanan terendah negatif, terjadi **kavitasi**. Aplikasi menandainya dengan peringatan merah, dan model tidak berlaku lagi di titik itu.
- Karena fluida ideal, tekanan di belakang silinder kembali setinggi di depan. Di dunia nyata ada pusaran dan hambatan yang tidak muncul di model ini.

## Percobaan yang Bisa Dicoba

Ubah satu angka, biarkan sisanya bawaan, lalu bandingkan:

| Percobaan | Hasil | Kesimpulan |
|---|---|---|
| Diameter lubang 4 cm (bawaan 8 cm) | Waktu pengosongan 533 detik (bawaan 133 detik); $v$ awal tetap 6,57 m/s | Lubang yang lebih kecil memperlambat pengosongan, tetapi **tidak mengubah kecepatan keluar** |
| Diameter lubang 12 cm | Waktu pengosongan 59 detik | Waktu pengosongan berbanding terbalik dengan luas lubang |
| Gravitasi 1,62 m/s² (Bulan) | $v$ awal turun jadi 2,67 m/s, waktu pengosongan 328 detik; jangkauan awal tetap 2,30 m | Jangkauan $2\sqrt{H y_0}$ tidak bergantung pada $g$ |
| Tinggi air 4,4 m (bawaan 2,2 m) | $v$ awal 9,29 m/s (naik $\sqrt{2}$ kali), jangkauan 3,25 m | Air 2 kali lebih tinggi hanya menambah kecepatan $\sqrt{2}$ kali |
| $r_2$ = 6 cm (bawaan 3,5 cm) | $v$ sempit 3,56 m/s, $P$ sempit 145,7 kPa | Penyempitan yang kecil hanya sedikit mengubah kecepatan dan tekanan |
| $r_2$ = 2,5 cm | $v$ sempit 20,48 m/s, $P$ sempit −57,7 kPa | Tekanan negatif: di dunia nyata terjadi **kavitasi** (fluida menguap), model tidak berlaku lagi |
| Massa jenis 800 kg/m³ (minyak) | $P$ sempit 107,9 kPa (air: 97,4 kPa) | Penurunan tekanan sebanding dengan massa jenis fluida |

**Skenario satu klik di lab web** memuat beberapa percobaan di atas, jadi bisa dipakai buat demo cepat:

| Skenario | Yang terlihat |
|---|---|
| Selang taman dipencet | Lubang menyempit, kecepatan naik sekitar 11 m/s, tekanan turun tapi tetap positif |
| Hampir kavitasi | Pipa dipersempit habis, tekanan di leher pipa jatuh negatif |
| Minyak, bukan air | Penurunan tekanan lebih kecil karena massa jenis 800 kg/m³ |
| Tangki di Bulan | $g$ = 1,62 m/s²: semburan lebih pelan, tangki habis lebih lama |
| Lubang paling pas | Lubang di setengah tinggi air, jangkauan terjauh sekitar 4 m |
| Sungai deras | $U$ = 7 m/s, selisih tekanan depan dan atas silinder membesar |
| Kavitasi di silinder | $P_\infty$ 50 kPa dan $U$ 6 m/s, tekanan terendah jadi negatif |

## Batasan Model

- Fluida ideal: tanpa viskositas, tak termampatkan, aliran tunak.
- Hukum Torricelli dianggap berlaku jika lubang jauh lebih kecil daripada tangki (program memberi peringatan jika tidak).
- Pipa dianggap mendatar, sehingga suku $\rho g h$ pada Bernoulli saling meniadakan.
- Gambar pipa dan tangki berupa skema untuk visualisasi; bentuk penyempitan pipa dipilih halus agar aliran tampak mulus.

## Struktur Repositori

```
.
├── index.html             # lab interaktif versi web (buka di browser)
├── varian/                # tampilan lain dari lab web (Studio, Kebun, Retro, Taman air)
├── simulasi_fluida.py     # program Python (menu, input, perhitungan, animasi)
├── requirements.txt       # pustaka yang dibutuhkan
├── gambar/                # GIF animasi Python dan tangkapan layar lab web
└── README.md
```

## Referensi

- Halliday, D., Resnick, R., & Walker, J. *Fundamentals of Physics*. Wiley. (Bab Fluida)
- Young, H. D. & Freedman, R. A. *University Physics*. Pearson. (Bab Mekanika Fluida)
