# tcmb-net-pozisyon

TCMB'nin **swap hariç net döviz pozisyonunu** kamuya açık EVDS verilerinden hesaplayan Python modülü ve MCP sunucusu.

*Computes the Central Bank of Türkiye's net FX position excluding swaps from public EVDS series. Python module, CLI and MCP server.*

## Hesap

```
A = (döviz varlıkları − döviz yükümlülükleri) / aynı tarihli USD alış kuru
B = A − swap
swap = (aylık net swap − ay sonu NET yerli swap) + o günkü NET yerli swap
NET yerli swap = alım yönlü stok − satım yönlü stok
```

- **A**, net bilanço içi döviz pozisyonudur. Yükümlülükler Hazine'nin döviz mevduatını da içerdiği için bu mevduat dışarıda kalır. "Net rezerv" ise Hazine mevduatını düşmez; iki rakam bu yüzden farklıdır.
- Swap verisinin tamamı aylık yayımlanır, yerli swap stoku ise günlüktür. Ay içi hareket yerli stoktan alınır, yurt dışı swapların sabit kaldığı varsayılır.
- Yerli swap **net** (alım − satım) alınır. Yalnız alım yönlüyü (brüt) almak, satımın yüksek olduğu dönemlerde pozisyonu birkaç milyar USD fazla düşük gösterir.
- Bilanço ile kuru **aynı tarihli** çekin. Farklı günlerin eşleştirilmesi yapay sapma yaratır.

## EVDS serileri

| Sütun | Seri | Birim |
|---|---|---|
| `varlik_bin_tl` | `TP.AB.A02` | bin TL |
| `yukumluluk_bin_tl` | `TP.AB.A10` | bin TL |
| `usd_alis` | `TP.DK.USD.A.YTL` | TL |
| `ii2` | `TP.DOVVARNC.K14` | milyon USD |
| `ii3` | `TP.DOVVARNC.K23` | milyon USD |
| `yerli_swap_alim` | `TP.SWAPTEKTAR.TOTALSTOKALIMYONLU` | milyon USD |
| `yerli_swap_satim` | `TP.SWAPTEKTAR.TOTALSTOKSATIMYONLU` | milyon USD |
| `yerli_swap_alim_ay_sonu` | `…TOTALSTOKALIMYONLU`, `ii2`/`ii3` ayının son günü | milyon USD |
| `yerli_swap_satim_ay_sonu` | `…TOTALSTOKSATIMYONLU`, `ii2`/`ii3` ayının son günü | milyon USD |

Yerli swap sütunları boş/eksikse 0 varsayılır (swap yalnız aylık II.2+II.3'ten gelir).

## Kullanım

```bash
python net_pozisyon.py ornek/ekim2026.csv
python net_pozisyon.py ornek/aralik2026.csv
```

```
Tarih         A (net poz.)      Swap  B (swap hariç)   (milyar USD)
2026-12-04           27.88     33.01           -5.13
2026-12-11           29.74     32.25           -2.51
2026-12-18           28.32     30.29           -1.97
2026-12-23           30.27     29.79            0.48
```

Aralık örneği yöntemi uç bir dönemde gösterir: yerli swap sıfırdan ~18 milyar dolara çıkınca brüt rezerv ve A toparlanıyor gibi görünür, ama swap arındırılınca pozisyon dibe vurup yeniden sıfır civarına döner. 23 Aralık ~+0,4 değeri bağımsız kamuoyu hesaplarıyla örtüşür.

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

- Cari ayın aylık swap verisi yayımlanmadıysa son ayın değeri kullanılır; bu durumda B geçici bir tahmindir (yurt dışı swap sabit, yerli swap günlük).
- II.3 (altın swapı dahil) net alacak olarak düşülür. Bu kalemi dışarıda bırakan hesaplar farklı sonuç verir.
- Yerli swap net (alım − satım) alınır. Yalnız alım yönlüyü almak pozisyonu fazla düşük gösterir.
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
