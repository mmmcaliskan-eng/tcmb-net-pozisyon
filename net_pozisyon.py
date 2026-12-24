"""TCMB swap hariç net döviz pozisyonu.

A = (döviz varlıkları - döviz yükümlülükleri) / aynı tarihli USD alış kuru
B = A - swap
swap = (aylık net swap - ay sonu NET yerli swap) + o günkü NET yerli swap

NET yerli swap = alım yönlü stok - satım yönlü stok. Yalnız alım yönlüyü
(brüt) almak, satımın yüksek olduğu dönemlerde pozisyonu birkaç milyar USD
fazla düşük gösterir; bu yüzden net alınır.

Birimler EVDS'deki gibidir: bilanço kalemleri bin TL, swap serileri milyon USD.
Sonuçlar milyar USD'dir. Yalnızca standart kütüphane kullanır.
"""
from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass


@dataclass
class Pozisyon:
    net_pozisyon: float        # A, milyar USD
    swap: float                # milyar USD
    swap_haric: float          # B, milyar USD


def net_swap(ii2: float, ii3: float) -> float:
    """Likidite tablosu II.2 ve II.3'ten düşülecek net swap (milyon USD).

    II.2 EVDS'de eksi işaretli gelir (yükümlülük); II.3 net alacaksa artıdır.
    """
    return abs(ii2) - ii3


def net_yerli(alim: float, satim: float = 0.0) -> float:
    """NET yerli swap stoku = alım yönlü - satım yönlü (milyon USD)."""
    return alim - satim


def hesapla(varlik_bin_tl: float, yukumluluk_bin_tl: float, usd_alis: float,
            ii2: float, ii3: float,
            yerli_swap_alim: float = 0.0, yerli_swap_satim: float = 0.0,
            yerli_swap_alim_ay_sonu: float = 0.0,
            yerli_swap_satim_ay_sonu: float = 0.0) -> Pozisyon:
    """Tek bir tarih için hesap. Yurt dışı swapların ay içinde sabit kaldığını varsayar.

    Yerli swap alım ve satım yönlü ayrı verilir; içeride netlenir (alım - satım).
    """
    if usd_alis <= 0:
        raise ValueError("usd_alis sıfırdan büyük olmalı")
    a = (varlik_bin_tl - yukumluluk_bin_tl) * 1000 / usd_alis / 1e9
    yerli_gun = net_yerli(yerli_swap_alim, yerli_swap_satim)
    yerli_ay_sonu = net_yerli(yerli_swap_alim_ay_sonu, yerli_swap_satim_ay_sonu)
    sw = (net_swap(ii2, ii3) - yerli_ay_sonu + yerli_gun) / 1000
    return Pozisyon(round(a, 2), round(sw, 2), round(a - sw, 2))


ALANLAR = ("varlik_bin_tl", "yukumluluk_bin_tl", "usd_alis", "ii2", "ii3",
           "yerli_swap_alim", "yerli_swap_satim",
           "yerli_swap_alim_ay_sonu", "yerli_swap_satim_ay_sonu")
ZORUNLU = ("tarih", "varlik_bin_tl", "yukumluluk_bin_tl", "usd_alis", "ii2", "ii3")


def hesapla_csv(yol: str) -> list[dict]:
    """Sütunları `tarih` ve ALANLAR olan bir CSV'nin her satırını hesaplar.

    Yerli swap sütunları (alım/satım) yoksa 0 varsayılır.
    """
    with open(yol, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        eksik = set(ZORUNLU) - set(r.fieldnames or [])
        if eksik:
            raise ValueError(f"CSV'de eksik sütun: {', '.join(sorted(eksik))}")
        out = []
        for s in r:
            p = hesapla(**{k: float(s.get(k) or 0) for k in ALANLAR})
            out.append({"tarih": s["tarih"], **asdict(p)})
        return out


def main() -> None:
    ap = argparse.ArgumentParser(description="CSV'den swap hariç net döviz pozisyonu")
    ap.add_argument("csv")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = hesapla_csv(a.csv)
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    print(f"{'Tarih':12}{'A (net poz.)':>14}{'Swap':>10}{'B (swap hariç)':>16}   (milyar USD)")
    for r in rows:
        print(f"{r['tarih']:12}{r['net_pozisyon']:14.2f}{r['swap']:10.2f}{r['swap_haric']:16.2f}")


if __name__ == "__main__":
    main()
