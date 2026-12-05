"""Antarmuka grafis aplikasi keuangan pribadi mahasiswa menggunakan Tkinter."""
import csv
import tkinter as tk
from datetime import date
from tkinter import ttk, messagebox, filedialog

from pengelola_keuangan import PengelolaKeuangan
from penyimpanan import PenyimpananJSON


WARNA = {
    "navy": "#172B4D",
    "navy_2": "#223B63",
    "biru": "#356AE6",
    "latar": "#F3F6FB",
    "putih": "#FFFFFF",
    "teks": "#243247",
    "abu": "#718096",
    "hijau": "#16865B",
    "merah": "#D64545",
    "garis": "#E1E7F0",
}

KATEGORI_PEMASUKAN = ["Uang Saku", "Beasiswa", "Pekerjaan", "Hadiah", "Lainnya"]
KATEGORI_PENGELUARAN = [
    "Makanan", "Transportasi", "Pendidikan", "Hiburan",
    "Kebutuhan Pribadi", "Tagihan", "Kesehatan", "Lainnya"
]


def rupiah(nilai):
    return "Rp" + f"{int(nilai):,}".replace(",", ".")


def baca_nominal(teks):
    bersih = str(teks).strip().replace("Rp", "").replace("rp", "").replace(".", "").replace(" ", "")
    if not bersih or not bersih.isdigit():
        raise ValueError("Nominal harus diisi dengan angka bulat, contoh 25000.")
    nilai = int(bersih)
    if nilai <= 0:
        raise ValueError("Nominal harus lebih dari Rp0.")
    return nilai


class AplikasiKeuangan:
    def __init__(self, root):
        self.root = root
        self.root.title("Keuangan Mahasiswa | Personal Finance Manager")
        self.root.geometry("1180x760")
        self.root.minsize(1000, 650)
        self.root.configure(bg=WARNA["latar"])

        try:
            self.pengelola = PengelolaKeuangan(PenyimpananJSON())
        except Exception as exc:
            messagebox.showerror("Gagal membuka data", str(exc))
            raise

        self.halaman_aktif = "Dashboard"
        self.id_transaksi_dipilih = None
        self._atur_style()
        self._buat_layout()
        self.tampilkan_halaman("Dashboard")
        self.root.protocol("WM_DELETE_WINDOW", self._saat_tutup)

    def _atur_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", background="white", foreground=WARNA["teks"],
                        fieldbackground="white", rowheight=30, borderwidth=0, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#EAF0F8", foreground=WARNA["teks"],
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#DCE7FF")], foreground=[("selected", WARNA["teks"])])
        style.configure("TCombobox", padding=6)
        style.configure("TEntry", padding=7)
        style.configure("TButton", padding=(10, 7), font=("Segoe UI", 9))
        style.configure("Primary.TButton", background=WARNA["biru"], foreground="white", padding=(12, 8))
        style.map("Primary.TButton", background=[("active", "#2756C5")], foreground=[("active", "white")])
        style.configure("Danger.TButton", background="#FDECEC", foreground=WARNA["merah"], padding=(10, 7))
        style.configure("TProgressbar", troughcolor="#E8EDF5", background=WARNA["biru"], thickness=10)

    def _buat_layout(self):
        self.container = tk.Frame(self.root, bg=WARNA["latar"])
        self.container.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.container, bg=WARNA["navy"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=WARNA["navy"])
        brand.pack(fill="x", padx=20, pady=(26, 30))
        tk.Label(brand, text="SAKULOKA", bg=WARNA["navy"], fg="white",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(brand, text="KEUANGAN MAHASISWA", bg=WARNA["navy"], fg="#AABAD2",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(3, 0))

        self.nav_buttons = {}
        for nama, ikon in [("Dashboard", "▦"), ("Transaksi", "↔"), ("Anggaran", "◎"), ("Laporan", "▤")]:
            tombol = tk.Button(
                self.sidebar, text=f"  {ikon}   {nama}", anchor="w", relief="flat", bd=0,
                padx=18, pady=13, cursor="hand2", font=("Segoe UI", 10, "bold"),
                bg=WARNA["navy"], fg="#D6DFEC", activebackground=WARNA["navy_2"],
                activeforeground="white", command=lambda p=nama: self.tampilkan_halaman(p)
            )
            tombol.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[nama] = tombol

        bawah = tk.Frame(self.sidebar, bg=WARNA["navy"])
        bawah.pack(side="bottom", fill="x", padx=20, pady=22)
        tk.Label(bawah, text="Data tersimpan lokal", bg=WARNA["navy"], fg="#AABAD2",
                 font=("Segoe UI", 8)).pack(anchor="w")
        tk.Label(bawah, text="Python • Tkinter", bg=WARNA["navy"], fg="#AABAD2",
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(4, 0))

        self.area = tk.Frame(self.container, bg=WARNA["latar"])
        self.area.pack(side="left", fill="both", expand=True)

        self.header = tk.Frame(self.area, bg=WARNA["putih"], height=76,
                               highlightthickness=1, highlightbackground=WARNA["garis"])
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.judul_halaman = tk.Label(self.header, text="Dashboard", bg="white", fg=WARNA["teks"],
                                      font=("Segoe UI", 17, "bold"))
        self.judul_halaman.pack(side="left", padx=26)
        self.tanggal_header = tk.Label(self.header, text=date.today().strftime("%d-%m-%Y"),
                                       bg="white", fg=WARNA["abu"], font=("Segoe UI", 9))
        self.tanggal_header.pack(side="right", padx=26)

        self.konten = tk.Frame(self.area, bg=WARNA["latar"])
        self.konten.pack(fill="both", expand=True, padx=24, pady=22)

    def _bersihkan_konten(self):
        for widget in self.konten.winfo_children():
            widget.destroy()

    def tampilkan_halaman(self, nama):
        self.halaman_aktif = nama
        self.id_transaksi_dipilih = None
        self.judul_halaman.config(text=nama)
        for halaman, tombol in self.nav_buttons.items():
            aktif = halaman == nama
            tombol.configure(bg=WARNA["navy_2"] if aktif else WARNA["navy"],
                             fg="white" if aktif else "#D6DFEC")
        self._bersihkan_konten()
        if nama == "Dashboard":
            self._buat_dashboard()
        elif nama == "Transaksi":
            self._buat_halaman_transaksi()
        elif nama == "Anggaran":
            self._buat_halaman_anggaran()
        elif nama == "Laporan":
            self._buat_halaman_laporan()

    def _kartu(self, induk, judul, nilai, catatan, warna_nilai=WARNA["teks"]):
        kartu = tk.Frame(induk, bg="white", padx=17, pady=15,
                         highlightthickness=1, highlightbackground=WARNA["garis"])
        tk.Label(kartu, text=judul, bg="white", fg=WARNA["abu"],
                 font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(kartu, text=nilai, bg="white", fg=warna_nilai,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(8, 3))
        tk.Label(kartu, text=catatan, bg="white", fg=WARNA["abu"],
                 font=("Segoe UI", 8)).pack(anchor="w")
        return kartu

    def _buat_dashboard(self):
        bulan = date.today().strftime("%Y-%m")
        ringkasan = self.pengelola.ringkasan_bulan(bulan)
        batas = self.pengelola.anggaran.batas_bulanan
        sisa = batas - ringkasan["pengeluaran"]
        sisa_teks = rupiah(sisa) if batas > 0 else "Belum diatur"

        baris_kartu = tk.Frame(self.konten, bg=WARNA["latar"])
        baris_kartu.pack(fill="x")
        data_kartu = [
            ("Saldo keseluruhan", rupiah(self.pengelola.hitung_saldo()), "Akumulasi seluruh transaksi", WARNA["biru"]),
            ("Pemasukan bulan ini", rupiah(ringkasan["pemasukan"]), "Total pemasukan bulan berjalan", WARNA["hijau"]),
            ("Pengeluaran bulan ini", rupiah(ringkasan["pengeluaran"]), "Total pengeluaran bulan berjalan", WARNA["merah"]),
            ("Sisa anggaran bulanan", sisa_teks, "Batas bulanan dikurangi pengeluaran", WARNA["teks"]),
        ]
        for indeks, item in enumerate(data_kartu):
            kartu = self._kartu(baris_kartu, *item)
            kartu.grid(row=0, column=indeks, sticky="nsew", padx=(0 if indeks == 0 else 8, 0))
            baris_kartu.grid_columnconfigure(indeks, weight=1, uniform="kartu")

        bagian = tk.Frame(self.konten, bg="white", padx=18, pady=16,
                          highlightthickness=1, highlightbackground=WARNA["garis"])
        bagian.pack(fill="both", expand=True, pady=(20, 0))
        kepala = tk.Frame(bagian, bg="white")
        kepala.pack(fill="x", pady=(0, 12))
        tk.Label(kepala, text="Transaksi Terbaru", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Button(kepala, text="Lihat semua", command=lambda: self.tampilkan_halaman("Transaksi")).pack(side="right")
        self._buat_tabel(bagian, tinggi=11)
        self._isi_tabel_transaksi(bulan=None, batas=8)

        if batas > 0 and sisa < 0:
            tk.Label(self.konten, text="Perhatian: pengeluaran bulan ini telah melewati anggaran bulanan.",
                     bg=WARNA["latar"], fg=WARNA["merah"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(10, 0))

    def _buat_tabel(self, induk, tinggi=12):
        kolom = ("tanggal", "nama", "jenis", "kategori", "nominal")
        self.tabel = ttk.Treeview(induk, columns=kolom, show="headings", height=tinggi)
        pengaturan = {
            "tanggal": ("Tanggal", 105, "center"),
            "nama": ("Keterangan", 250, "w"),
            "jenis": ("Jenis", 115, "center"),
            "kategori": ("Kategori", 160, "w"),
            "nominal": ("Nominal", 140, "e"),
        }
        for kol, (judul, lebar, anchor) in pengaturan.items():
            self.tabel.heading(kol, text=judul)
            self.tabel.column(kol, width=lebar, anchor=anchor)
        self.tabel.tag_configure("Pemasukan", foreground=WARNA["hijau"])
        self.tabel.tag_configure("Pengeluaran", foreground=WARNA["merah"])
        self.tabel.pack(fill="both", expand=True)

    def _isi_tabel_transaksi(self, bulan=None, kata_kunci="", batas=None):
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        daftar = self.pengelola.ambil_transaksi(bulan, kata_kunci)
        if batas is not None:
            daftar = daftar[:batas]
        for transaksi in daftar:
            self.tabel.insert("", "end", iid=str(transaksi.id), values=(
                transaksi.tanggal, transaksi.nama, transaksi.jenis,
                transaksi.kategori, rupiah(transaksi.nominal)
            ), tags=(transaksi.jenis,))

    def _buat_halaman_transaksi(self):
        tk.Label(self.konten, text="Catat dan kelola seluruh pemasukan serta pengeluaran.",
                 bg=WARNA["latar"], fg=WARNA["abu"], font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 12))

        form = tk.Frame(self.konten, bg="white", padx=16, pady=14,
                        highlightthickness=1, highlightbackground=WARNA["garis"])
        form.pack(fill="x", pady=(0, 14))
        tk.Label(form, text="Formulir Transaksi", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        self.var_nama = tk.StringVar()
        self.var_nominal = tk.StringVar()
        self.var_tanggal = tk.StringVar(value=date.today().isoformat())
        self.var_jenis = tk.StringVar(value="Pengeluaran")
        self.var_kategori = tk.StringVar(value=KATEGORI_PENGELUARAN[0])

        self._label_entry(form, "Nama transaksi", self.var_nama, 1, 0)
        self._label_entry(form, "Nominal (Rp)", self.var_nominal, 1, 2)
        tk.Label(form, text="Jenis transaksi", bg="white", fg=WARNA["teks"], font=("Segoe UI", 9)).grid(row=3, column=0, sticky="w", pady=(8, 4))
        jenis = ttk.Combobox(form, textvariable=self.var_jenis, values=["Pemasukan", "Pengeluaran"], state="readonly", width=27)
        jenis.grid(row=4, column=0, sticky="ew", padx=(0, 16))
        jenis.bind("<<ComboboxSelected>>", self._ubah_kategori)
        tk.Label(form, text="Kategori", bg="white", fg=WARNA["teks"], font=("Segoe UI", 9)).grid(row=3, column=2, sticky="w", pady=(8, 4))
        self.combo_kategori = ttk.Combobox(form, textvariable=self.var_kategori, values=KATEGORI_PENGELUARAN, state="readonly", width=27)
        self.combo_kategori.grid(row=4, column=2, sticky="ew", padx=(0, 16))
        self._label_entry(form, "Tanggal (YYYY-MM-DD)", self.var_tanggal, 5, 0)

        for kol in (0, 2):
            form.grid_columnconfigure(kol, weight=1)
        tombol = tk.Frame(form, bg="white")
        tombol.grid(row=7, column=0, columnspan=4, sticky="w", pady=(13, 0))
        ttk.Button(tombol, text="Simpan Transaksi", style="Primary.TButton", command=self._tambah_transaksi).pack(side="left", padx=(0, 7))
        ttk.Button(tombol, text="Perbarui Pilihan", command=self._perbarui_transaksi).pack(side="left", padx=7)
        ttk.Button(tombol, text="Hapus Pilihan", style="Danger.TButton", command=self._hapus_transaksi).pack(side="left", padx=7)
        ttk.Button(tombol, text="Bersihkan", command=self._bersihkan_form).pack(side="left", padx=7)

        daftar = tk.Frame(self.konten, bg="white", padx=16, pady=14,
                          highlightthickness=1, highlightbackground=WARNA["garis"])
        daftar.pack(fill="both", expand=True)
        atas = tk.Frame(daftar, bg="white")
        atas.pack(fill="x", pady=(0, 10))
        tk.Label(atas, text="Riwayat Transaksi", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        self.var_filter_bulan = tk.StringVar()
        self.var_cari = tk.StringVar()
        ttk.Entry(atas, textvariable=self.var_filter_bulan, width=12).pack(side="right", padx=(6, 0))
        ttk.Label(atas, text="Bulan:").pack(side="right")
        ttk.Entry(atas, textvariable=self.var_cari, width=18).pack(side="right", padx=(6, 6))
        ttk.Label(atas, text="Cari:").pack(side="right")
        ttk.Button(atas, text="Terapkan", command=self._filter_transaksi).pack(side="right", padx=(6, 0))
        ttk.Button(atas, text="Reset", command=self._reset_filter).pack(side="right", padx=(6, 0))
        self._buat_tabel(daftar, tinggi=9)
        self.tabel.bind("<<TreeviewSelect>>", self._pilih_transaksi)
        self._isi_tabel_transaksi()

    def _label_entry(self, induk, teks, variabel, baris, kolom):
        tk.Label(induk, text=teks, bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 9)).grid(row=baris, column=kolom, sticky="w", pady=(5, 4))
        entry = ttk.Entry(induk, textvariable=variabel)
        entry.grid(row=baris + 1, column=kolom, sticky="ew", padx=(0, 16))
        return entry

    def _ubah_kategori(self, _event=None):
        pilihan = KATEGORI_PEMASUKAN if self.var_jenis.get() == "Pemasukan" else KATEGORI_PENGELUARAN
        self.combo_kategori.configure(values=pilihan)
        self.var_kategori.set(pilihan[0])

    def _data_form(self):
        return (
            self.var_jenis.get(), self.var_tanggal.get().strip(), self.var_nama.get().strip(),
            baca_nominal(self.var_nominal.get()), self.var_kategori.get().strip()
        )

    def _tambah_transaksi(self):
        try:
            data = self._data_form()
            self.pengelola.tambah_transaksi(*data)
            messagebox.showinfo("Berhasil", "Transaksi berhasil ditambahkan.")
            self.tampilkan_halaman("Transaksi")
        except Exception as exc:
            messagebox.showerror("Tidak dapat menyimpan", str(exc))

    def _perbarui_transaksi(self):
        if self.id_transaksi_dipilih is None:
            messagebox.showwarning("Pilih transaksi", "Pilih transaksi pada tabel yang ingin diperbarui.")
            return
        try:
            data = self._data_form()
            self.pengelola.perbarui_transaksi(self.id_transaksi_dipilih, *data)
            messagebox.showinfo("Berhasil", "Transaksi berhasil diperbarui.")
            self.tampilkan_halaman("Transaksi")
        except Exception as exc:
            messagebox.showerror("Tidak dapat memperbarui", str(exc))

    def _hapus_transaksi(self):
        if self.id_transaksi_dipilih is None:
            messagebox.showwarning("Pilih transaksi", "Pilih transaksi pada tabel yang ingin dihapus.")
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus transaksi yang dipilih?"):
            return
        try:
            self.pengelola.hapus_transaksi(self.id_transaksi_dipilih)
            messagebox.showinfo("Berhasil", "Transaksi berhasil dihapus.")
            self.tampilkan_halaman("Transaksi")
        except Exception as exc:
            messagebox.showerror("Gagal menghapus", str(exc))

    def _bersihkan_form(self):
        self.id_transaksi_dipilih = None
        self.var_nama.set("")
        self.var_nominal.set("")
        self.var_tanggal.set(date.today().isoformat())
        self.var_jenis.set("Pengeluaran")
        self._ubah_kategori()
        for pilihan in self.tabel.selection():
            self.tabel.selection_remove(pilihan)

    def _pilih_transaksi(self, _event=None):
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        transaksi = self.pengelola.cari_transaksi(pilihan[0])
        if transaksi is None:
            return
        self.id_transaksi_dipilih = transaksi.id
        self.var_nama.set(transaksi.nama)
        self.var_nominal.set(str(transaksi.nominal))
        self.var_tanggal.set(transaksi.tanggal)
        self.var_jenis.set(transaksi.jenis)
        self._ubah_kategori()
        self.var_kategori.set(transaksi.kategori)

    def _filter_transaksi(self):
        try:
            bulan = self.var_filter_bulan.get().strip() or None
            self._isi_tabel_transaksi(bulan, self.var_cari.get())
        except Exception as exc:
            messagebox.showerror("Filter tidak valid", str(exc))

    def _reset_filter(self):
        self.var_filter_bulan.set("")
        self.var_cari.set("")
        self._isi_tabel_transaksi()

    def _buat_halaman_anggaran(self):
        tk.Label(self.konten, text="Atur batas pengeluaran bulanan dan per kategori.",
                 bg=WARNA["latar"], fg=WARNA["abu"], font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 14))
        bulan = date.today().strftime("%Y-%m")
        ringkasan = self.pengelola.ringkasan_bulan(bulan)
        batas = self.pengelola.anggaran.batas_bulanan
        terpakai = ringkasan["pengeluaran"]
        sisa = batas - terpakai

        kartu = tk.Frame(self.konten, bg="white", padx=18, pady=16,
                         highlightthickness=1, highlightbackground=WARNA["garis"])
        kartu.pack(fill="x", pady=(0, 14))
        tk.Label(kartu, text="Anggaran Bulanan", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.var_anggaran_bulanan = tk.StringVar(value=str(batas) if batas else "")
        baris = tk.Frame(kartu, bg="white")
        baris.pack(fill="x", pady=(9, 6))
        ttk.Entry(baris, textvariable=self.var_anggaran_bulanan, width=25).pack(side="left")
        ttk.Button(baris, text="Simpan Anggaran", style="Primary.TButton",
                   command=self._simpan_anggaran_bulanan).pack(side="left", padx=8)
        if batas > 0:
            tk.Label(kartu, text=f"Terpakai: {rupiah(terpakai)} dari {rupiah(batas)}  •  Sisa: {rupiah(sisa)}",
                     bg="white", fg=WARNA["abu"], font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 6))
            kemajuan = max(0, min(100, (terpakai / batas) * 100))
            ttk.Progressbar(kartu, maximum=100, value=kemajuan).pack(fill="x")
            tk.Label(kartu, text=f"{kemajuan:.1f}% anggaran terpakai", bg="white", fg=WARNA["abu"],
                     font=("Segoe UI", 8)).pack(anchor="w", pady=(4, 0))
        else:
            tk.Label(kartu, text="Anggaran bulanan belum ditentukan.", bg="white", fg=WARNA["abu"],
                     font=("Segoe UI", 9)).pack(anchor="w")

        bawah = tk.Frame(self.konten, bg=WARNA["latar"])
        bawah.pack(fill="both", expand=True)
        kiri = tk.Frame(bawah, bg="white", padx=16, pady=15,
                        highlightthickness=1, highlightbackground=WARNA["garis"])
        kiri.pack(side="left", fill="y", padx=(0, 10))
        tk.Label(kiri, text="Anggaran per Kategori", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))
        self.var_budget_kategori = tk.StringVar(value=KATEGORI_PENGELUARAN[0])
        self.var_budget_nominal = tk.StringVar()
        tk.Label(kiri, text="Kategori", bg="white", fg=WARNA["teks"], font=("Segoe UI", 9)).pack(anchor="w")
        ttk.Combobox(kiri, textvariable=self.var_budget_kategori, values=KATEGORI_PENGELUARAN,
                     state="readonly", width=27).pack(fill="x", pady=(4, 10))
        tk.Label(kiri, text="Batas anggaran (Rp)", bg="white", fg=WARNA["teks"], font=("Segoe UI", 9)).pack(anchor="w")
        ttk.Entry(kiri, textvariable=self.var_budget_nominal, width=30).pack(fill="x", pady=(4, 12))
        ttk.Button(kiri, text="Simpan Kategori", style="Primary.TButton",
                   command=self._simpan_anggaran_kategori).pack(fill="x", pady=3)
        ttk.Button(kiri, text="Hapus Kategori Terpilih", style="Danger.TButton",
                   command=self._hapus_anggaran_kategori).pack(fill="x", pady=3)

        kanan = tk.Frame(bawah, bg="white", padx=16, pady=15,
                         highlightthickness=1, highlightbackground=WARNA["garis"])
        kanan.pack(side="left", fill="both", expand=True)
        tk.Label(kanan, text="Pemakaian Anggaran Kategori Bulan Ini", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))
        kolom = ("kategori", "batas", "terpakai", "sisa")
        self.tabel_budget = ttk.Treeview(kanan, columns=kolom, show="headings", height=9)
        for nama, lebar, anchor in [("kategori", "Kategori", "w"), ("batas", "Batas", "e"),
                                    ("terpakai", "Terpakai", "e"), ("sisa", "Sisa", "e")]:
            self.tabel_budget.heading(nama, text=lebar)
            self.tabel_budget.column(nama, width=115 if nama != "kategori" else 150, anchor=anchor)
        self.tabel_budget.pack(fill="both", expand=True)
        self.tabel_budget.bind("<<TreeviewSelect>>", self._pilih_anggaran_kategori)
        self._isi_tabel_anggaran()

    def _isi_tabel_anggaran(self):
        for item in self.tabel_budget.get_children():
            self.tabel_budget.delete(item)
        bulan = date.today().strftime("%Y-%m")
        for kategori, batas in sorted(self.pengelola.anggaran.batas_kategori.items()):
            terpakai = self.pengelola.pengeluaran_kategori_bulan_ini(kategori, bulan)
            self.tabel_budget.insert("", "end", iid=kategori, values=(
                kategori, rupiah(batas), rupiah(terpakai), rupiah(batas - terpakai)
            ))

    def _simpan_anggaran_bulanan(self):
        try:
            nominal = baca_nominal(self.var_anggaran_bulanan.get())
            self.pengelola.atur_anggaran_bulanan(nominal)
            messagebox.showinfo("Berhasil", "Anggaran bulanan berhasil disimpan.")
            self.tampilkan_halaman("Anggaran")
        except Exception as exc:
            messagebox.showerror("Anggaran tidak valid", str(exc))

    def _simpan_anggaran_kategori(self):
        try:
            nominal = baca_nominal(self.var_budget_nominal.get())
            self.pengelola.atur_anggaran_kategori(self.var_budget_kategori.get(), nominal)
            messagebox.showinfo("Berhasil", "Anggaran kategori berhasil disimpan.")
            self.tampilkan_halaman("Anggaran")
        except Exception as exc:
            messagebox.showerror("Anggaran tidak valid", str(exc))

    def _pilih_anggaran_kategori(self, _event=None):
        pilihan = self.tabel_budget.selection()
        if pilihan:
            kategori = pilihan[0]
            self.var_budget_kategori.set(kategori)
            self.var_budget_nominal.set(str(self.pengelola.anggaran.batas_kategori.get(kategori, "")))

    def _hapus_anggaran_kategori(self):
        pilihan = self.tabel_budget.selection()
        kategori = pilihan[0] if pilihan else self.var_budget_kategori.get()
        if kategori not in self.pengelola.anggaran.batas_kategori:
            messagebox.showwarning("Pilih kategori", "Pilih kategori yang memiliki anggaran.")
            return
        if not messagebox.askyesno("Konfirmasi", f"Hapus anggaran kategori {kategori}?"):
            return
        try:
            self.pengelola.hapus_anggaran_kategori(kategori)
            self.tampilkan_halaman("Anggaran")
        except Exception as exc:
            messagebox.showerror("Gagal menghapus", str(exc))

    def _buat_halaman_laporan(self):
        tk.Label(self.konten, text="Ringkasan keuangan berdasarkan bulan yang dipilih.",
                 bg=WARNA["latar"], fg=WARNA["abu"], font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 12))
        kontrol = tk.Frame(self.konten, bg="white", padx=16, pady=13,
                           highlightthickness=1, highlightbackground=WARNA["garis"])
        kontrol.pack(fill="x", pady=(0, 14))
        tk.Label(kontrol, text="Bulan (YYYY-MM)", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 9)).pack(side="left")
        self.var_bulan_laporan = tk.StringVar(value=date.today().strftime("%Y-%m"))
        ttk.Entry(kontrol, textvariable=self.var_bulan_laporan, width=14).pack(side="left", padx=10)
        ttk.Button(kontrol, text="Tampilkan Laporan", style="Primary.TButton",
                   command=self._muat_laporan).pack(side="left")
        ttk.Button(kontrol, text="Ekspor CSV", command=self._ekspor_csv).pack(side="right")

        self.area_laporan = tk.Frame(self.konten, bg=WARNA["latar"])
        self.area_laporan.pack(fill="both", expand=True)
        self._render_laporan()

    def _muat_laporan(self):
        try:
            self.pengelola.validasi_bulan(self.var_bulan_laporan.get().strip())
            self._render_laporan()
        except Exception as exc:
            messagebox.showerror("Bulan tidak valid", str(exc))

    def _render_laporan(self):
        for widget in self.area_laporan.winfo_children():
            widget.destroy()
        bulan = self.var_bulan_laporan.get().strip()
        try:
            ringkasan = self.pengelola.ringkasan_bulan(bulan)
            kategori = self.pengelola.pengeluaran_per_kategori(bulan)
        except Exception as exc:
            tk.Label(self.area_laporan, text=str(exc), bg=WARNA["latar"], fg=WARNA["merah"]).pack(anchor="w")
            return

        cards = tk.Frame(self.area_laporan, bg=WARNA["latar"])
        cards.pack(fill="x")
        for indeks, item in enumerate([
            ("Pemasukan", rupiah(ringkasan["pemasukan"]), WARNA["hijau"]),
            ("Pengeluaran", rupiah(ringkasan["pengeluaran"]), WARNA["merah"]),
            ("Selisih Bulanan", rupiah(ringkasan["selisih"]), WARNA["biru"]),
        ]):
            kartu = self._kartu(cards, item[0], item[1], f"Periode {bulan}", item[2])
            kartu.grid(row=0, column=indeks, sticky="nsew", padx=(0 if indeks == 0 else 8, 0))
            cards.grid_columnconfigure(indeks, weight=1, uniform="laporan")

        detail = tk.Frame(self.area_laporan, bg="white", padx=18, pady=16,
                          highlightthickness=1, highlightbackground=WARNA["garis"])
        detail.pack(fill="both", expand=True, pady=(16, 0))
        tk.Label(detail, text="Rincian Pengeluaran per Kategori", bg="white", fg=WARNA["teks"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))
        kolom = ("kategori", "jumlah", "persentase")
        self.tabel_laporan = ttk.Treeview(detail, columns=kolom, show="headings", height=10)
        self.tabel_laporan.heading("kategori", text="Kategori")
        self.tabel_laporan.heading("jumlah", text="Total Pengeluaran")
        self.tabel_laporan.heading("persentase", text="Persentase")
        self.tabel_laporan.column("kategori", width=220, anchor="w")
        self.tabel_laporan.column("jumlah", width=180, anchor="e")
        self.tabel_laporan.column("persentase", width=130, anchor="e")
        self.tabel_laporan.pack(fill="both", expand=True)
        total = ringkasan["pengeluaran"]
        for nama, nominal in kategori.items():
            persen = (nominal / total * 100) if total else 0
            self.tabel_laporan.insert("", "end", values=(nama, rupiah(nominal), f"{persen:.1f}%"))
        if not kategori:
            self.tabel_laporan.insert("", "end", values=("Belum ada pengeluaran", "-", "-"))
        tk.Label(detail, text=f"Jumlah transaksi pada periode ini: {ringkasan['transaksi']}",
                 bg="white", fg=WARNA["abu"], font=("Segoe UI", 9)).pack(anchor="w", pady=(10, 0))

    def _ekspor_csv(self):
        try:
            bulan = self.var_bulan_laporan.get().strip()
            self.pengelola.validasi_bulan(bulan)
            daftar = self.pengelola.ambil_transaksi(bulan)
            if not daftar:
                messagebox.showinfo("Tidak ada data", "Tidak ada transaksi pada bulan tersebut untuk diekspor.")
                return
            lokasi = filedialog.asksaveasfilename(
                title="Simpan laporan transaksi",
                defaultextension=".csv",
                initialfile=f"laporan_keuangan_{bulan}.csv",
                filetypes=[("CSV", "*.csv")]
            )
            if not lokasi:
                return
            with open(lokasi, "w", newline="", encoding="utf-8-sig") as file:
                penulis = csv.writer(file)
                penulis.writerow(["ID", "Tanggal", "Nama", "Jenis", "Kategori", "Nominal (Rp)"])
                for item in daftar:
                    penulis.writerow([item.id, item.tanggal, item.nama, item.jenis, item.kategori, item.nominal])
            messagebox.showinfo("Berhasil", f"Laporan berhasil diekspor ke:\n{lokasi}")
        except Exception as exc:
            messagebox.showerror("Ekspor gagal", str(exc))

    def _saat_tutup(self):
        try:
            self.pengelola.simpan()
        except Exception as exc:
            if not messagebox.askyesno("Peringatan", f"Data gagal disimpan: {exc}\nTetap tutup aplikasi?"):
                return
        self.root.destroy()


def jalankan_aplikasi():
    root = tk.Tk()
    AplikasiKeuangan(root)
    root.mainloop()
