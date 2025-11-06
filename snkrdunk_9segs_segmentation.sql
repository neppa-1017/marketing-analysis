-- ========================================
-- スニダンユーザー 9segs分析 - セグメンテーション
-- ========================================
-- 目的: RFM分析により9セグメントに分類
-- 期間: 直近12ヶ月
-- ========================================

-- Step 1: ユーザー別RFM計算
WITH user_rfm AS (
  SELECT
    buyer.user_id,
    
    -- Recency（最終購入日からの経過日数）
    DATE_DIFF(CURRENT_DATE(), MAX(gmv_target_datetime.date_jst), DAY) AS recency_days,
    
    -- Frequency（購入回数 - 直近12ヶ月）
    COUNT(DISTINCT payment_id) AS frequency,
    
    -- Monetary（金額指標）
    AVG(payment_amount) AS avg_monetary,
    SUM(payment_amount) AS total_monetary,
    APPROX_QUANTILES(payment_amount, 2)[OFFSET(1)] AS median_monetary,
    
    -- 初回購入日
    MIN(gmv_target_datetime.date_jst) AS first_purchase_date,
    -- 最終購入日
    MAX(gmv_target_datetime.date_jst) AS last_purchase_date,
    
  FROM `dwh_jp.order_payments`
  WHERE gmv_target_datetime.date_jst >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
    AND payment_amount > 0
    AND payment_amount IS NOT NULL
    AND buyer.user_id IS NOT NULL
  GROUP BY buyer.user_id
),

-- Step 2: セグメント分類
user_segments AS (
  SELECT
    user_id,
    recency_days,
    frequency,
    avg_monetary,
    total_monetary,
    median_monetary,
    first_purchase_date,
    last_purchase_date,
    
    -- 活動期間（月数）
    DATE_DIFF(last_purchase_date, first_purchase_date, MONTH) + 1 AS active_months,
    
    -- 頻度セグメント（12ヶ月ベース）
    CASE
      WHEN frequency >= 12 THEN 'High'    -- 月1回以上
      WHEN frequency >= 4 THEN 'Medium'   -- 3ヶ月に1回
      ELSE 'Low'                          -- 3ヶ月に1回未満
    END AS frequency_segment,
    
    -- 金額セグメント（平均単価ベース）
    CASE
      WHEN avg_monetary >= 50000 THEN 'High'      -- 5万円以上
      WHEN avg_monetary >= 20000 THEN 'Premium'   -- 2-5万円
      ELSE 'Standard'                             -- 2万円未満
    END AS monetary_segment,
    
  FROM user_rfm
),

-- Step 3: 9セグメント命名と優先度付け
nine_segments AS (
  SELECT
    *,
    
    -- セグメント名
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
    
    -- マーケティング優先度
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
)

-- Step 4: セグメント別サマリー
SELECT
  segment_name,
  frequency_segment,
  monetary_segment,
  priority,
  
  -- ユーザー数
  COUNT(*) AS user_count,
  COUNT(*) / SUM(COUNT(*)) OVER () * 100 AS user_composition_pct,
  
  -- RFM統計
  AVG(recency_days) AS avg_recency_days,
  AVG(frequency) AS avg_frequency,
  AVG(avg_monetary) AS avg_unit_price,
  AVG(total_monetary) AS avg_ltv,
  
  -- 金額統計
  SUM(total_monetary) AS total_gmv,
  SUM(total_monetary) / SUM(SUM(total_monetary)) OVER () * 100 AS gmv_share_pct,
  
  -- 中央値
  APPROX_QUANTILES(avg_monetary, 2)[OFFSET(1)] AS median_unit_price,
  APPROX_QUANTILES(total_monetary, 2)[OFFSET(1)] AS median_ltv,
  
FROM nine_segments
GROUP BY 
  segment_name,
  frequency_segment,
  monetary_segment,
  priority
ORDER BY priority
;

-- ========================================
-- 参考: ユーザーレベルのセグメント情報出力
-- ========================================
-- 個別ユーザーのセグメント情報が必要な場合は以下を実行
/*
SELECT
  user_id,
  segment_name,
  frequency_segment,
  monetary_segment,
  priority,
  recency_days,
  frequency,
  avg_monetary,
  total_monetary,
  first_purchase_date,
  last_purchase_date,
  active_months
FROM nine_segments
ORDER BY priority, total_monetary DESC
;
*/


