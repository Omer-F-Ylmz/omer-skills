---
name: timesfm-tahmin
description: Google TimesFM 3.0 ile eğitimsiz zaman serisi tahmini (fiyat, satış, trafik, talep, sensör); medyan + p10–p90 aralığı, geri test, grafik. Borsa botu, site trafiği, stok/talep tahmininde aç.
---

# timesfm-tahmin — eğitimsiz zaman serisi tahmini

Kaynak: IG reel DgSiK2zh5eh (28 Kas 2026). Model: google-research/timesfm, paket `timesfm 3.0.2`, ağırlık `google/timesfm-3.0-pytorch` (yedek: `google/timesfm-2.5-200m-pytorch`). Resmî ayrıntı skill'i: `timesfm-forecasting` (aynı kurulumda).

## Kurulum (hazır)
- Ortam: `C:\Projeler\timesfm\.venv` (Python 3.12, torch 2.11+cu128, RTX 4070 Ti, CUDA açık).
- Araç: `C:\Projeler\timesfm\tahmin.py`. Resmî repo + örnekler: `C:\Projeler\timesfm\repo`.

## Komut
```
C:\Projeler\timesfm\.venv\Scripts\python.exe C:\Projeler\timesfm\tahmin.py --sembol BTC-USD --ufuk 14 --geritest
```
- `--sembol` yfinance sembolü (BTC-USD, EURUSD=X, XAUUSD=X → `GC=F`, THYAO.IS, AAPL).
- `--csv dosya.csv --kolon close` kendi verin (ilk sütun tarih). MT5: geçmişi CSV'ye aktar ya da `MetaTrader5` paketiyle çekip CSV yaz.
- `--interval 1h --period 60d` gün içi; `--ufuk N` adım sayısı; `--model 2.5` eski model.
- Çıktı `C:\Projeler\timesfm\cikti\<sembol>_<tarih>.json` + `.png`: `tahmin_medyan`, `p10`, `p90`, `ufuk_sonu_degisim_yuzde`, isteğe bağlı `geri_test` (MAPE, p10–p90 kapsama, yön isabeti).

## Borsa botunda kullanım
- Rolü: karar verici değil, **özellik üretici**. Laya/strateji katmanına girdi: medyan yön, aralık genişliği (belirsizlik = pozisyon büyüklüğü/risk filtresi), aralık dışına çıkış (anomali).
- Aralık genişse işlem yok; dar + yön net + rem-reach duyarlılığıyla aynı yönse aday sinyal.
- Her kullanımda geri test zorunlu; tek başına fiyat tahmini rastgele yürüyüşe yakın piyasalarda zayıftır — yön isabeti az pencereyle ölçülürse güvenilmez, pencereyi büyüt (uzun period + küçük adım).
- Paper (MetaQuotes-Demo) doğrulaması olmadan gerçek parayla kullanılmaz.

## Diğer işler
Site trafiği/satış (Vercel analytics, sipariş CSV), kahve/aksesuar sitelerinde stok-talep, sosyal video izlenme tahmini, sunucu yükü: hepsi `--csv` ile.

## Kovaryatlar
TimesFM 3.0 `predict_batch(..., past_only_covariates=[(k,ctx)], past_future_covariates=[(k,ctx+ufuk)])` destekler (tatil, kampanya, hava, haber skoru). Gerekirse `tahmin.py`'ye eklenir; örnek: `repo\timesfm-forecasting\examples\covariates-forecasting`.

## Lisans
3.0 ağırlıkları ticari olmayan / üretim dışı kullanım lisanslı; 2.5 ağırlıkları Apache-2.0. Gerçek parayla canlı bot aşamasında `--model 2.5` lisans açısından temiz yoldur.
