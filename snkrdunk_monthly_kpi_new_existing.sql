-- ========================================
-- スニダン 月次KPI集計（新規/既存別）
-- ========================================
-- 目的: Buy UU / Payment Count / GMVを新規・既存別に月次集計
-- 期間: 2025年1月〜2025年10月
-- データソース: dwh_jp.order_payments
-- ========================================

WITH monthly_data AS (
  SELECT
    gmv_target_datetime.month_jst AS target_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS target_month_jp,
    
    -- 新規/既存フラグ
    is_first_purchase,
    
    -- ユーザーID
    buyer.user_id AS buyer_user_id,
    
    -- トランザクション情報
    payment_id,
    payment_amount
    
  FROM `dwh_jp.order_payments`
  
  WHERE 
    -- 期間指定: 2025年1月〜2025年10月
    gmv_target_datetime.month_jst BETWEEN '2025-01-01' AND '2025-10-01'
    
    -- 決済完了ステータス（4: 完了, 5: 配送済み, 6: 受取済み）
    AND payment_status.id IN (4, 5, 6)
    
    -- 有効な決済金額
    AND payment_amount > 0
    AND payment_amount IS NOT NULL
    
    -- 有効なユーザー
    AND buyer.user_id IS NOT NULL
)

-- 月次集計
SELECT
  target_month,
  target_month_jp,
  
  -- ========== 新規ユーザー指標 ==========
  COUNT(DISTINCT CASE WHEN is_first_purchase THEN buyer_user_id END) AS buy_uu_new,
  COUNT(CASE WHEN is_first_purchase THEN payment_id END) AS payment_count_new,
  SUM(CASE WHEN is_first_purchase THEN payment_amount END) AS gmv_new,
  ROUND(SUM(CASE WHEN is_first_purchase THEN payment_amount END) / 1000000, 2) AS gmv_new_million_jpy,
  
  -- 新規の平均購入単価
  ROUND(AVG(CASE WHEN is_first_purchase THEN payment_amount END), 0) AS avg_price_new,
  
  -- ========== 既存ユーザー指標 ==========
  COUNT(DISTINCT CASE WHEN NOT is_first_purchase THEN buyer_user_id END) AS buy_uu_existing,
  COUNT(CASE WHEN NOT is_first_purchase THEN payment_id END) AS payment_count_existing,
  SUM(CASE WHEN NOT is_first_purchase THEN payment_amount END) AS gmv_existing,
  ROUND(SUM(CASE WHEN NOT is_first_purchase THEN payment_amount END) / 1000000, 2) AS gmv_existing_million_jpy,
  
  -- 既存の平均購入単価
  ROUND(AVG(CASE WHEN NOT is_first_purchase THEN payment_amount END), 0) AS avg_price_existing,
  
  -- ========== 合計指標 ==========
  COUNT(DISTINCT buyer_user_id) AS buy_uu_total,
  COUNT(payment_id) AS payment_count_total,
  SUM(payment_amount) AS gmv_total,
  ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_total_million_jpy,
  
  -- 全体の平均購入単価
  ROUND(AVG(payment_amount), 0) AS avg_price_total,
  
  -- ========== 構成比 ==========
  -- 新規比率
  ROUND(COUNT(DISTINCT CASE WHEN is_first_purchase THEN buyer_user_id END) * 100.0 
    / COUNT(DISTINCT buyer_user_id), 2) AS new_uu_pct,
  
  ROUND(COUNT(CASE WHEN is_first_purchase THEN payment_id END) * 100.0 
    / COUNT(payment_id), 2) AS new_payment_pct,
  
  ROUND(SUM(CASE WHEN is_first_purchase THEN payment_amount END) * 100.0 
    / SUM(payment_amount), 2) AS new_gmv_pct,
  
  -- 既存比率
  ROUND(COUNT(DISTINCT CASE WHEN NOT is_first_purchase THEN buyer_user_id END) * 100.0 
    / COUNT(DISTINCT buyer_user_id), 2) AS existing_uu_pct,
  
  ROUND(COUNT(CASE WHEN NOT is_first_purchase THEN payment_id END) * 100.0 
    / COUNT(payment_id), 2) AS existing_payment_pct,
  
  ROUND(SUM(CASE WHEN NOT is_first_purchase THEN payment_amount END) * 100.0 
    / SUM(payment_amount), 2) AS existing_gmv_pct

FROM monthly_data

GROUP BY 
  target_month,
  target_month_jp

ORDER BY target_month
;


-- ========================================
-- 参考: 前月比・前年同月比の計算
-- ========================================
/*
WITH monthly_data AS (
  -- 上記と同じロジック
  ...
),

monthly_summary AS (
  -- 上記の月次集計
  ...
)

SELECT
  target_month,
  target_month_jp,
  
  -- 現在月の指標
  buy_uu_new,
  buy_uu_existing,
  buy_uu_total,
  gmv_new_million_jpy,
  gmv_existing_million_jpy,
  gmv_total_million_jpy,
  
  -- 前月比（MoM: Month over Month）
  ROUND((buy_uu_total - LAG(buy_uu_total) OVER (ORDER BY target_month)) * 100.0 
    / LAG(buy_uu_total) OVER (ORDER BY target_month), 2) AS buy_uu_mom_pct,
  
  ROUND((gmv_total - LAG(gmv_total) OVER (ORDER BY target_month)) * 100.0 
    / LAG(gmv_total) OVER (ORDER BY target_month), 2) AS gmv_mom_pct,
  
  -- 前年同月比（YoY: Year over Year）
  ROUND((buy_uu_total - LAG(buy_uu_total, 12) OVER (ORDER BY target_month)) * 100.0 
    / LAG(buy_uu_total, 12) OVER (ORDER BY target_month), 2) AS buy_uu_yoy_pct,
  
  ROUND((gmv_total - LAG(gmv_total, 12) OVER (ORDER BY target_month)) * 100.0 
    / LAG(gmv_total, 12) OVER (ORDER BY target_month), 2) AS gmv_yoy_pct

FROM monthly_summary
ORDER BY target_month
;
*/


-- ========================================
-- 出力カラム説明
-- ========================================
/*
【基本情報】
- target_month: 対象月（YYYY-MM-DD形式）
- target_month_jp: 対象月（日本語表記）

【新規ユーザー指標】
- buy_uu_new: 新規購入ユニークユーザー数
- payment_count_new: 新規購入決済件数
- gmv_new: 新規GMV（円）
- gmv_new_million_jpy: 新規GMV（百万円）
- avg_price_new: 新規平均購入単価

【既存ユーザー指標】
- buy_uu_existing: 既存購入ユニークユーザー数
- payment_count_existing: 既存購入決済件数
- gmv_existing: 既存GMV（円）
- gmv_existing_million_jpy: 既存GMV（百万円）
- avg_price_existing: 既存平均購入単価

【合計指標】
- buy_uu_total: 合計購入ユニークユーザー数
- payment_count_total: 合計決済件数
- gmv_total: 合計GMV（円）
- gmv_total_million_jpy: 合計GMV（百万円）
- avg_price_total: 全体平均購入単価

【構成比】
- new_uu_pct: 新規ユーザー比率（%）
- new_payment_pct: 新規決済比率（%）
- new_gmv_pct: 新規GMV比率（%）
- existing_uu_pct: 既存ユーザー比率（%）
- existing_payment_pct: 既存決済比率（%）
- existing_gmv_pct: 既存GMV比率（%）
*/

