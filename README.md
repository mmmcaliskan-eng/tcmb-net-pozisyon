# tcmb-net-pozisyon

TCMB'nin **swap hariç net döviz pozisyonunu** kamuya açık EVDS verilerinden hesaplayan Python modülü ve MCP sunucusu.

*Computes the Central Bank of Türkiye's net FX position excluding swaps from public EVDS series. Python module, CLI and MCP server.*

## Hesap

```
A = (döviz varlıkları − döviz yükümlülükleri) / aynı tarihli USD alış kuru
B = A − swap
swap = (aylık net swap − ay sonu yerli swap stoku) + o günkü yerli swap stoku
```

- **A**, net bilanço içi döviz pozisyonudur. Yükümlülükler Hazine'nin döviz mevduatını da içerdiği için bu mevduat dışarıda kalır. "Net rezerv" ise Hazine mevduatını düşmez; iki rakam bu yüzden farklıdır.
- Swap verisinin tamamı aylık yayımlanır, yerli swap stoku ise günlüktür. Ay içi hareket yerli stoktan alınır, yurt dışı swapların sabit kaldığı varsayılır.
- Bilanço ile kuru **aynı tarihli** çekin. Farklı günlerin eşleştirilmesi yapay sapma yaratır.

## EVDS serileri

| Sütun | Seri | Birim |
|---|---|---|
| `varlik_bin_tl` | `TP.AB.A02` | bin TL |
| `yukumluluk_bin_tl` | `TP.AB.A10` | bin TL |
| `usd_alis` | `TP.DK.USD.A.YTL` | TL |
| `ii2` | `TP.DOVVARNC.K14` | milyon USD |
| `ii3` | `TP.DOVVARNC.K23` | milyon USD |
| `yerli_swap` | `TP.SWAPTEKTAR.TOTALSTOKALIMYONLU` | milyon USD |
| `yerli_swap_ay_sonu` | aynı seri, `ii2`/`ii3` ayının son günü | milyon USD |

## Kullanım

```bash
python net_pozisyon.py ornek/ekim2026.csv
```

```
Tarih         A (net poz.)      Swap  B (swap hariç)   (milyar USD)
2026-10-02           48.90     16.58           32.32
...
```

## MCP sunucusu

```bash
pip install -r requirements.txt
```

Grok Build:

```bash
grok mcp add tcmb-net-pozisyon -- python /tam/yol/tcmb-net-pozisyon/server.py
```

Claude Desktop (`claude_desktop_config.json`):

```json
{"mcpServers": {"tcmb-net-pozisyon": {"command": "python", "args": ["/tam/yol/tcmb-net-pozisyon/server.py"]}}}
```

Araçlar: `net_pozisyon_hesapla` (tek tarih), `net_pozisyon_csv` (dosya). Sunucu EVDS'ye bağlanmaz; veriyi EVDS'den siz ya da bir EVDS MCP sunucusu sağlar.

## Sınırlar

- Cari ayın aylık swap verisi yayımlanmadıysa son ayın değeri kullanılır; bu durumda B geçici bir tahmindir.
- II.3 (altın swapı dahil) net alacak olarak düşülür. Bu kalemi dışarıda bırakan hesaplar farklı sonuç verir.
- EVDS verileri geriye dönük revize edilebilir.

## Faydalanılan kaynaklar

- Mahfi Eğilmez, [Rezervleri Hesaplama Rehberi](https://www.mahfiegilmez.com/2020/07/rezervleri-hesaplama-rehberi.html) (2020) ve [Rezerv Meselesi](https://www.mahfiegilmez.com/2021/03/rezerv-meselesi.html) (2021): analitik bilançodan net rezerv ve swap hariç net rezerv hesabı.
- [@e507](https://x.com/e507): TCMB'nin net döviz pozisyonuna ilişkin düzenli hesap ve paylaşımlar.
- [TCMB EVDS](https://evds3.tcmb.gov.tr): bütün veri serileri.

Buradaki uygulama ve olası hatalar bu kaynaklara değil, depoya aittir.

## Test

```bash
pip install pytest && pytest
```

Yatırım tavsiyesi değildir. Lisans: MIT.
