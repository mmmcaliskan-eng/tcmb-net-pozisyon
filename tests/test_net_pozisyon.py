import pathlib
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from net_pozisyon import hesapla, hesapla_csv, net_swap  # noqa: E402

# EVDS verisiyle ayrı bir betikte hesaplanmış değerler (milyar USD): A, swap, B
BEKLENEN = {
    "2026-10-02": (48.90, 16.58, 32.32),   # yerli swap bindirmesi: 2,85
    "2026-10-09": (52.29, 13.73, 38.56),
    "2026-10-16": (46.10, 13.73, 32.36),
    "2026-10-23": (37.73, 13.73, 23.99),
    "2026-10-30": (32.98, 13.73, 19.25),
}


def test_ornek_dosya():
    for r in hesapla_csv(str(KOK / "ornek" / "ekim2026.csv")):
        a, sw, b = BEKLENEN[r["tarih"]]
        assert r["net_pozisyon"] == pytest.approx(a, abs=0.011)
        assert r["swap"] == pytest.approx(sw, abs=0.011)
        assert r["swap_haric"] == pytest.approx(b, abs=0.011)


def test_net_swap_isareti():
    assert net_swap(-16554, 2821) == 13733


def test_yerli_swap_birebir_dusulur():
    x = hesapla(8e9, 6e9, 50, -10000, 0, yerli_swap=0)
    y = hesapla(8e9, 6e9, 50, -10000, 0, yerli_swap=5000)
    assert x.swap_haric - y.swap_haric == pytest.approx(5)


def test_gecersiz_kur():
    with pytest.raises(ValueError):
        hesapla(1, 1, 0, 0, 0)
