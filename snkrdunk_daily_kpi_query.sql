-- スニダン Daily KPI集計クエリ (2025年6月〜9月)
-- Buy UU / List UU / Payment Count / GMV を新規/既存で分けて集計

WITH 
-- 出品者の初回出品日を特定
seller_first_listing AS (
  SELECT 
    seller.user_id,
    MIN(listing_at.date_jst) AS first_listing_date
  FROM `dwh_jp.order_payments`
  WHERE seller.user_id IS NOT NULL
    AND listing_at.date_jst IS NOT NULL
  GROUP BY seller.user_id
),

-- 日次集計ベース
daily_payments AS (
  SELECT
    gmv_target_datetime.date_jst AS date,
    
    -- Buy UU関連
    buyer.user_id AS buyer_id,
    is_first_purchase,
    
    -- List UU関連
    seller.user_id AS seller_id,
    listing_at.date_jst AS listing_date,
    CASE 
      WHEN sfl.first_listing_date = gmv_target_datetime.date_jst THEN TRUE
      ELSE FALSE 
    END AS is_first_listing,
    
    -- Payment & GMV
    payment_id,
    payment_amount,
    
  FROM `dwh_jp.order_payments` op
  LEFT JOIN seller_first_listing sfl 
    ON op.seller.user_id = sfl.user_id
  WHERE gmv_target_datetime.date_jst BETWEEN '2025-06-01' AND '2025-09-30'
    AND payment_amount IS NOT NULL
    AND payment_amount > 0
)

-- 最終集計
SELECT
  date,
  
  -- Buy UU
  COUNT(DISTINCT CASE WHEN is_first_purchase = TRUE THEN buyer_id END) AS buy_uu_new,
  COUNT(DISTINCT CASE WHEN is_first_purchase = FALSE THEN buyer_id END) AS buy_uu_existing,
  COUNT(DISTINCT buyer_id) AS buy_uu_total,
  
  -- List UU
  COUNT(DISTINCT CASE WHEN is_first_listing = TRUE THEN seller_id END) AS list_uu_new,
  COUNT(DISTINCT CASE WHEN is_first_listing = FALSE THEN seller_id END) AS list_uu_existing,
  COUNT(DISTINCT seller_id) AS list_uu_total,
  
  -- Payment Count
  COUNT(DISTINCT CASE WHEN is_first_purchase = TRUE THEN payment_id END) AS payment_count_new,
  COUNT(DISTINCT CASE WHEN is_first_purchase = FALSE THEN payment_id END) AS payment_count_existing,
  COUNT(DISTINCT payment_id) AS payment_count_total,
  
  -- GMV
  SUM(CASE WHEN is_first_purchase = TRUE THEN payment_amount END) AS gmv_new,
  SUM(CASE WHEN is_first_purchase = FALSE THEN payment_amount END) AS gmv_existing,
  SUM(payment_amount) AS gmv_total,
  
FROM daily_payments
GROUP BY date
ORDER BY date
;


