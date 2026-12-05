"""Logika pengelolaan transaksi dan anggaran."""
from datetime import datetime
from models import Anggaran, Pemasukan, Pengeluaran, transaksi_dari_dict


class PengelolaKeuangan:
    def __init__(self, penyimpanan):
        self.penyimpanan = penyimpanan
        data = self.penyimpanan.muat_data()
        self.daftar_transaksi = [transaksi_dari_dict(item) for item in data.get("transaksi", [])]
        self.anggaran = Anggaran.from_dict(data.get("anggaran", {}))

    @staticmethod
    def validasi_bulan(bulan):
        try:
            datetime.strptime(bulan, "%Y-%m")
        except ValueError as exc:
            raise ValueError("Bulan harus menggunakan format YYYY-MM, contoh 2026-11.") from exc

    def simpan(self):
        data = {
            "transaksi": [item.to_dict() for item in self.daftar_transaksi],
            "anggaran": self.anggaran.to_dict(),
        }
        self.penyimpanan.simpan_data(data)

    def tambah_transaksi(self, jenis, tanggal, nama, nominal, kategori):
        id_baru = max((item.id for item in self.daftar_transaksi), default=0) + 1
        kelas = Pemasukan if jenis == "Pemasukan" else Pengeluaran if jenis == "Pengeluaran" else None
        if kelas is None:
            raise ValueError("Jenis transaksi tidak valid.")
        transaksi = kelas(id_baru, tanggal, nama, nominal, kategori)
        self.daftar_transaksi.append(transaksi)
        self.simpan()
        return transaksi

    def perbarui_transaksi(self, transaksi_id, jenis, tanggal, nama, nominal, kategori):
        lama = self.cari_transaksi(transaksi_id)
        if lama is None:
            raise ValueError("Transaksi yang dipilih tidak ditemukan.")
        kelas = Pemasukan if jenis == "Pemasukan" else Pengeluaran if jenis == "Pengeluaran" else None
        if kelas is None:
            raise ValueError("Jenis transaksi tidak valid.")
        baru = kelas(lama.id, tanggal, nama, nominal, kategori)
        indeks = self.daftar_transaksi.index(lama)
        self.daftar_transaksi[indeks] = baru
        self.simpan()
        return baru

    def hapus_transaksi(self, transaksi_id):
        transaksi = self.cari_transaksi(transaksi_id)
        if transaksi is None:
            raise ValueError("Transaksi yang dipilih tidak ditemukan.")
        self.daftar_transaksi.remove(transaksi)
        self.simpan()

    def cari_transaksi(self, transaksi_id):
        return next((item for item in self.daftar_transaksi if item.id == int(transaksi_id)), None)

    def ambil_transaksi(self, bulan=None, kata_kunci=""):
        hasil = self.daftar_transaksi
        if bulan:
            self.validasi_bulan(bulan)
            hasil = [item for item in hasil if item.tanggal.startswith(bulan)]
        kata_kunci = kata_kunci.strip().lower()
        if kata_kunci:
            hasil = [
                item for item in hasil
                if kata_kunci in item.nama.lower() or kata_kunci in item.kategori.lower()
            ]
        return sorted(hasil, key=lambda item: (item.tanggal, item.id), reverse=True)

    def hitung_saldo(self):
        return sum(item.hitung_dampak_saldo() for item in self.daftar_transaksi)

    def ringkasan_bulan(self, bulan):
        self.validasi_bulan(bulan)
        transaksi_bulan = [item for item in self.daftar_transaksi if item.tanggal.startswith(bulan)]
        pemasukan = sum(item.nominal for item in transaksi_bulan if item.jenis == "Pemasukan")
        pengeluaran = sum(item.nominal for item in transaksi_bulan if item.jenis == "Pengeluaran")
        return {
            "pemasukan": pemasukan,
            "pengeluaran": pengeluaran,
            "selisih": pemasukan - pengeluaran,
            "transaksi": len(transaksi_bulan),
        }

    def pengeluaran_per_kategori(self, bulan):
        self.validasi_bulan(bulan)
        hasil = {}
        for item in self.daftar_transaksi:
            if item.jenis == "Pengeluaran" and item.tanggal.startswith(bulan):
                hasil[item.kategori] = hasil.get(item.kategori, 0) + item.nominal
        return dict(sorted(hasil.items(), key=lambda pasangan: pasangan[1], reverse=True))

    def atur_anggaran_bulanan(self, nominal):
        self.anggaran.batas_bulanan = nominal
        self.simpan()

    def atur_anggaran_kategori(self, kategori, nominal):
        self.anggaran.set_batas_kategori(kategori, nominal)
        self.simpan()

    def hapus_anggaran_kategori(self, kategori):
        self.anggaran.hapus_batas_kategori(kategori)
        self.simpan()

    def pengeluaran_kategori_bulan_ini(self, kategori, bulan):
        self.validasi_bulan(bulan)
        return sum(
            item.nominal for item in self.daftar_transaksi
            if item.jenis == "Pengeluaran"
            and item.kategori == kategori
            and item.tanggal.startswith(bulan)
        )
