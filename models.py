"""Model data aplikasi pengelolaan keuangan mahasiswa."""
from abc import ABC, abstractmethod
from datetime import datetime


class Transaksi(ABC):
    """Class abstrak untuk semua jenis transaksi keuangan."""

    def __init__(self, transaksi_id, tanggal, nama, nominal, kategori):
        self.__id = int(transaksi_id)
        self.__tanggal = self._validasi_tanggal(tanggal)
        self.__nama = str(nama).strip()
        self.__nominal = self._validasi_nominal(nominal)
        self.__kategori = str(kategori).strip()
        if not self.__nama:
            raise ValueError("Nama transaksi tidak boleh kosong.")
        if not self.__kategori:
            raise ValueError("Kategori transaksi harus dipilih.")

    @staticmethod
    def _validasi_tanggal(tanggal):
        try:
            datetime.strptime(str(tanggal), "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Tanggal harus menggunakan format YYYY-MM-DD.") from exc
        return str(tanggal)

    @staticmethod
    def _validasi_nominal(nominal):
        try:
            nilai = int(nominal)
        except (TypeError, ValueError) as exc:
            raise ValueError("Nominal harus berupa bilangan bulat.") from exc
        if nilai <= 0:
            raise ValueError("Nominal harus lebih dari Rp0.")
        return nilai

    @property
    def id(self):
        return self.__id

    @property
    def tanggal(self):
        return self.__tanggal

    @tanggal.setter
    def tanggal(self, nilai):
        self.__tanggal = self._validasi_tanggal(nilai)

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        nilai = str(nilai).strip()
        if not nilai:
            raise ValueError("Nama transaksi tidak boleh kosong.")
        self.__nama = nilai

    @property
    def nominal(self):
        return self.__nominal

    @nominal.setter
    def nominal(self, nilai):
        self.__nominal = self._validasi_nominal(nilai)

    @property
    def kategori(self):
        return self.__kategori

    @kategori.setter
    def kategori(self, nilai):
        nilai = str(nilai).strip()
        if not nilai:
            raise ValueError("Kategori transaksi harus dipilih.")
        self.__kategori = nilai

    @property
    @abstractmethod
    def jenis(self):
        """Mengembalikan jenis transaksi."""

    @abstractmethod
    def hitung_dampak_saldo(self):
        """Mengembalikan perubahan saldo akibat transaksi."""

    def to_dict(self):
        return {
            "id": self.id,
            "tanggal": self.tanggal,
            "nama": self.nama,
            "jenis": self.jenis,
            "kategori": self.kategori,
            "nominal": self.nominal,
        }


class Pemasukan(Transaksi):
    @property
    def jenis(self):
        return "Pemasukan"

    def hitung_dampak_saldo(self):
        return self.nominal


class Pengeluaran(Transaksi):
    @property
    def jenis(self):
        return "Pengeluaran"

    def hitung_dampak_saldo(self):
        return -self.nominal


class Anggaran:
    """UDT untuk menyimpan batas anggaran bulanan dan per kategori."""

    def __init__(self, batas_bulanan=0, batas_kategori=None):
        self.__batas_bulanan = self._validasi_batas(batas_bulanan)
        self.__batas_kategori = {}
        for kategori, nominal in (batas_kategori or {}).items():
            self.set_batas_kategori(kategori, nominal)

    @staticmethod
    def _validasi_batas(nominal):
        try:
            nilai = int(nominal)
        except (TypeError, ValueError) as exc:
            raise ValueError("Anggaran harus berupa bilangan bulat.") from exc
        if nilai < 0:
            raise ValueError("Anggaran tidak boleh bernilai negatif.")
        return nilai

    @property
    def batas_bulanan(self):
        return self.__batas_bulanan

    @batas_bulanan.setter
    def batas_bulanan(self, nominal):
        self.__batas_bulanan = self._validasi_batas(nominal)

    @property
    def batas_kategori(self):
        return dict(self.__batas_kategori)

    def set_batas_kategori(self, kategori, nominal):
        kategori = str(kategori).strip()
        if not kategori:
            raise ValueError("Kategori anggaran harus dipilih.")
        nilai = self._validasi_batas(nominal)
        if nilai == 0:
            self.__batas_kategori.pop(kategori, None)
        else:
            self.__batas_kategori[kategori] = nilai

    def hapus_batas_kategori(self, kategori):
        self.__batas_kategori.pop(kategori, None)

    def to_dict(self):
        return {
            "bulanan": self.__batas_bulanan,
            "kategori": self.__batas_kategori,
        }

    @classmethod
    def from_dict(cls, data):
        data = data or {}
        return cls(data.get("bulanan", 0), data.get("kategori", {}))


def transaksi_dari_dict(data):
    """Factory untuk membentuk object sesuai jenis transaksi (polymorphism)."""
    jenis = data.get("jenis")
    kelas = Pemasukan if jenis == "Pemasukan" else Pengeluaran if jenis == "Pengeluaran" else None
    if kelas is None:
        raise ValueError(f"Jenis transaksi tidak dikenal: {jenis}")
    return kelas(
        data.get("id", 0),
        data.get("tanggal", ""),
        data.get("nama", ""),
        data.get("nominal", 0),
        data.get("kategori", ""),
    )
