import pathlib
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from net_pozisyon import hesapla, hesapla_csv, net_swap, net_yerli  # noqa: E402

# EVDS verisiyle ayrı bir betikte hesaplanmış değerler (milyar USD): A, swap, B
# Yerli swap NET (alım - satım) alınır.
EKIM = {
    "2026-10-02": (48.90, 15.96, 32.94),
    "2026-10-09": (52.29, 13.58, 38.71),
    "2026-10-16": (46.10, 12.25, 33.85),
    "2026-10-23": (37.73, 12.11, 25.62),
    "2026-10-30": (32.98, 13.73, 19.25),
}

# Aralık: yerli swap sıfırdan ~18 mia'ya çıkınca pozisyon dibe vurup toparlanıyor.
# 23 Aralık ~+0.4, bağımsız kamuoyu hesaplarıyla doğrulandı.
ARALIK = {
    "2026-12-04": (27.88, 33.01, -5.13),
    "2026-12-11": (29.74, 32.25, -2.51),
    "2026-12-18": (28.32, 30.29, -1.97),
    "2026-12-23": (30.27, 29.79, 0.48),
}


def _dosya_kontrol(ad, beklenen):
    for r in hesapla_csv(str(KOK / "ornek" / ad)):
        a, sw, b = beklenen[r["tarih"]]
        assert r["net_pozisyon"] == pytest.approx(a, abs=0.011)
        assert r["swap"] == pytest.approx(sw, abs=0.011)
        assert r["swap_haric"] == pytest.approx(b, abs=0.011)


def test_ekim_dosya():
    _dosya_kontrol("ekim2026.csv", EKIM)


def test_aralik_dosya():
    _dosya_kontrol("aralik2026.csv", ARALIK)


def test_net_swap_isareti():
    assert net_swap(-16554, 2821) == 13733


def test_net_yerli_alim_eksi_satim():
    assert net_yerli(17258.077, 3859.49959) == pytest.approx(13398.577, abs=1e-3)


def test_yerli_satim_pozisyonu_yukseltir():
    # Yalnız satım yönlü (alım 0): net yerli negatif, swap düşer, B yükselir.
    yok = hesapla(8e9, 6e9, 50, -10000, 0)
    satimli = hesapla(8e9, 6e9, 50, -10000, 0, yerli_swap_satim=5000)
    assert satimli.swap_haric - yok.swap_haric == pytest.approx(5)


def test_alim_birebir_dusulur():
    x = hesapla(8e9, 6e9, 50, -10000, 0, yerli_swap_alim=0)
    y = hesapla(8e9, 6e9, 50, -10000, 0, yerli_swap_alim=5000)
    assert x.swap_haric - y.swap_haric == pytest.approx(5)


def test_gecersiz_kur():
    with pytest.raises(ValueError):
        hesapla(1, 1, 0, 0, 0)
