# 参考文献とデータ

計算と報告に使う外部の値は、ここに登録した出典IDを付けて引用する。IDのない値は「推定」と明記する。

## 登録の規則

- 自分で値を確かめた出典だけを登録する。確かめ方は、ページを開いた場合は「ページ」、検索に表示されたそのページの本文で確かめた場合は「抜粋」と書く。
- 基準車両の値は、**独立計測**、**メーカー公表値**、**推定**を分ける。同じ量で値が食い違うときは両方を残し、違いの理由を書く。
- 計測値には条件を付ける。質量の定義(乾燥、空車、乗員込み)、タイヤの銘柄とサイズ、路面と気温、助走の有無、計測者。
- 著作権のある論文の全文、メーカーの非公開CAD、閲覧制限のある整備書は置かない。

## 登録済みの出典

確度(A〜E)は技術の実証度を表すため、下の定義値や公式には付けない。

| ID | 内容 | 値 | 出典 | 確かめた範囲 | 種別 |
|---|---|---|---|---|---|
| S1 | 標準重力加速度 | 9.80665 m/s² | BIPM, [Declaration 2 of the 3rd CGPM (1901)](https://bipm.org/committees/cg/cgpm/3-1901/resolution-2), doi:10.59161/CGPM1901DECL2E | 第3項の値 980.665 cm/s² を確認(2026-12-25) | 定義値 |
| S2 | 標準大気の海面密度 | 1.2250 kg/m³(288.15 K、101,325 Pa) | NASA-HDBK-1001(2000-08-11)3.2節 “U.S. Standard Atmosphere 1976 Sea-Level Values”([閲覧した写し](https://corpora.tika.apache.org/base/docs/govdocs1/508/508007.pdf)) | 3.2節の値を確認(2026-12-25)。理想気体の式による検算とも一致 | 標準値 |
| S3 | 3次方程式の双曲線関数による解 | p > 0 のとき z = B sinh a、B = (4p/3)^(1/2)、sinh(3a) = −4q/B³ | NIST Digital Library of Mathematical Functions, [§4.43 Cubic Equations](https://dlmf.nist.gov/4.43) | 式を確認(2026-12-25)。3倍角の公式からの導出とも一致 | 数学公式 |

S1 と S2 は `src/car/top_speed.py` の定数、S3 は同じファイルの解法で使っている。

## ミッション目標の出典

`RESEARCH_PLAN.md` 2章の目標値と一次確認に使う。モデルの照合に使うデータではない。確認日はすべて2026-12-25。

| ID | 内容 | 値 | 出典 | 種別 | 確かめ方 |
|---|---|---|---|---|---|
| S4 | 市販車の最高速(片道) | 503.17 km/h。Yangwang U9 Xtreme、2026-11-01、アブダビ。FIAが確認 | [Guinness World Records](https://www.guinnessworldrecords.com/world-records/791226-highest-speed-achieved-by-a-production-car-in-a-single-direction-run) | 独立計測 | 抜粋 |
| S5 | Rimac Nevera R の加速 | 0–100 km/h 1.72秒、0–60 mph 1.66秒、0–400–0 km/h 25.79秒。Dewesoft が検証。1フィートの助走を含むかは記載なし(計算では含むと仮定) | [Rimac Newsroom, 2025-07-09](https://www.rimac-newsroom.com/press-releases/rimac-automobili/rimac-nevera-r-becomes-new-0-400-0-champion-and-sets-24-performance-records) | 独立計測 | ページ |
| S6 | Rimac Nevera の電池と航続 | 120 kWh、490 km | [Rimac](https://www.rimac-automobili.com/nevera/)(電池)、[Wikipedia](https://en.wikipedia.org/wiki/Rimac_Nevera)(航続、二次情報) | メーカー公表 | 抜粋 |
| S7 | Koenigsegg Jesko Absolut | 0–400–0 km/h 25.21秒。Cd 0.278、前面投影面積1.88 m² | Koenigsegg, [History](https://www.koenigsegg.com/history)、[Jesko Absolut](https://www.koenigsegg.com/model/jesko-absolut) | メーカー公表 | 抜粋 |
| S8 | ニュルブルクリンク北コースの市販車最速 | 6分29秒090。Mercedes-AMG ONE、20.832 km、2024年 | [Nürburgring](https://nuerburgring.de/news/mercedes-amg-one-bricht-eigenen-rundenrekord-auf-der-nuerburgring-nordschleife?locale=en) | 独立計測 | 抜粋 |
| S9 | Ferrari F80 の制動 | 100–0 km/h 28 m、200–0 km/h 98 m | [Ferrari](https://www.ferrari.com/en-EN/corporate/articles/f80-ferraris-new-supercar-corporate) | メーカー公表 | 抜粋 |
| S10 | Czinger 21C HDF | ダウンフォース2,470 kg(200 mph)、1,500 kg(150 mph)、揚抗比3.0、1,250 hp、乾燥質量1,620 kg、最高速330 km/h。最高速仕様の VMax は407 km/h | Czinger, [21C HDF](https://www.czinger.com/model-21c-hdf)、[Specs](https://www.czinger.com/specs) | メーカー公表 | 抜粋 |
| S11 | McMurtry Spéirling PURE(サーキット向け) | ダウンフォース2,000 kg(停止時から)、0–60 mph 1.55秒(1フィートの助走つき)、旋回と制動3 G、最高速305 km/h、約1,350 kg、100 kWh、LMP2並みのペースで40〜50 km | [McMurtry](https://mcmurtry.com/mcmurtry-speirling-production-form/) | メーカー公表 | ページ |
| S12 | Lucid Air Grand Touring の航続 | WLTP 960 km、13.5 kWh/100 km | [Lucid, 2025-07-08](https://ir.lucidmotors.com/news-releases/news-release-details/lucid-air-grand-touring-wins-guinness-world-recordstm-title-1205) | メーカー公表 | ページ |
| S13 | 自動車メーカーの環境試験の範囲 | −40〜+55 ℃、湿度95%まで(Ford、ケルン) | [Autocar Professional, 2016-11-25](https://www.autocarpro.in/news-international/fords-weather-factory-simulate-world-extreme-conditions-22701) | 報道 | ページ |
| S14 | 世界で最も高い自動車道 | 標高5,913 m(インド、Mig La) | [Autocar India](https://www.autocarindia.com/car-news-amp/mig-la-pass-at-19400ft-becomes-worlds-highest-motorable-road-437663) | 報道 | 抜粋 |
| S15 | Michelin Pilot Sport Cup 2 R の低温制限 | −10 ℃未満では使用、保管、移動をしない。氷点付近以下での使用を想定していない | [Tire Rack](https://tirerack.com/tires/michelin-pilot-sport-cup-2-r) | 販売店の公表 | ページ |

**食い違い:** Ferrari F80 の250 km/h でのダウンフォースは、公式資料の版によって1,000 kg と1,050 kg がある。目標値には使っていない。Czinger の公表値は、150 mph と200 mph で ClA が約8%違う。

## 基準車両のデータ

**まだ1件も登録していない。** 収集は Gate 3A の最初の作業とする。必須の値がそろわない車は、照合の対象から外す。任意の値がない車は残し、欠けた値を幅で扱う。ただし、ダウンフォースと約200 km/h 以上の横Gは、少なくとも1台でそろえる(`HYPOTHESIS_AND_RISKS.md` K1 の確認に使う)。

| 量 | 必須/任意 | 使い道(`RESEARCH_PLAN.md` 7章) |
|---|---|---|
| 質量(定義つき)、前後の質量配分、ホイールベース | 必須 | 入力 |
| 最高出力、ギア比または最高回転数 | 必須 | 入力 |
| タイヤの銘柄とサイズ | 必須 | 入力(摩擦の範囲を決める) |
| 低速の定常旋回、0–100 km/h | 必須 | 校正 |
| 100–0 km/h、100–200 km/h、条件の分かるラップタイム | 必須 | 検証 |
| トレッド、重心高、出力の曲線 | 任意 | 入力 |
| 最高速と、それを決めている要因(抗力、ギア比、リミッター) | 任意 | 校正 |
| ダウンフォース(速度と空力モードつき) | 任意 | 校正 |
| 約200 km/h 以上のコーナーの横G | 任意 | 検証 |
| 連続周回のラップ推移、1周の消費エネルギー | 任意 | 検証(熱とエネルギー) |
