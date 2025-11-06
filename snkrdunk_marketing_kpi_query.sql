-- スニダン マーケティングコスト & KPI集計クエリ
-- 期間: 2025年1月〜10月
-- 目的: 経営報告用のマーケティング効率分析

WITH 
-- 月次KPI集計
monthly_kpi AS (
  SELECT
    gmv_target_datetime.month_jst AS month,
    
    -- Buy UU（購入ユーザー数）
    COUNT(DISTINCT buyer.user_id) AS buy_uu_total,
    COUNT(DISTINCT CASE WHEN is_first_purchase = TRUE THEN buyer.user_id END) AS buy_uu_new,
    COUNT(DISTINCT CASE WHEN is_first_purchase = FALSE THEN buyer.user_id END) AS buy_uu_existing,
    
    -- Payment Count（決済件数）
    COUNT(DISTINCT payment_id) AS payment_count_total,
    COUNT(DISTINCT CASE WHEN is_first_purchase = TRUE THEN payment_id END) AS payment_count_new,
    COUNT(DISTINCT CASE WHEN is_first_purchase = FALSE THEN payment_id END) AS payment_count_existing,
    
    -- GMV（流通総額）
    SUM(payment_amount) AS gmv_total,
    SUM(CASE WHEN is_first_purchase = TRUE THEN payment_amount END) AS gmv_new,
    SUM(CASE WHEN is_first_purchase = FALSE THEN payment_amount END) AS gmv_existing,
    
    -- クーポン値引きコスト
    SUM(COALESCE(coupon.amount, 0)) AS coupon_discount_cost,
    COUNT(DISTINCT CASE WHEN coupon.amount IS NOT NULL AND coupon.amount > 0 THEN payment_id END) AS coupon_used_count,
    
    -- 平均単価
    AVG(payment_amount) AS avg_payment_amount,
    
    -- チャネル別内訳
    COUNT(DISTINCT CASE WHEN is_y2s = TRUE THEN payment_id END) AS y2s_payment_count,
    COUNT(DISTINCT CASE WHEN is_wasabi = TRUE THEN payment_id END) AS wasabi_payment_count,
    COUNT(DISTINCT CASE WHEN is_retail = TRUE THEN payment_id END) AS retail_payment_count,
    
    SUM(CASE WHEN is_y2s = TRUE THEN payment_amount END) AS y2s_gmv,
    SUM(CASE WHEN is_wasabi = TRUE THEN payment_amount END) AS wasabi_gmv,
    SUM(CASE WHEN is_retail = TRUE THEN payment_amount END) AS retail_gmv
    
  FROM `dwh_jp.order_payments`
  WHERE gmv_target_datetime.date_jst BETWEEN '2025-01-01' AND '2025-10-31'
    AND payment_status.id IN (4, 5, 6)  -- 完了、配送済み、受取済みステータス
    AND payment_amount IS NOT NULL
    AND payment_amount > 0
  GROUP BY gmv_target_datetime.month_jst
)

-- 最終出力
SELECT
  month,
  
  -- Buy UU指標
  buy_uu_total,
  buy_uu_new,
  buy_uu_existing,
  ROUND(buy_uu_new * 100.0 / NULLIF(buy_uu_total, 0), 1) AS buy_uu_new_ratio,
  
  -- Payment Count指標
  payment_count_total,
  payment_count_new,
  payment_count_existing,
  ROUND(payment_count_new * 100.0 / NULLIF(payment_count_total, 0), 1) AS payment_count_new_ratio,
  
  -- GMV指標（百万円単位）
  ROUND(gmv_total / 1000000.0, 2) AS gmv_total_million,
  ROUND(gmv_new / 1000000.0, 2) AS gmv_new_million,
  ROUND(gmv_existing / 1000000.0, 2) AS gmv_existing_million,
  ROUND(gmv_new * 100.0 / NULLIF(gmv_total, 0), 1) AS gmv_new_ratio,
  
  -- 平均単価
  ROUND(avg_payment_amount, 0) AS avg_payment_amount,
  
  -- クーポン値引きコスト（百万円単位）
  ROUND(coupon_discount_cost / 1000000.0, 2) AS coupon_cost_million,
  coupon_used_count,
  ROUND(coupon_used_count * 100.0 / NULLIF(payment_count_total, 0), 1) AS coupon_usage_rate,
  
  -- チャネル別内訳
  y2s_payment_count,
  wasabi_payment_count,
  retail_payment_count,
  ROUND(y2s_gmv / 1000000.0, 2) AS y2s_gmv_million,
  ROUND(wasabi_gmv / 1000000.0, 2) AS wasabi_gmv_million,
  ROUND(retail_gmv / 1000000.0, 2) AS retail_gmv_million

FROM monthly_kpi
ORDER BY month
;


-- ========================================
-- 補足: デジタル広告費用データの準備
-- ========================================
-- デジタル広告費用は別途広告管理ツール（Google Ads、Meta Ads等）から取得し、
-- 下記のようなCSVフォーマットで準備してください：
--
-- month,digital_ad_cost
-- 2025-01-01,15000000
-- 2025-02-01,16000000
-- ...
--
-- PythonスクリプトでこのCSVと上記クエリ結果を統合して分析します。

