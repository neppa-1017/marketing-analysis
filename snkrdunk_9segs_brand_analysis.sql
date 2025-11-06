-- ========================================
-- スニダンユーザー 9segs分析 - ブランド選好分析
-- ========================================
-- 目的: 各セグメントのブランド選好を可視化
-- 期間: 直近12ヶ月
-- ========================================

-- Step 1: ユーザーセグメント（前クエリと同じロジック）
WITH user_rfm AS (
  SELECT
    buyer.user_id,
    DATE_DIFF(CURRENT_DATE(), MAX(gmv_target_datetime.date_jst), DAY) AS recency_days,
    COUNT(DISTINCT payment_id) AS frequency,
    AVG(payment_amount) AS avg_monetary,
    SUM(payment_amount) AS total_monetary,
  FROM `dwh_jp.order_payments`
  WHERE gmv_target_datetime.date_jst >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
    AND payment_amount > 0
    AND payment_amount IS NOT NULL
    AND buyer.user_id IS NOT NULL
  GROUP BY buyer.user_id
),

user_segments AS (
  SELECT
    user_id,
    CASE
      WHEN frequency >= 12 THEN 'High'
      WHEN frequency >= 4 THEN 'Medium'
      ELSE 'Low'
    END AS frequency_segment,
    CASE
      WHEN avg_monetary >= 50000 THEN 'High'
      WHEN avg_monetary >= 20000 THEN 'Premium'
      ELSE 'Standard'
    END AS monetary_segment,
  FROM user_rfm
),

nine_segments AS (
  SELECT
    user_id,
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
    END AS segment_name,
    CASE
      WHEN frequency_segment = 'High' AND monetary_segment = 'High' THEN 1
      WHEN frequency_segment = 'Medium' AND monetary_segment = 'High' THEN 2
      WHEN frequency_segment = 'High' AND monetary_segment = 'Premium' THEN 3
      WHEN frequency_segment = 'Low' AND monetary_segment = 'High' THEN 4
      WHEN frequency_segment = 'Medium' AND monetary_segment = 'Premium' THEN 5
      WHEN frequency_segment = 'High' AND monetary_segment = 'Standard' THEN 6
      WHEN frequency_segment = 'Medium' AND monetary_segment = 'Standard' THEN 7
      WHEN frequency_segment = 'Low' AND monetary_segment = 'Premium' THEN 8
      WHEN frequency_segment = 'Low' AND monetary_segment = 'Standard' THEN 9
    END AS priority,
  FROM user_segments
),

-- Step 2: セグメント別ブランド購入データ
segment_brand_purchases AS (
  SELECT
    ns.segment_name,
    ns.priority,
    COALESCE(op.primary_brand_name.jp, 'その他') AS brand_name,
    op.primary_root_category.name_jp AS category_name,
    
    -- 指標
    COUNT(DISTINCT op.buyer.user_id) AS buy_uu,
    COUNT(DISTINCT op.payment_id) AS payment_count,
    SUM(op.payment_amount) AS gmv,
    AVG(op.payment_amount) AS avg_price,
    
  FROM `dwh_jp.order_payments` op
  INNER JOIN nine_segments ns
    ON op.buyer.user_id = ns.user_id
  WHERE op.gmv_target_datetime.date_jst >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
    AND op.payment_amount > 0
  GROUP BY 
    ns.segment_name,
    ns.priority,
    brand_name,
    category_name
),

-- Step 3: セグメント別ブランドランキング
brand_ranking_by_segment AS (
  SELECT
    segment_name,
    priority,
    brand_name,
    category_name,
    buy_uu,
    payment_count,
    gmv,
    avg_price,
    
    -- セグメント内でのブランドランキング
    ROW_NUMBER() OVER (
      PARTITION BY segment_name 
      ORDER BY gmv DESC
    ) AS brand_rank_by_gmv,
    
    ROW_NUMBER() OVER (
      PARTITION BY segment_name 
      ORDER BY buy_uu DESC
    ) AS brand_rank_by_uu,
    
    -- セグメント内シェア
    gmv / SUM(gmv) OVER (PARTITION BY segment_name) * 100 AS gmv_share_in_segment,
    buy_uu / SUM(buy_uu) OVER (PARTITION BY segment_name) * 100 AS uu_share_in_segment,
    
  FROM segment_brand_purchases
)

-- Step 4: セグメント別Top20ブランド
SELECT
  segment_name,
  priority,
  brand_rank_by_gmv,
  brand_name,
  category_name,
  
  -- メイン指標
  buy_uu,
  payment_count,
  gmv,
  ROUND(avg_price, 0) AS avg_price,
  
  -- シェア
  ROUND(gmv_share_in_segment, 2) AS gmv_share_pct,
  ROUND(uu_share_in_segment, 2) AS uu_share_pct,
  
  -- 購入頻度（1人あたり購入回数）
  ROUND(payment_count / buy_uu, 2) AS purchase_freq_per_user,
  
FROM brand_ranking_by_segment
WHERE brand_rank_by_gmv <= 20  -- Top20のみ
ORDER BY 
  priority,
  brand_rank_by_gmv
;

-- ========================================
-- 参考クエリ: ブランド別のセグメント構成比
-- ========================================
/*
WITH ... (上記と同じCTE) ...,

brand_segment_distribution AS (
  SELECT
    brand_name,
    segment_name,
    priority,
    buy_uu,
    gmv,
    
    -- ブランド内でのセグメント構成比
    buy_uu / SUM(buy_uu) OVER (PARTITION BY brand_name) * 100 AS segment_composition_pct,
    
  FROM segment_brand_purchases
  WHERE brand_name IN (
    -- 主要ブランドTop50を抽出
    SELECT brand_name
    FROM (
      SELECT 
        brand_name,
        SUM(gmv) AS total_gmv
      FROM segment_brand_purchases
      GROUP BY brand_name
      ORDER BY total_gmv DESC
      LIMIT 50
    )
  )
)

SELECT
  brand_name,
  segment_name,
  priority,
  buy_uu,
  gmv,
  ROUND(segment_composition_pct, 2) AS segment_composition_pct
FROM brand_segment_distribution
ORDER BY 
  brand_name,
  priority
;
*/


