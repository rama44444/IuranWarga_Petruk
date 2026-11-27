# ui.py
# File ini isinya tampilan aplikasi (GUI) pakai tkinter.
# Class AplikasiIuran cuma ngurus tampilan, semua pengolahan data
# diserahkan ke IuranService (di services.py).
# Isi: kartu ringkasan, tabel, pencarian, pengurutan, serta form tambah/ubah/hapus.
# Gaya tampilan: minimalis (warna terang, tombol datar, tabel bergaris tipis).

import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

from app.services import KOLOM_VALID
from app.validasi import JENIS_VALID, STATUS_VALID

# ---------------------------------------------------------
# Pengaturan tampilan (warna & font dikumpulkan di sini,
# jadi kalau mau ganti tema cukup ubah bagian ini saja)
# ---------------------------------------------------------
WARNA = {
    "latar": "#F4F6FA",        # warna latar jendela
    "putih": "#FFFFFF",        # latar kartu, tabel, kotak isian
    "teks": "#2D3436",         # teks utama
    "teks_abu": "#7F8C8D",     # teks pelengkap
    "garis": "#DFE3EB",        # garis tipis pembatas
    "utama": "#4F6BED",        # biru, tombol utama
    "utama_hover": "#3B54CC",  # biru lebih gelap waktu kursor di atas tombol
    "hijau": "#27AE60",
    "hijau_hover": "#1E8E4E",
    "merah": "#E74C3C",
    "merah_hover": "#C0392B",
    "abu": "#E4E8F0",          # tombol netral
    "abu_hover": "#D2D8E3",
    "baris_genap": "#F8F9FC",  # warna selang-seling baris tabel
    "pilih": "#DCE4FF",        # warna baris yang dipilih
}
FONT = ("Segoe UI", 10)
FONT_TEBAL = ("Segoe UI", 10, "bold")
FONT_JUDUL = ("Segoe UI", 18, "bold")
FONT_ANGKA = ("Segoe UI", 16, "bold")

# judul kolom yang tampil di tabel
JUDUL_KOLOM = {
    "id": "ID",
    "nama": "Nama Warga",
    "blok": "Blok",
    "jenis": "Jenis Iuran",
    "nominal": "Nominal",
    "bulan": "Bulan",
    "status": "Status",
}

# lebar tiap kolom (pixel)
LEBAR_KOLOM = {"id": 70, "nama": 220, "blok": 80, "jenis": 130,
               "nominal": 120, "bulan": 100, "status": 90}


def format_rupiah(angka):
    """Ubah angka jadi tulisan rupiah. Contoh: 50000 -> Rp50.000"""
    return "Rp" + format(angka, ",").replace(",", ".")


def buat_tombol(induk, teks, warna, hover, perintah, lebar=12):
    """Bikin tombol datar (tanpa garis tepi) yang berubah warna saat kursor di atasnya.

    Args:
        warna (str): warna tombol biasa
        hover (str): warna tombol waktu kursor di atasnya
        perintah: fungsi yang dijalankan waktu tombol diklik
    """
    teks_warna = WARNA["teks"] if warna == WARNA["abu"] else "white"
    tombol = tk.Button(induk, text=teks, command=perintah, width=lebar,
                       bg=warna, fg=teks_warna, activebackground=hover,
                       activeforeground=teks_warna, font=FONT_TEBAL,
                       relief="flat", bd=0, pady=6, cursor="hand2")
    # ganti warna waktu kursor masuk / keluar dari tombol
    tombol.bind("<Enter>", lambda event: tombol.config(bg=hover))
    tombol.bind("<Leave>", lambda event: tombol.config(bg=warna))
    return tombol


def buat_entry(induk, variabel, lebar=25):
    """Bikin kotak isian datar dengan garis tipis (garis jadi biru waktu diklik)."""
    return tk.Entry(induk, textvariable=variabel, width=lebar, font=FONT,
                    relief="flat", bg=WARNA["putih"], fg=WARNA["teks"],
                    highlightthickness=1, highlightbackground=WARNA["garis"],
                    highlightcolor=WARNA["utama"], insertbackground=WARNA["teks"])


class AplikasiIuran(tk.Tk):
    """Class utama tampilan aplikasi Iuran Warga.

    Atribut:
        service: objek IuranService (buat ngolah data)
        kolom_urut (str): kolom yang lagi dipakai buat urut (None kalau belum)
        urut_naik (bool): True = A-Z / kecil ke besar, False = kebalikannya
    """

    def __init__(self, service):
        super().__init__()
        self.service = service
        self.kolom_urut = None
        self.urut_naik = True

        self.title("Aplikasi Iuran Warga")
        self.geometry("1000x600")
        self.minsize(860, 480)
        self.configure(bg=WARNA["latar"])

        self.atur_gaya()

        # susun tampilan dari atas ke bawah
        self.buat_judul()
        self.buat_ringkasan()
        self.buat_toolbar()
        self.buat_status_bar()  # dipasang sebelum tabel biar tidak tertutup
        self.buat_tabel()
        self.tampilkan_data()

    # ---------------------------------------------------------
    # Membuat komponen tampilan
    # ---------------------------------------------------------
    def atur_gaya(self):
        """Atur tampilan komponen ttk (tabel, dropdown, scrollbar)."""
        gaya = ttk.Style(self)
        gaya.theme_use("clam")  # tema dasar yang gampang diubah warnanya

        # tabel: baris agak tinggi, tanpa garis tepi
        gaya.configure("Treeview", background=WARNA["putih"],
                       fieldbackground=WARNA["putih"], foreground=WARNA["teks"],
                       rowheight=32, borderwidth=0, font=FONT)
        # judul kolom: datar, huruf tebal
        gaya.configure("Treeview.Heading", background=WARNA["latar"],
                       foreground=WARNA["teks"], font=FONT_TEBAL,
                       relief="flat", padding=(8, 8))
        gaya.map("Treeview.Heading", background=[("active", WARNA["abu"])])
        # warna baris yang dipilih
        gaya.map("Treeview", background=[("selected", WARNA["pilih"])],
                 foreground=[("selected", WARNA["teks"])])

        # dropdown dan scrollbar dibuat senada
        gaya.configure("TCombobox", fieldbackground=WARNA["putih"],
                       background=WARNA["putih"], bordercolor=WARNA["garis"],
                       padding=4)
        gaya.map("TCombobox", fieldbackground=[("readonly", WARNA["putih"])],
                 selectbackground=[("readonly", WARNA["putih"])],
                 selectforeground=[("readonly", WARNA["teks"])])
        gaya.configure("Vertical.TScrollbar", background=WARNA["abu"],
                       troughcolor=WARNA["latar"], bordercolor=WARNA["latar"],
                       arrowsize=12)

    def buat_judul(self):
        """Bagian judul di paling atas."""
        frame = tk.Frame(self, bg=WARNA["latar"], padx=24, pady=16)
        frame.pack(fill="x")
        tk.Label(frame, text="Iuran Warga RT", font=FONT_JUDUL,
                 bg=WARNA["latar"], fg=WARNA["teks"]).pack(anchor="w")
        tk.Label(frame, text="Kelola data iuran kebersihan, keamanan, kas, dan sosial",
                 font=FONT, bg=WARNA["latar"],
                 fg=WARNA["teks_abu"]).pack(anchor="w")

    def buat_kartu(self, induk, judul, warna_angka):
        """Bikin satu kartu ringkasan (judul kecil + angka besar).
        Return StringVar buat isi angkanya, biar bisa diganti nanti."""
        kartu = tk.Frame(induk, bg=WARNA["putih"], padx=16, pady=10,
                         highlightthickness=1, highlightbackground=WARNA["garis"])
        kartu.pack(side="left", fill="x", expand=True, padx=(0, 12))
        tk.Label(kartu, text=judul, font=FONT, bg=WARNA["putih"],
                 fg=WARNA["teks_abu"]).pack(anchor="w")
        nilai = tk.StringVar(value="-")
        tk.Label(kartu, textvariable=nilai, font=FONT_ANGKA, bg=WARNA["putih"],
                 fg=warna_angka).pack(anchor="w")
        return nilai

    def buat_ringkasan(self):
        """Tiga kartu di atas tabel: jumlah data, total sudah bayar, total belum bayar."""
        frame = tk.Frame(self, bg=WARNA["latar"], padx=24, pady=4)
        frame.pack(fill="x")
        self.var_jumlah = self.buat_kartu(frame, "Jumlah Data", WARNA["teks"])
        self.var_lunas = self.buat_kartu(frame, "Sudah Bayar", WARNA["hijau"])
        self.var_belum = self.buat_kartu(frame, "Belum Bayar", WARNA["merah"])

    def buat_toolbar(self):
        """Baris di atas tabel: pencarian di kiri, tombol aksi di kanan."""
        frame = tk.Frame(self, bg=WARNA["latar"], padx=24, pady=10)
        frame.pack(fill="x")
        self.buat_pencarian(frame)
        self.buat_tombol(frame)

    def buat_pencarian(self, frame):
        """Kotak pencarian + pilihan kolom + tombol Cari/Reset."""
        self.var_cari = tk.StringVar()
        self.entry_cari = buat_entry(frame, self.var_cari, lebar=24)
        self.entry_cari.pack(side="left", ipady=5)
        # tekan Enter di kotak pencarian = langsung cari
        self.entry_cari.bind("<Return>", lambda event: self.proses_cari())

        self.var_kolom = tk.StringVar(value="Semua")
        pilihan = ["Semua"] + [JUDUL_KOLOM[k] for k in KOLOM_VALID]
        combo = ttk.Combobox(frame, textvariable=self.var_kolom,
                             values=pilihan, width=12, state="readonly")
        combo.pack(side="left", padx=8)

        buat_tombol(frame, "Cari", WARNA["utama"], WARNA["utama_hover"],
                    self.proses_cari, lebar=8).pack(side="left")
        buat_tombol(frame, "Reset", WARNA["abu"], WARNA["abu_hover"],
                    self.reset_pencarian, lebar=8).pack(side="left", padx=6)

    def buat_tombol(self, frame):
        """Tombol Tambah / Ubah / Hapus (di sisi kanan toolbar)."""
        # side="right" jadi urutan pack dibalik: Hapus paling kanan
        buat_tombol(frame, "Hapus", WARNA["merah"], WARNA["merah_hover"],
                    self.hapus_data, lebar=9).pack(side="right")
        buat_tombol(frame, "Ubah", WARNA["abu"], WARNA["abu_hover"],
                    self.ubah_data, lebar=9).pack(side="right", padx=6)
        buat_tombol(frame, "+ Tambah", WARNA["hijau"], WARNA["hijau_hover"],
                    self.tambah_data, lebar=10).pack(side="right")

    def buat_tabel(self):
        """Bagian tabel (Treeview) + scrollbar."""
        frame = tk.Frame(self, bg=WARNA["putih"], padx=1, pady=1,
                         highlightthickness=1, highlightbackground=WARNA["garis"])
        frame.pack(fill="both", expand=True, padx=24)

        self.tabel = ttk.Treeview(frame, columns=KOLOM_VALID,
                                  show="headings", selectmode="browse")

        # atur tiap kolom: judul, lebar, dan perintah kalau judul diklik
        for kolom in KOLOM_VALID:
            rata = "e" if kolom == "nominal" else "w"  # nominal rata kanan
            self.tabel.heading(kolom, text=JUDUL_KOLOM[kolom], anchor=rata,
                               command=lambda k=kolom: self.urut_kolom(k))
            self.tabel.column(kolom, width=LEBAR_KOLOM[kolom], anchor=rata)

        scroll = ttk.Scrollbar(frame, orient="vertical",
                               command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # baris selang-seling biar gampang dibaca, yang belum bayar warna merah
        self.tabel.tag_configure("genap", background=WARNA["baris_genap"])
        self.tabel.tag_configure("belum", foreground=WARNA["merah"])
        # klik 2x pada baris = buka form ubah
        self.tabel.bind("<Double-1>", lambda event: self.ubah_data())

    def buat_status_bar(self):
        """Tulisan kecil di bawah tabel: berapa data yang lagi tampil."""
        self.var_status = tk.StringVar()
        tk.Label(self, textvariable=self.var_status, anchor="w", font=FONT,
                 bg=WARNA["latar"], fg=WARNA["teks_abu"],
                 padx=24, pady=8).pack(fill="x", side="bottom")

    # ---------------------------------------------------------
    # Menampilkan data ke tabel
    # ---------------------------------------------------------
    def ambil_data_tampil(self):
        """Ambil data sesuai kotak pencarian, lalu diurutkan kalau perlu."""
        kata = self.var_cari.get().strip()
        pilihan = self.var_kolom.get()

        # 1) pencarian
        if kata == "":
            hasil = list(self.service.data)
        else:
            kolom = None  # None = cari di semua kolom utama
            for k in KOLOM_VALID:
                if JUDUL_KOLOM[k] == pilihan:
                    kolom = k
            hasil = self.service.cari(kata, kolom=kolom)

        # 2) pengurutan (urutkan semua dulu, lalu ambil yang ada di hasil)
        if self.kolom_urut is not None:
            urutan = self.service.urutkan(self.kolom_urut, self.urut_naik)
            id_hasil = {d["id"] for d in hasil}  # set: cek "in" jauh lebih cepat dari list
            hasil = [d for d in urutan if d["id"] in id_hasil]
        return hasil

    def tampilkan_data(self):
        """Isi ulang tabel dengan data yang sesuai pencarian dan urutan."""
        # hapus isi tabel yang lama
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        data = self.ambil_data_tampil()
        for nomor, d in enumerate(data):
            nilai = [d[k] for k in KOLOM_VALID]
            nilai[KOLOM_VALID.index("nominal")] = format_rupiah(d["nominal"])

            tag = []
            if nomor % 2 == 1:
                tag.append("genap")  # baris selang-seling
            if d["status"] == "Belum":
                tag.append("belum")
            self.tabel.insert("", "end", iid=d["id"], values=nilai, tags=tag)

        self.perbarui_judul_kolom()
        self.perbarui_status_bar(len(data))

    def perbarui_judul_kolom(self):
        """Kasih tanda panah (▲/▼) di judul kolom yang lagi dipakai urut."""
        for kolom in KOLOM_VALID:
            judul = JUDUL_KOLOM[kolom]
            if kolom == self.kolom_urut:
                judul += " ▲" if self.urut_naik else " ▼"
            self.tabel.heading(kolom, text=judul)

    def perbarui_status_bar(self, jumlah_tampil):
        """Isi angka di kartu ringkasan dan tulisan di bawah tabel."""
        r = self.service.ringkasan()
        self.var_jumlah.set(str(r["jumlah_data"]) + " warga")
        self.var_lunas.set(format_rupiah(r["total_lunas"]))
        self.var_belum.set(format_rupiah(r["total_belum"]))
        self.var_status.set("Menampilkan " + str(jumlah_tampil) + " dari "
                            + str(r["jumlah_data"]) + " data  •  "
                            "klik judul kolom untuk mengurutkan, klik 2x baris untuk mengubah")

    # ---------------------------------------------------------
    # Aksi tombol
    # ---------------------------------------------------------
    def proses_cari(self):
        """Dipanggil waktu tombol Cari / Enter ditekan."""
        self.tampilkan_data()
        if len(self.tabel.get_children()) == 0:
            messagebox.showinfo("Hasil Pencarian", "Data tidak ditemukan.")

    def reset_pencarian(self):
        """Kosongkan pencarian dan urutan, tampilkan semua data lagi."""
        self.var_cari.set("")
        self.var_kolom.set("Semua")
        self.kolom_urut = None
        self.urut_naik = True
        self.tampilkan_data()

    def urut_kolom(self, kolom):
        """Dipanggil waktu judul kolom diklik.
        Klik pertama = naik, klik lagi di kolom yang sama = turun."""
        if self.kolom_urut == kolom:
            self.urut_naik = not self.urut_naik
        else:
            self.kolom_urut = kolom
            self.urut_naik = True
        self.tampilkan_data()

    def ambil_pilihan(self):
        """Ambil data dari baris tabel yang lagi dipilih.
        Return dict datanya, atau None kalau belum ada yang dipilih."""
        terpilih = self.tabel.selection()
        if len(terpilih) == 0:
            messagebox.showwarning("Peringatan", "Pilih dulu satu baris di tabel!")
            return None
        return self.service.cari_by_id(terpilih[0])

    def buat_id_baru(self):
        """Bikin saran ID baru: ambil angka terbesar lalu tambah 1.
        Contoh: kalau yang terakhir W015, hasilnya W016."""
        terbesar = 0
        for d in self.service.data:
            angka = int(d["id"][1:])  # buang huruf W di depan
            if angka > terbesar:
                terbesar = angka
        return "W" + str(terbesar + 1).zfill(3)

    def tambah_data(self):
        """Buka form kosong buat nambah data."""
        FormIuran(self, self.service, self.tampilkan_data,
                  id_baru=self.buat_id_baru())

    def ubah_data(self):
        """Buka form yang sudah terisi data baris yang dipilih."""
        data = self.ambil_pilihan()
        if data is not None:
            FormIuran(self, self.service, self.tampilkan_data, data_lama=data)

    def hapus_data(self):
        """Hapus baris yang dipilih setelah user konfirmasi."""
        data = self.ambil_pilihan()
        if data is None:
            return
        yakin = messagebox.askyesno(
            "Konfirmasi", "Yakin mau hapus data " + data["nama"] + "?")
        if yakin:
            try:
                self.service.hapus(data["id"])
                self.tampilkan_data()
            except ValueError as e:
                messagebox.showerror("Gagal", str(e))

    def cek_baris_rusak(self):
        """Kasih peringatan kalau ada baris CSV yang rusak waktu dibaca."""
        rusak = self.service.storage.baris_rusak
        if len(rusak) > 0:
            messagebox.showwarning(
                "Peringatan",
                str(len(rusak)) + " baris di file CSV rusak dan dilewati.")


class FormIuran(tk.Toplevel):
    """Jendela form buat tambah atau ubah data iuran.

    Kalau data_lama diisi -> mode UBAH (ID dikunci).
    Kalau tidak -> mode TAMBAH (kolom kosong, ID diisi saran otomatis).
    """

    def __init__(self, induk, service, setelah_simpan, data_lama=None, id_baru=""):
        super().__init__(induk)
        self.service = service
        self.setelah_simpan = setelah_simpan  # fungsi yang dipanggil habis simpan
        self.data_lama = data_lama
        self.mode_ubah = data_lama is not None

        self.title("Ubah Data Iuran" if self.mode_ubah else "Tambah Data Iuran")
        self.configure(bg=WARNA["putih"])
        self.resizable(False, False)
        self.transient(induk)  # form selalu di atas jendela utama
        self.grab_set()        # jendela utama dikunci selama form terbuka

        self.buat_isian(id_baru)
        self.buat_tombol()
        self.letakkan_di_tengah(induk)

    def letakkan_di_tengah(self, induk):
        """Taruh form tepat di tengah jendela utama."""
        self.update_idletasks()
        x = induk.winfo_x() + (induk.winfo_width() - self.winfo_width()) // 2
        y = induk.winfo_y() + (induk.winfo_height() - self.winfo_height()) // 2
        self.geometry("+" + str(x) + "+" + str(y))

    def buat_isian(self, id_baru):
        """Bikin semua kotak isian (label + entry/combobox)."""
        frame = tk.Frame(self, bg=WARNA["putih"], padx=24, pady=18)
        frame.pack()

        judul = "Ubah Data" if self.mode_ubah else "Tambah Data Baru"
        tk.Label(frame, text=judul, font=("Segoe UI", 14, "bold"),
                 bg=WARNA["putih"], fg=WARNA["teks"]).grid(
                     row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        # nilai awal tiap kolom
        if self.mode_ubah:
            awal = dict(self.data_lama)
        else:
            awal = {"id": id_baru, "nama": "", "blok": "", "jenis": JENIS_VALID[0],
                    "nominal": "", "bulan": datetime.now().strftime("%Y-%m"),
                    "status": "Belum"}

        self.isian = {}  # menyimpan variabel tiap kolom
        for baris, kolom in enumerate(KOLOM_VALID, start=1):
            tk.Label(frame, text=JUDUL_KOLOM[kolom], anchor="w", width=12,
                     font=FONT, bg=WARNA["putih"],
                     fg=WARNA["teks_abu"]).grid(row=baris, column=0, pady=5)

            var = tk.StringVar(value=str(awal[kolom]))
            self.isian[kolom] = var

            if kolom == "jenis":
                widget = ttk.Combobox(frame, textvariable=var, values=JENIS_VALID,
                                      state="readonly", width=24)
            elif kolom == "status":
                widget = ttk.Combobox(frame, textvariable=var, values=STATUS_VALID,
                                      state="readonly", width=24)
            else:
                widget = buat_entry(frame, var, lebar=27)
                if kolom == "id" and self.mode_ubah:
                    # ID dikunci (abu-abu) karena tidak boleh diubah
                    widget.config(state="disabled", disabledbackground=WARNA["latar"],
                                  disabledforeground=WARNA["teks_abu"])
            widget.grid(row=baris, column=1, pady=5, ipady=3)

    def buat_tombol(self):
        """Tombol Simpan dan Batal."""
        frame = tk.Frame(self, bg=WARNA["putih"], pady=4)
        frame.pack(pady=(0, 14))
        buat_tombol(frame, "Simpan", WARNA["utama"], WARNA["utama_hover"],
                    self.simpan, lebar=12).pack(side="left", padx=5)
        buat_tombol(frame, "Batal", WARNA["abu"], WARNA["abu_hover"],
                    self.destroy, lebar=12).pack(side="left", padx=5)

    def simpan(self):
        """Ambil isi form lalu kirim ke service.
        Kalau data tidak valid, pesan errornya ditampilkan (aplikasi tidak crash)."""
        data = {kolom: var.get() for kolom, var in self.isian.items()}
        try:
            if self.mode_ubah:
                data.pop("id")  # ID tidak ikut diubah
                self.service.ubah(self.data_lama["id"], **data)
            else:
                self.service.tambah(**data)
        except ValueError as e:
            messagebox.showerror("Data Tidak Valid", str(e), parent=self)
            return  # form tetap terbuka biar user bisa benerin

        self.setelah_simpan()  # refresh tabel di jendela utama
        self.destroy()