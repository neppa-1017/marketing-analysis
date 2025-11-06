# スニダンユーザー 9segs分析 - ブランド選好可視化

## 📊 分析の目的

スニダンユーザーをRFM分析により9セグメントに分類し、各セグメントのブランド選好を可視化することで：
1. **セグメント別のブランド嗜好**を理解
2. **ターゲティング戦略**の最適化
3. **マーケティング施策**の効果最大化
4. **在庫戦略・仕入れ戦略**への示唆

---

## 🎯 9segs分析フレームワーク

### セグメント定義（3×3マトリクス）

#### 軸1: 購入頻度（Frequency）
- **High**: 月1回以上購入
- **Medium**: 3ヶ月に1回程度購入
- **Low**: 3ヶ月に1回未満

#### 軸2: 購入金額（Monetary）
- **High**: 平均購入単価 50,000円以上
- **Premium**: 平均購入単価 20,000円〜50,000円
- **Standard**: 平均購入単価 20,000円未満

### 9つのセグメント

| セグメント名 | 頻度 | 金額 | 特徴 | ターゲット優先度 |
|------------|------|------|------|----------------|
| **VIP** | High | High | ヘビーユーザー・高単価 | ★★★★★ |
| **Premium Frequent** | High | Premium | ヘビーユーザー・中単価 | ★★★★☆ |
| **Volume Buyer** | High | Standard | ヘビーユーザー・低単価 | ★★★☆☆ |
| **High Value** | Medium | High | 中頻度・高単価 | ★★★★★ |
| **Core** | Medium | Premium | 中頻度・中単価（コア層） | ★★★★☆ |
| **Standard** | Medium | Standard | 中頻度・低単価 | ★★★☆☆ |
| **Potential VIP** | Low | High | 低頻度・高単価（育成対象） | ★★★★☆ |
| **Occasional** | Low | Premium | 低頻度・中単価 | ★★☆☆☆ |
| **Light User** | Low | Standard | 低頻度・低単価 | ★☆☆☆☆ |

---

## 📈 分析設計

### Phase 1: RFM分析によるセグメンテーション

```sql
WITH user_rfm AS (
  SELECT
    buyer.user_id,
    -- Recency（最終購入日からの経過日数）
    DATE_DIFF(CURRENT_DATE(), MAX(gmv_target_datetime.date_jst), DAY) AS recency_days,
    
    -- Frequency（購入回数）
    COUNT(DISTINCT payment_id) AS frequency,
    
    -- Monetary（平均購入金額）
    AVG(payment_amount) AS avg_monetary,
    SUM(payment_amount) AS total_monetary
    
  FROM `dwh_jp.order_payments`
  WHERE gmv_target_datetime.date_jst >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
    AND payment_amount > 0
  GROUP BY buyer.user_id
),

-- セグメント分類
user_segments AS (
  SELECT
    user_id,
    recency_days,
    frequency,
    avg_monetary,
    total_monetary,
    
    -- 頻度セグメント
    CASE
      WHEN frequency >= 12 THEN 'High'  -- 月1回以上
      WHEN frequency >= 4 THEN 'Medium' -- 3ヶ月に1回
      ELSE 'Low'
    END AS frequency_segment,
    
    -- 金額セグメント
    CASE
      WHEN avg_monetary >= 50000 THEN 'High'
      WHEN avg_monetary >= 20000 THEN 'Premium'
      ELSE 'Standard'
    END AS monetary_segment
    
  FROM user_rfm
),

-- 9セグメント命名
nine_segments AS (
  SELECT
    *,
    CASE
      WHEN frequency_segment = 'High' AND monetary_segment = 'High' THEN 'VIP'
      WHEN frequency_segment = 'High' AND monetary_segment = 'Premium' THEN 'Premium Frequent'
      WHEN frequency_segment = 'High' AND monetary_segment = 'Standard' THEN 'Volume Buyer'
      WHEN frequency_segment = 'Medium' AND monetary_segment = 'High' THEN 'High Value'
      WHEN frequency_segment = 'Medium' AND monetary_segment = 'Premium' THEN 'Core'
      WHEN frequency_segment = 'Medium' AND monetary_segment = 'Standard' THEN 'Standard'
      WHEN frequency_segment = 'Low' AND monetary_segment = 'High' THEN 'Potential VIP'
      WHEN frequency_segment = 'Low' AND monetary_segment = 'Premium' THEN 'Occasional'
      WHEN frequency_segment = 'Low' AND monetary_segment = 'Standard' THEN 'Light User'
    END AS segment_name
  FROM user_segments
)
```

### Phase 2: ブランド選好分析

```sql
WITH segment_brand_purchases AS (
  SELECT
    ns.segment_name,
    op.primary_brand_name.jp AS brand_name,
    COUNT(DISTINCT op.buyer.user_id) AS buy_uu,
    COUNT(DISTINCT op.payment_id) AS payment_count,
    SUM(op.payment_amount) AS gmv,
    AVG(op.payment_amount) AS avg_price
    
  FROM `dwh_jp.order_payments` op
  INNER JOIN nine_segments ns
    ON op.buyer.user_id = ns.user_id
  WHERE op.gmv_target_datetime.date_jst >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
    AND op.payment_amount > 0
    AND op.primary_brand_name.jp IS NOT NULL
  GROUP BY ns.segment_name, brand_name
),

-- セグメント別ブランドランキング
brand_ranking_by_segment AS (
  SELECT
    segment_name,
    brand_name,
    buy_uu,
    payment_count,
    gmv,
    avg_price,
    -- セグメント内でのランキング
    ROW_NUMBER() OVER (PARTITION BY segment_name ORDER BY gmv DESC) AS brand_rank,
    -- セグメント内でのGMVシェア
    gmv / SUM(gmv) OVER (PARTITION BY segment_name) * 100 AS gmv_share_pct
  FROM segment_brand_purchases
)
```

### Phase 3: ブランド特性分析

```sql
-- ブランドごとのセグメント分布
brand_segment_distribution AS (
  SELECT
    brand_name,
    segment_name,
    buy_uu,
    gmv,
    -- ブランド内でのセグメント構成比
    buy_uu / SUM(buy_uu) OVER (PARTITION BY brand_name) * 100 AS segment_composition_pct,
    -- 全体に対するシェア
    gmv / SUM(gmv) OVER () * 100 AS total_gmv_share_pct
  FROM segment_brand_purchases
)
```

---

## 🔍 分析項目

### 1. セグメント別分析
- ✅ 各セグメントのユーザー数・構成比
- ✅ セグメント別GMV・平均購入単価
- ✅ セグメント別Top10ブランド
- ✅ セグメント別カテゴリ選好（スニーカー/アパレル/その他）

### 2. ブランド別分析
- ✅ ブランド別セグメント構成比
- ✅ ブランドのポジショニングマップ（単価×頻度）
- ✅ ブランドのターゲット層特定

### 3. クロス分析
- ✅ セグメント間の移行分析（成長/離脱パターン）
- ✅ ブランド併買分析（セグメント別）
- ✅ 新規/既存別のブランド選好

---

## 📊 可視化プラン

### 1. 9segsマトリクス（ヒートマップ）
```
        Standard    Premium      High
High    [Volume]   [Premium F]  [VIP]
        
Medium  [Standard] [Core]       [High Value]

Low     [Light]    [Occasional] [Potential VIP]
```

### 2. セグメント別ブランドTOP10（棒グラフ）
- 各セグメントでの人気ブランドランキング
- GMVベース・UUベースの両方

### 3. ブランドポジショニングマップ（散布図）
- X軸: 平均単価
- Y軸: 購入頻度
- バブルサイズ: GMV規模
- 色: セグメント

### 4. セグメント別ブランドシェア（積み上げ棒グラフ）
- セグメント別のブランド構成比

### 5. ブランド別セグメント構成（円グラフ or 100%積み上げ棒）
- 主要ブランド×セグメント分布

---

## 🚀 実行プラン

### Step 1: データ取得 [Week 1]
- [ ] RFM分析クエリ実行
- [ ] セグメント分類結果確認
- [ ] セグメント別基礎統計確認

### Step 2: ブランド分析 [Week 1-2]
- [ ] セグメント×ブランドマトリクス作成
- [ ] Top20ブランドの抽出
- [ ] ブランド特性分析

### Step 3: 可視化 [Week 2]
- [ ] Python/Tableau/Looker Studioで可視化
- [ ] ダッシュボード作成
- [ ] インサイト抽出

### Step 4: レポーティング [Week 2-3]
- [ ] 分析結果サマリー作成
- [ ] アクションプラン提案
- [ ] 関係者レビュー

---

## 💡 想定されるインサイト例

### セグメント別の示唆
- **VIPセグメント**: Nike、Supreme、OFF-WHITE等のハイプブランド選好
- **Coreセグメント**: New Balance、Adidas等の定番ブランド
- **Light User**: エントリー価格帯のブランド

### マーケティング施策への活用
1. **VIP/High Value**: 限定品・先行販売の案内
2. **Core**: 定番商品のクーポン施策
3. **Potential VIP**: リテンション施策で育成
4. **Light User**: エントリー商品の訴求

### 在庫・仕入れ戦略
- セグメント別の需要予測
- ブランド別の最適在庫配分
- 新規ブランド導入の判断材料

---

## 📁 成果物

1. **SQLクエリファイル**
   - `snkrdunk_9segs_segmentation.sql`
   - `snkrdunk_9segs_brand_analysis.sql`
   - `snkrdunk_9segs_cross_analysis.sql`

2. **分析結果データ**
   - `9segs_user_segments.csv`
   - `9segs_brand_preference.csv`
   - `9segs_segment_summary.csv`

3. **可視化ダッシュボード**
   - Tableau/Looker Studio/Python Notebook

4. **分析レポート**
   - エグゼクティブサマリー
   - 詳細分析結果
   - アクションプラン

---

## ⚠️ 注意事項

1. **データ期間**: 直近12ヶ月を推奨（季節性を考慮）
2. **除外条件**: Y2S、WASABI、返品等を除外するか要検討
3. **セグメント閾値**: 初回は仮説値で設定し、分布を見て調整
4. **ブランド名寄せ**: 表記ゆれの統一が必要
5. **プライバシー**: 個人を特定できないよう配慮

---

## 🔄 継続的な活用

### 月次更新
- セグメント構成の変化追跡
- ブランドトレンドの把握
- 施策効果の測定

### アクション連携
- CRMツールへのセグメント情報連携
- マーケティングオートメーション
- パーソナライゼーション施策

### 深掘り分析
- コホート分析との組み合わせ
- LTV予測モデルの構築
- チャーンリスク分析


