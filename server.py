"""net_pozisyon.py için MCP sunucusu (stdio)."""
from dataclasses import asdict

try:                                    # mcp 2.x
    from mcp.server import MCPServer
except ImportError:                     # mcp 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer

import net_pozisyon as np_

mcp = MCPServer("tcmb-net-pozisyon")


@mcp.tool()
def net_pozisyon_hesapla(varlik_bin_tl: float, yukumluluk_bin_tl: float, usd_alis: float,
                         ii2: float, ii3: float,
                         yerli_swap_alim: float = 0.0, yerli_swap_satim: float = 0.0,
                         yerli_swap_alim_ay_sonu: float = 0.0,
                         yerli_swap_satim_ay_sonu: float = 0.0) -> dict:
    """TCMB net döviz pozisyonunu (A) ve swap hariç net pozisyonu (B) milyar USD olarak hesaplar.

    varlik_bin_tl: EVDS TP.AB.A02, yukumluluk_bin_tl: TP.AB.A10 (bin TL)
    usd_alis: TP.DK.USD.A.YTL, bilançoyla AYNI tarihli
    ii2, ii3: TP.DOVVARNC.K14 ve K23 (milyon USD, EVDS'deki işaretiyle)
    yerli_swap_alim / yerli_swap_satim: TP.SWAPTEKTAR.TOTALSTOKALIMYONLU ve
        TOTALSTOKSATIMYONLU, o günkü stok (milyon USD). Net = alım - satım.
    yerli_swap_alim_ay_sonu / yerli_swap_satim_ay_sonu: aynı serilerin,
        ii2/ii3 ayının son günündeki değerleri
    """
    return asdict(np_.hesapla(varlik_bin_tl, yukumluluk_bin_tl, usd_alis, ii2, ii3,
                              yerli_swap_alim, yerli_swap_satim,
                              yerli_swap_alim_ay_sonu, yerli_swap_satim_ay_sonu))


@mcp.tool()
def net_pozisyon_csv(yol: str) -> list[dict]:
    """Yerel bir CSV dosyasındaki bütün tarihleri hesaplar (sütunlar için README'ye bakın)."""
    return np_.hesapla_csv(yol)


if __name__ == "__main__":
    mcp.run()
