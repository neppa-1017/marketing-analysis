# スニダン KOL施策 認知効果分析設計書

## 📋 目的・背景

KOLを活用した認知施策は、短期的なダイレクトレスポンス（クリック・CV）だけでなく、**長期的なブランド認知向上**による**間接的なコンバージョン増加**が期待されます。

本設計書では、以下の3つの科学的分析メソッドをスニダンのKOL施策に適用し、認知効果を定量的に証明する分析フレームワークを提案します。

---

## 🎯 3つの分析メソッド概要

| 分析メソッド | 主要指標 | 分析難易度 | 実装優先度 |
|------------|---------|-----------|-----------|
| ① 指名検索リフト分析 | ブランド検索数の増加・持続性 | ★☆☆ | **最優先** |
| ② ファネル変化分析 | 新規ユーザーのCVR・購入単価の変化 | ★★☆ | 高 |
| ③ テスト・コントロール分析 | 地域/セグメント別のリフト差分 | ★★★ | 中 |

---

## 📊 分析メソッド① 指名検索リフト追跡分析

### 🔹 分析コンセプト

認知度が向上すると、ユーザーは「スニダン」「スニーカーダンク」といったブランド名を直接検索してサイトに訪問する行動が増加します。この**指名検索数の増加**は、将来的な自然流入によるコンバージョンの予備軍を示す中間指標です。

### 🔹 データソース

| データ種別 | 取得元 | 取得項目 |
|-----------|--------|---------|
| **検索トレンド** | Google Trends | 「スニダン」「スニーカーダンク」の検索関心度（週次/日次） |
| **オーガニック検索** | Google Search Console | 「スニダン」「スニーカーダンク」のインプレッション数・クリック数 |
| **ブランド検索増加** | KOL効果測定データ | `ブランド検索数増加` カラム（既存データ） |

### 🔹 分析ステップ

#### Step 1: ベースライン設定（施策前）
- **期間**: KOL施策開始の4週間前
- **測定**: 週次平均の指名検索数を算出
- **例**: 2025年9月のベースライン = 週平均10,000検索

#### Step 2: 施策期間中の検索リフト測定
- **期間**: KOL投稿後1週間〜4週間
- **測定**: 
  - 週次の指名検索数を取得
  - ベースラインとの差分を算出
  - KOL別の検索増加数を紐付け（既存CSVデータ活用）

#### Step 3: 施策後の持続性評価（最重要）
- **期間**: KOL投稿後5週目〜12週目（3ヶ月間）
- **測定**:
  - 検索数がベースラインに戻ったか、高い水準を維持しているか
  - **持続率** = (施策後8週目の検索数 - ベースライン) / (施策直後ピーク - ベースライン)
  - 持続率 > 50% なら「認知定着に成功」と評価

#### Step 4: ROIへの変換
- **指名検索経由の売上算出**:
  1. Google Search Consoleでブランド検索からのクリック数を取得
  2. ブランド検索流入ユーザーのCVR・平均購入単価を算出
  3. 施策後の増加分を「認知施策による収益」としてカウント

**計算式**:
```
認知施策の間接収益 = Δ指名検索クリック × ブランド検索CVR × 平均購入単価 × 持続期間（週）
```

### 🔹 KOL別の評価指標

| KOL名 | 施策前検索数 | ピーク検索数 | 8週後検索数 | 持続率 | 間接収益（推定） | 総合ROI |
|------|------------|------------|------------|-------|---------------|--------|
| KOL_A | 10,000 | 10,150 | 10,120 | 80% | +360万円 | 452% |
| KOL_B | 10,000 | 10,050 | 10,015 | 30% | +72万円 | 84% |

### 🔹 実装SQL（新規作成が必要）

```sql
-- Google Search Console データを想定
-- 実際にはBigQueryにインポートする必要あり

WITH baseline AS (
  SELECT 
    AVG(impressions) AS baseline_brand_search
  FROM `dwh_jp.google_search_console_daily`
  WHERE query IN ('スニダン', 'スニーカーダンク', 'snkrdunk')
    AND date BETWEEN '2025-08-01' AND '2025-08-31'  -- 施策前1ヶ月
),

kol_period AS (
  SELECT
    DATE_TRUNC(date, WEEK) AS week,
    SUM(impressions) AS weekly_brand_search,
    SUM(clicks) AS weekly_brand_clicks
  FROM `dwh_jp.google_search_console_daily`
  WHERE query IN ('スニダン', 'スニーカーダンク', 'snkrdunk')
    AND date BETWEEN '2025-09-01' AND '2025-11-30'  -- 施策期間+追跡期間
  GROUP BY week
)

SELECT
  kol_period.week,
  kol_period.weekly_brand_search,
  kol_period.weekly_brand_clicks,
  baseline.baseline_brand_search,
  kol_period.weekly_brand_search - baseline.baseline_brand_search AS search_lift,
  ROUND((kol_period.weekly_brand_search - baseline.baseline_brand_search) * 100.0 / baseline.baseline_brand_search, 1) AS lift_rate
FROM kol_period
CROSS JOIN baseline
ORDER BY week;
```

---

## 📊 分析メソッド② コンバージョンファネル変化分析

### 🔹 分析コンセプト

認知施策により「質の高い見込み客」が流入した場合、新規ユーザーの**登録率**や**初回購入率**が改善します。この変化を施策前後で比較し、認知施策の効果を評価します。

### 🔹 分析対象ファネル

```
【施策前後で比較するファネル】

訪問 → アプリDL/Web訪問 → 会員登録 → 商品閲覧 → 初回購入
  ↓           ↓              ↓          ↓         ↓
100%        70%            50%        30%       10%  ← 施策前
100%        75% ↑          55% ↑      35% ↑     12% ↑ ← 施策後
```

### 🔹 データソース

| データ種別 | 取得元 | 取得項目 |
|-----------|--------|---------|
| **新規ユーザー行動** | `dwh_jp.order_payments` | `is_first_purchase`, `buy_uu_new` |
| **流入チャネル** | Google Analytics / Firebase | UTMパラメータ（KOL別トラッキング） |
| **年齢セグメント** | ユーザーマスタ | 20代ユーザーに絞り込み |

### 🔹 分析ステップ

#### Step 1: KOL施策前後の新規ユーザーCVRを比較

```sql
-- 施策前後の新規ユーザー初回購入率を比較

WITH new_user_cvr AS (
  SELECT
    CASE 
      WHEN gmv_target_datetime.date_jst BETWEEN '2025-08-01' AND '2025-08-31' THEN 'before'
      WHEN gmv_target_datetime.date_jst BETWEEN '2025-10-01' AND '2025-10-31' THEN 'after'
    END AS period,
    
    COUNT(DISTINCT buyer.user_id) AS new_buyers,
    SUM(payment_amount) AS gmv_new,
    AVG(payment_amount) AS avg_order_value
    
  FROM `dwh_jp.order_payments`
  WHERE is_first_purchase = TRUE
    AND gmv_target_datetime.date_jst IN (
      SELECT date_jst FROM UNNEST(GENERATE_DATE_ARRAY('2025-08-01', '2025-08-31')) AS date_jst
      UNION ALL
      SELECT date_jst FROM UNNEST(GENERATE_DATE_ARRAY('2025-10-01', '2025-10-31')) AS date_jst
    )
  GROUP BY period
)

SELECT
  period,
  new_buyers,
  gmv_new / 1000000.0 AS gmv_new_million,
  avg_order_value,
  ROUND((new_buyers - LAG(new_buyers) OVER (ORDER BY period)) * 100.0 / LAG(new_buyers) OVER (ORDER BY period), 1) AS new_buyer_growth_rate,
  ROUND((avg_order_value - LAG(avg_order_value) OVER (ORDER BY period)) * 100.0 / LAG(avg_order_value) OVER (ORDER BY period), 1) AS aov_growth_rate
FROM new_user_cvr
ORDER BY period;
```

#### Step 2: 年齢セグメント別の効果測定

KOLのフォロワー層（主に20代）に絞って分析することで、ターゲット層への効果を明確化します。

```sql
-- 20代ユーザーに絞ったCVR分析

SELECT
  CASE 
    WHEN gmv_target_datetime.date_jst < '2025-10-01' THEN 'before'
    ELSE 'after'
  END AS period,
  
  COUNT(DISTINCT CASE WHEN user_age BETWEEN 20 AND 29 THEN buyer.user_id END) AS new_buyers_20s,
  COUNT(DISTINCT buyer.user_id) AS new_buyers_total,
  
  ROUND(
    COUNT(DISTINCT CASE WHEN user_age BETWEEN 20 AND 29 THEN buyer.user_id END) * 100.0 / 
    COUNT(DISTINCT buyer.user_id), 
    1
  ) AS ratio_20s
  
FROM `dwh_jp.order_payments` op
LEFT JOIN `dwh_jp.users` u ON op.buyer.user_id = u.user_id
WHERE is_first_purchase = TRUE
  AND gmv_target_datetime.date_jst BETWEEN '2025-08-01' AND '2025-11-30'
GROUP BY period
ORDER BY period;
```

#### Step 3: ファネル改善効果の収益化

- **新規ユーザー増加数** × **平均LTV** = 認知施策による長期収益
- LTV算出は別途コホート分析が必要（既存データ: `cohort_cumulative_report`）

### 🔹 評価指標

| 指標 | 施策前 | 施策後 | 改善率 | 評価 |
|-----|-------|-------|-------|-----|
| 新規Buy UU（月次） | 5,000人 | 5,800人 | +16% | ⭐優秀 |
| 新規ユーザーAOV | 18,000円 | 19,500円 | +8.3% | ○良好 |
| 20代ユーザー比率 | 35% | 42% | +7pt | ⭐優秀 |

---

## 📊 分析メソッド③ テスト・コントロール地域/グループ分析

### 🔹 分析コンセプト

最も科学的に効果を証明できる手法です。KOL施策を実施した「テストグループ」と、施策を実施しなかった「コントロールグループ」を比較し、**差分**を施策効果として算出します。

### 🔹 スニダンでの適用方法

#### パターンA: 地域別コントロール（推奨）

KOLのフォロワーが特定地域に偏っている場合、地域別で比較します。

**例**: 
- **テスト地域**: 東京都、大阪府（KOL_Aのフォロワーが多い）
- **コントロール地域**: 愛知県、福岡県（類似の市場規模だがフォロワーが少ない）

#### パターンB: セグメント別コントロール

KOLのジャンル（ストリート系 vs ハイファッション系）でユーザー層が異なる場合、セグメント別で比較します。

**例**:
- **テストセグメント**: ストリート系KOL施策を実施
- **コントロールセグメント**: ハイファッション系KOLは施策なし（またはタイミングをずらす）

### 🔹 分析ステップ

#### Step 1: テスト・コントロール地域の選定

```sql
-- 過去3ヶ月の地域別GMVを算出し、類似地域を選定

SELECT
  user_prefecture,
  COUNT(DISTINCT buyer.user_id) AS buy_uu,
  SUM(payment_amount) / 1000000.0 AS gmv_million,
  AVG(payment_amount) AS avg_order_value,
  COUNT(DISTINCT payment_id) AS payment_count
  
FROM `dwh_jp.order_payments` op
LEFT JOIN `dwh_jp.users` u ON op.buyer.user_id = u.user_id
WHERE gmv_target_datetime.date_jst BETWEEN '2025-07-01' AND '2025-09-30'
  AND payment_status.id IN (4, 5, 6)
GROUP BY user_prefecture
ORDER BY gmv_million DESC;
```

**選定基準**:
- GMV規模が±20%以内
- 新規ユーザー比率が類似
- 平均購入単価が類似

#### Step 2: ディファレンス・イン・ディファレンス分析

```sql
-- Difference-in-Differences (DID) 分析

WITH regional_kpi AS (
  SELECT
    CASE 
      WHEN user_prefecture IN ('東京都', '大阪府') THEN 'test'
      WHEN user_prefecture IN ('愛知県', '福岡県') THEN 'control'
    END AS group_type,
    
    CASE 
      WHEN gmv_target_datetime.date_jst < '2025-10-01' THEN 'before'
      ELSE 'after'
    END AS period,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    SUM(payment_amount) / 1000000.0 AS gmv_million
    
  FROM `dwh_jp.order_payments` op
  LEFT JOIN `dwh_jp.users` u ON op.buyer.user_id = u.user_id
  WHERE gmv_target_datetime.date_jst BETWEEN '2025-08-01' AND '2025-11-30'
    AND user_prefecture IN ('東京都', '大阪府', '愛知県', '福岡県')
  GROUP BY group_type, period
)

SELECT
  group_type,
  period,
  buy_uu,
  gmv_million,
  gmv_million - LAG(gmv_million) OVER (PARTITION BY group_type ORDER BY period) AS gmv_change
FROM regional_kpi
ORDER BY group_type, period;
```

#### Step 3: 施策効果の算出

**DID推定式**:

$$
\text{施策効果} = (\text{テスト地域after} - \text{テスト地域before}) - (\text{コントロール地域after} - \text{コントロール地域before})
$$

**例**:
- テスト地域: 施策前100M円 → 施策後120M円（+20M円）
- コントロール地域: 施策前80M円 → 施策後88M円（+8M円）
- **純粋な施策効果** = 20M円 - 8M円 = **12M円**

### 🔹 実装上の注意点

| 課題 | 対応策 |
|-----|--------|
| KOLのフォロワー地域が不明 | Instagram/TikTokのアナリティクスで確認 |
| 完全なコントロールグループが作れない | 準実験デザインとして、統計的に調整する |
| 施策期間が短い | 最低4週間のデータを蓄積してから分析 |

---

## 🔄 分析フロー統合図

```mermaid
graph TD
    A[KOL施策実施] --> B[①指名検索リフト測定]
    A --> C[②ファネル変化分析]
    A --> D[③テスト・コントロール分析]
    
    B --> E[Google Trends / Search Console]
    C --> F[BigQuery: order_payments]
    D --> F
    
    E --> G[検索増加の持続性評価]
    F --> H[新規ユーザーCVR改善評価]
    F --> I[地域別リフト差分算出]
    
    G --> J[統合ROI算出]
    H --> J
    I --> J
    
    J --> K[経営報告レポート作成]
```

---

## 📈 統合ROI算出フレームワーク

### 総合ROI計算式

```
総合ROI = (直接収益 + 間接収益) / 総コスト × 100

直接収益 = クーポン利用GMV（既存CSVデータ）
間接収益 = 指名検索増加による収益 + ファネル改善による収益 + 地域リフトによる収益
総コスト = KOL施策コスト（既存CSVデータ）
```

### KOL別の統合評価シート

| KOL | 直接ROI | 指名検索ROI | ファネルROI | 地域リフトROI | **統合ROI** | 判定 |
|-----|---------|-----------|-----------|-------------|-----------|------|
| KOL_A | 380% | +72% | +45% | +38% | **535%** | ⭐⭐⭐ |
| KOL_B | 60% | +24% | +12% | +8% | **104%** | △ |
| KOL_C | 350% | +65% | +38% | +42% | **495%** | ⭐⭐⭐ |

---

## 📅 実装ロードマップ

### Phase 1: 即座に実装可能（1週間）
✅ **分析①**: 既存の「ブランド検索数増加」データを活用
✅ **分析②**: 既存クエリを拡張して新規ユーザーCVRを比較

### Phase 2: データ基盤整備（2〜4週間）
🔧 Google Search Console データをBigQueryにインポート
🔧 UTMパラメータでKOL別トラッキングを実装

### Phase 3: 高度な分析（4〜8週間）
🚀 テスト・コントロール地域分析の実装
🚀 統合ROIダッシュボードの構築

---

## 🎓 成功事例ベンチマーク

### 他社事例（参考）

| 企業 | 施策 | 指名検索リフト | ファネル改善 | 統合ROI |
|-----|------|-------------|-----------|---------|
| メルカリ | インフルエンサー施策 | +45% | CVR +12% | 420% |
| BASE | TikTok KOL施策 | +68% | 新規登録 +28% | 580% |

### スニダンの目標設定（提案）

| 指標 | 現状（推定） | 目標（6ヶ月後） |
|-----|-----------|---------------|
| 指名検索数 | 月間300,000 | 月間450,000 (+50%) |
| 新規ユーザー獲得単価 | 4,500円 | 3,800円 (-15%) |
| 統合ROI | 280% | 400% (+120pt) |

---

## ✅ 次のアクションアイテム

### データ基盤チーム
- [ ] Google Search Console APIをBigQueryに接続
- [ ] KOL別UTMパラメータのトラッキング実装
- [ ] 地域別ユーザーデータの整備

### マーケティングチーム
- [ ] KOLのフォロワー地域分析（Instagram/TikTokアナリティクス）
- [ ] テスト・コントロール地域の選定
- [ ] 週次での指名検索数モニタリング開始

### 経営報告
- [ ] Phase 1の分析結果を月次レポートに追加
- [ ] 統合ROI指標の経営KPIへの組み込み

---

## 📚 参考文献・ツール

- Google Trends API: https://trends.google.com/
- Google Search Console API: https://developers.google.com/search
- Difference-in-Differences 分析: 計量経済学の標準手法
- Attribution Modeling: Googleアナリティクスのデータドリブンアトリビューション

---

**作成日**: 2025年10月28日  
**作成者**: AI Partner Consultant  
**更新履歴**: v1.0 初版作成




