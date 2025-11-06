-- ポケモンカードゲームカテゴリ buy UU / payment count 分析
-- 期間: 2025年1月1日～2025年10月5日
-- セグメント: 新規/既存

WITH pokemon_card_payments AS (
  SELECT
    payment_id,
    buyer.user_id AS buyer_user_id,
    is_first_purchase,
    payment_created.date_jst AS payment_date,
    payment_status,
    primary_root_category.name_jp AS category_name_jp,
    primary_root_category.name_en AS category_name_en
  FROM
    `dwh_jp.order_payments`
  WHERE
    -- 期間フィルタ
    payment_created.date_jst BETWEEN '2025-01-01' AND '2025-10-05'
    -- ポケモンカードゲームカテゴリフィルタ（日本語名または英語名で該当する場合）
    AND (
      LOWER(primary_root_category.name_jp) LIKE '%ポケモン%'
      OR LOWER(primary_root_category.name_en) LIKE '%pokemon%'
    )
    -- 支払いが完了したもののみ（必要に応じて調整）
    AND payment_status.id IN (2, 3) -- 2: authorized, 3: paid (実際のステータスIDは確認が必要)
)

SELECT
  -- 新規/既存セグメント
  CASE 
    WHEN is_first_purchase = TRUE THEN '新規'
    ELSE '既存'
  END AS user_segment,
  
  -- buy UU（購入ユニークユーザー数）
  COUNT(DISTINCT buyer_user_id) AS buy_uu,
  
  -- payment count（支払い件数）
  COUNT(payment_id) AS payment_count,
  
  -- 参考：1人あたりの購入回数
  ROUND(COUNT(payment_id) / COUNT(DISTINCT buyer_user_id), 2) AS avg_payments_per_user

FROM
  pokemon_card_payments
GROUP BY
  user_segment
ORDER BY
  user_segment;


-- 【補足クエリ1】月別推移を見る場合
/*
WITH pokemon_card_payments AS (
  SELECT
    payment_id,
    buyer.user_id AS buyer_user_id,
    is_first_purchase,
    payment_created.date_jst AS payment_date,
    payment_created.month_jst AS payment_month,
    payment_status,
    primary_root_category.name_jp AS category_name_jp
  FROM
    `dwh_jp.order_payments`
  WHERE
    payment_created.date_jst BETWEEN '2025-01-01' AND '2025-10-05'
    AND (
      LOWER(primary_root_category.name_jp) LIKE '%ポケモン%'
      OR LOWER(primary_root_category.name_en) LIKE '%pokemon%'
    )
    AND payment_status.id IN (2, 3)
)

SELECT
  payment_month,
  CASE 
    WHEN is_first_purchase = TRUE THEN '新規'
    ELSE '既存'
  END AS user_segment,
  COUNT(DISTINCT buyer_user_id) AS buy_uu,
  COUNT(payment_id) AS payment_count
FROM
  pokemon_card_payments
GROUP BY
  payment_month,
  user_segment
ORDER BY
  payment_month,
  user_segment;
*/


-- 【補足クエリ2】カテゴリ名を確認する場合
/*
SELECT
  primary_root_category.name_jp,
  primary_root_category.name_en,
  COUNT(*) AS payment_count
FROM
  `dwh_jp.order_payments`
WHERE
  payment_created.date_jst BETWEEN '2025-01-01' AND '2025-10-05'
  AND (
    LOWER(primary_root_category.name_jp) LIKE '%ポケモン%'
    OR LOWER(primary_root_category.name_jp) LIKE '%カード%'
    OR LOWER(primary_root_category.name_en) LIKE '%pokemon%'
    OR LOWER(primary_root_category.name_en) LIKE '%card%'
  )
GROUP BY
  primary_root_category.name_jp,
  primary_root_category.name_en
ORDER BY
  payment_count DESC;
*/


