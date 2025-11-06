/*
================================================================================
スニダン カテゴリ別月次分析クエリ
================================================================================
期間: 2024年10月〜2025年9月
指標: Buy UU（購入ユニークユーザー数）, Payment Count（決済件数）, GMV（取引総額）
テーブル: dwh_jp.order_payments
================================================================================
*/

-- ============================================================================
-- メインクエリ: カテゴリ別月次集計
-- ============================================================================
SELECT
    -- 年月
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    
    -- カテゴリ情報
    COALESCE(primary_root_category.name_jp, 'その他') AS root_category_name,
    COALESCE(primary_apparel_category.name_jp, 'その他') AS apparel_category_name,
    COALESCE(department_name, 'その他') AS department_name,
    COALESCE(item_type, 'その他') AS item_type,
    
    -- 購入ユニークユーザー数（Buy UU）
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    
    -- 決済件数（Payment Count）
    COUNT(DISTINCT payment_id) AS payment_count,
    
    -- GMV（取引総額）
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    
    -- 参考指標
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount,
    ROUND(SUM(payment_amount) / COUNT(DISTINCT buyer.user_id), 0) AS gmv_per_user
    
FROM
    `dwh_jp.order_payments`
    
WHERE
    -- 期間: 2024年10月〜2025年9月
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    
    -- 決済完了済みのみ
    AND payment_status.id IN (4, 5, 6)  -- 4:完了, 5:配送済み, 6:受取済み
    
    -- 金額が正の値
    AND payment_amount > 0
    
    -- buyer.user_idが存在する
    AND buyer.user_id IS NOT NULL
    
GROUP BY
    gmv_month,
    gmv_month_jp,
    root_category_name,
    apparel_category_name,
    department_name,
    item_type
    
ORDER BY
    gmv_month,
    gmv DESC;


-- ============================================================================
-- サブクエリ1: ルートカテゴリ別の月次集計
-- ============================================================================
/*
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(primary_root_category.name_jp, 'その他') AS category_name,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount
    
FROM
    `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY
    gmv_month,
    gmv_month_jp,
    category_name
    
ORDER BY
    gmv_month,
    gmv DESC;
*/


-- ============================================================================
-- サブクエリ2: アパレルカテゴリ別の月次集計
-- ============================================================================
/*
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(primary_apparel_category.name_jp, 'その他') AS category_name,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount
    
FROM
    `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY
    gmv_month,
    gmv_month_jp,
    category_name
    
ORDER BY
    gmv_month,
    gmv DESC;
*/


-- ============================================================================
-- サブクエリ3: アイテムタイプ別の月次集計（シンプル版）
-- ============================================================================
/*
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(item_type, 'その他') AS item_type,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount,
    
    -- 構成比
    ROUND(COUNT(DISTINCT payment_id) * 100.0 / SUM(COUNT(DISTINCT payment_id)) OVER (PARTITION BY gmv_target_datetime.month_jst), 2) AS payment_count_pct,
    ROUND(SUM(payment_amount) * 100.0 / SUM(SUM(payment_amount)) OVER (PARTITION BY gmv_target_datetime.month_jst), 2) AS gmv_pct
    
FROM
    `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY
    gmv_month,
    gmv_month_jp,
    item_type
    
ORDER BY
    gmv_month,
    gmv DESC;
*/


-- ============================================================================
-- サブクエリ4: 部門別の月次集計
-- ============================================================================
/*
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(department_name, 'その他') AS department,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount
    
FROM
    `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY
    gmv_month,
    gmv_month_jp,
    department
    
ORDER BY
    gmv_month,
    gmv DESC;
*/


-- ============================================================================
-- サブクエリ5: 月次サマリー（全体）
-- ============================================================================
/*
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    
    -- KPI
    COUNT(DISTINCT buyer.user_id) AS total_buy_uu,
    COUNT(DISTINCT payment_id) AS total_payment_count,
    SUM(payment_amount) AS total_gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS total_gmv_million_jpy,
    
    -- 平均値
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount,
    ROUND(SUM(payment_amount) / COUNT(DISTINCT buyer.user_id), 0) AS avg_gmv_per_user,
    ROUND(COUNT(DISTINCT payment_id) * 1.0 / COUNT(DISTINCT buyer.user_id), 2) AS avg_payment_per_user,
    
    -- 前月比
    ROUND((SUM(payment_amount) - LAG(SUM(payment_amount)) OVER (ORDER BY gmv_target_datetime.month_jst)) 
        * 100.0 / LAG(SUM(payment_amount)) OVER (ORDER BY gmv_target_datetime.month_jst), 2) AS gmv_mom_pct,
    ROUND((COUNT(DISTINCT buyer.user_id) - LAG(COUNT(DISTINCT buyer.user_id)) OVER (ORDER BY gmv_target_datetime.month_jst))
        * 100.0 / LAG(COUNT(DISTINCT buyer.user_id)) OVER (ORDER BY gmv_target_datetime.month_jst), 2) AS buy_uu_mom_pct
    
FROM
    `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY
    gmv_month,
    gmv_month_jp
    
ORDER BY
    gmv_month;
*/


-- ============================================================================
-- 参考: カテゴリマスタの確認用クエリ
-- ============================================================================
/*
-- ルートカテゴリの一覧
SELECT DISTINCT
    primary_root_category.id,
    primary_root_category.name_en,
    primary_root_category.name_jp,
    COUNT(*) as count
FROM
    `dwh_jp.order_payments`
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
GROUP BY 1, 2, 3
ORDER BY count DESC;

-- アパレルカテゴリの一覧
SELECT DISTINCT
    primary_apparel_category.id,
    primary_apparel_category.name_en,
    primary_apparel_category.name_jp,
    COUNT(*) as count
FROM
    `dwh_jp.order_payments`
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
GROUP BY 1, 2, 3
ORDER BY count DESC;

-- アイテムタイプの一覧
SELECT DISTINCT
    item_type,
    COUNT(*) as count
FROM
    `dwh_jp.order_payments`
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
GROUP BY 1
ORDER BY count DESC;

-- 部門の一覧
SELECT DISTINCT
    department_name,
    COUNT(*) as count
FROM
    `dwh_jp.order_payments`
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
GROUP BY 1
ORDER BY count DESC;
*/


