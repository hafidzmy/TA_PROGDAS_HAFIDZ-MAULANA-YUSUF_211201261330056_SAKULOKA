"""Penyimpanan data lokal menggunakan JSON."""
import json
import os
from pathlib import Path


class PenyimpananJSON:
    def __init__(self, nama_file="data_keuangan.json"):
        self.lokasi = Path(__file__).resolve().parent / nama_file

    def muat_data(self):
        if not self.lokasi.exists():
            data_awal = {"transaksi": [], "anggaran": {"bulanan": 0, "kategori": {}}}
            self.simpan_data(data_awal)
            return data_awal

        try:
            with self.lokasi.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                "File data_keuangan.json tidak dapat dibaca karena format JSON rusak. "
                "Pulihkan file JSON atau buat salinan cadangan terlebih dahulu."
            ) from exc
        except OSError as exc:
            raise RuntimeError(f"Data keuangan tidak dapat dibuka: {exc}") from exc

        if not isinstance(data, dict):
            raise RuntimeError("Format data keuangan tidak sesuai.")
        data.setdefault("transaksi", [])
        data.setdefault("anggaran", {"bulanan": 0, "kategori": {}})
        return data

    def simpan_data(self, data):
        sementara = self.lokasi.with_suffix(self.lokasi.suffix + ".tmp")
        try:
            with sementara.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            os.replace(sementara, self.lokasi)
        except OSError as exc:
            try:
                sementara.unlink(missing_ok=True)
            except OSError:
                pass
            raise RuntimeError(f"Data gagal disimpan: {exc}") from exc
