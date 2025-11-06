# スニダン カテゴリ別月次分析クエリ

## 📊 概要

**期間**: 2024年10月〜2025年9月  
**データソース**: `dwh_jp.order_payments`  
**抽出指標**:
- **Buy UU**: 購入ユニークユーザー数
- **Payment Count**: 決済件数
- **GMV**: 取引総額（Gross Merchandise Value）

## 🗂️ カテゴリ階層

`order_payments`テーブルには以下のカテゴリ情報があります：

```
├── primary_root_category（ルートカテゴリ）
│   ├── name_jp: 日本語名
│   └── name_en: 英語名
│
├── primary_apparel_category（アパレルカテゴリ）
│   ├── name_jp: 日本語名
│   └── name_en: 英語名
│
├── primary_apparel_sub_category（アパレルサブカテゴリ）
│   ├── name_jp: 日本語名
│   └── name_en: 英語名
│
├── department_name（部門名）
│   └── STRING型
│
└── item_type（アイテムタイプ）
    └── STRING型（例: sneaker, apparel, accessory）
```

## 📝 クエリ一覧

### 1️⃣ メインクエリ: 全カテゴリ統合版

全てのカテゴリ情報を含む詳細な集計。最も包括的なデータが取得できます。

```sql
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    
    COALESCE(primary_root_category.name_jp, 'その他') AS root_category_name,
    COALESCE(primary_apparel_category.name_jp, 'その他') AS apparel_category_name,
    COALESCE(department_name, 'その他') AS department_name,
    COALESCE(item_type, 'その他') AS item_type,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount,
    ROUND(SUM(payment_amount) / COUNT(DISTINCT buyer.user_id), 0) AS gmv_per_user
    
FROM `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY
    gmv_month, gmv_month_jp,
    root_category_name, apparel_category_name,
    department_name, item_type
    
ORDER BY gmv_month, gmv DESC;
```

**出力例:**
| gmv_month | gmv_month_jp | root_category_name | buy_uu | payment_count | gmv | gmv_million_jpy |
|-----------|--------------|-------------------|--------|---------------|-----|-----------------|
| 2024-10-01 | 2024年10月 | スニーカー | 15,234 | 23,456 | 450,000,000 | 450.00 |

---

### 2️⃣ アイテムタイプ別（推奨）

最もシンプルで実用的。スニーカー、アパレル、アクセサリーなど大分類での集計。

```sql
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(item_type, 'その他') AS item_type,
    
    -- 主要指標
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount,
    
    -- 構成比
    ROUND(COUNT(DISTINCT payment_id) * 100.0 / 
        SUM(COUNT(DISTINCT payment_id)) OVER (PARTITION BY gmv_target_datetime.month_jst), 2) AS payment_count_pct,
    ROUND(SUM(payment_amount) * 100.0 / 
        SUM(SUM(payment_amount)) OVER (PARTITION BY gmv_target_datetime.month_jst), 2) AS gmv_pct
    
FROM `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY gmv_month, gmv_month_jp, item_type
    
ORDER BY gmv_month, gmv DESC;
```

**出力例:**
| gmv_month | item_type | buy_uu | payment_count | gmv_million_jpy | payment_count_pct | gmv_pct |
|-----------|-----------|--------|---------------|-----------------|-------------------|---------|
| 2024-10-01 | sneaker | 12,345 | 18,900 | 350.50 | 65.0 | 70.5 |
| 2024-10-01 | apparel | 5,678 | 7,890 | 120.30 | 27.0 | 24.2 |

---

### 3️⃣ ルートカテゴリ別

ルートカテゴリ（最上位カテゴリ）での集計。

```sql
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(primary_root_category.name_jp, 'その他') AS category_name,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount
    
FROM `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY gmv_month, gmv_month_jp, category_name
    
ORDER BY gmv_month, gmv DESC;
```

---

### 4️⃣ アパレルカテゴリ別

アパレル商品専用のカテゴリ集計。

```sql
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(primary_apparel_category.name_jp, 'その他') AS category_name,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount
    
FROM `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    AND item_type = 'apparel'  -- アパレル商品のみ
    
GROUP BY gmv_month, gmv_month_jp, category_name
    
ORDER BY gmv_month, gmv DESC;
```

---

### 5️⃣ 部門別

部門（department）別の集計。

```sql
SELECT
    gmv_target_datetime.month_jst AS gmv_month,
    FORMAT_DATE('%Y年%m月', gmv_target_datetime.month_jst) AS gmv_month_jp,
    COALESCE(department_name, 'その他') AS department,
    
    COUNT(DISTINCT buyer.user_id) AS buy_uu,
    COUNT(DISTINCT payment_id) AS payment_count,
    SUM(payment_amount) AS gmv,
    ROUND(SUM(payment_amount) / 1000000, 2) AS gmv_million_jpy,
    ROUND(AVG(payment_amount), 0) AS avg_payment_amount
    
FROM `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY gmv_month, gmv_month_jp, department
    
ORDER BY gmv_month, gmv DESC;
```

---

### 6️⃣ 月次サマリー（カテゴリなし・全体）

カテゴリ別ではなく、月次の全体サマリー。前月比も含む。

```sql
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
    
FROM `dwh_jp.order_payments`
    
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
    AND payment_amount > 0
    AND buyer.user_id IS NOT NULL
    
GROUP BY gmv_month, gmv_month_jp
    
ORDER BY gmv_month;
```

**出力例:**
| gmv_month | total_buy_uu | total_payment_count | total_gmv_million_jpy | gmv_mom_pct | buy_uu_mom_pct |
|-----------|--------------|---------------------|----------------------|-------------|----------------|
| 2024-10-01 | 25,000 | 40,000 | 600.00 | - | - |
| 2024-11-01 | 27,500 | 44,000 | 660.00 | 10.00 | 10.00 |

---

## 🔍 カテゴリ確認用クエリ

### カテゴリマスタ一覧の取得

実際にどんなカテゴリが存在するか確認したい場合：

```sql
-- ルートカテゴリの一覧
SELECT DISTINCT
    primary_root_category.id,
    primary_root_category.name_en,
    primary_root_category.name_jp,
    COUNT(*) as count
FROM `dwh_jp.order_payments`
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
GROUP BY 1, 2, 3
ORDER BY count DESC;

-- アイテムタイプの一覧
SELECT DISTINCT
    item_type,
    COUNT(*) as count
FROM `dwh_jp.order_payments`
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
GROUP BY 1
ORDER BY count DESC;

-- 部門の一覧
SELECT DISTINCT
    department_name,
    COUNT(*) as count
FROM `dwh_jp.order_payments`
WHERE
    gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
    AND payment_status.id IN (4, 5, 6)
GROUP BY 1
ORDER BY count DESC;
```

---

## 📌 重要なフィルタ条件

### payment_status（決済ステータス）

```sql
payment_status.id IN (4, 5, 6)
```

- **4**: 完了（completed）
- **5**: 配送済み（shipped）
- **6**: 受取済み（delivered）

これにより、確定した取引のみを集計対象としています。

### gmv_target_datetime

```sql
gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-30'
```

GMV計上日時（日本時間）の月次フィールドを使用。

### その他のフィルタ

```sql
payment_amount > 0          -- 金額が正の値
buyer.user_id IS NOT NULL   -- 購入者IDが存在
```

---

## 💡 使い方のヒント

### 1. 期間を変更したい場合

```sql
WHERE gmv_target_datetime.month_jst BETWEEN '2025-01-01' AND '2025-12-31'
```

### 2. 特定のカテゴリに絞りたい場合

```sql
-- スニーカーのみ
WHERE item_type = 'sneaker'

-- 特定のブランドのみ
WHERE primary_brand_name.jp = 'Nike'
```

### 3. 初回購入のみに絞りたい場合

```sql
WHERE is_first_purchase = TRUE
```

### 4. Y2S取引のみに絞りたい場合

```sql
WHERE is_y2s = TRUE
```

### 5. 週次で集計したい場合

```sql
-- month_jst を week_jst に変更
gmv_target_datetime.week_jst AS gmv_week,
```

### 6. 日次で集計したい場合

```sql
-- month_jst を date_jst に変更
gmv_target_datetime.date_jst AS gmv_date,
```

---

## 📊 推奨クエリ

**最も実用的な組み合わせ:**

👉 **アイテムタイプ別 + 構成比付き**（クエリ2）

理由:
- シンプルで理解しやすい
- 月ごとの構成比が一目でわかる
- ほとんどのレポーティングニーズに対応

---

## 🎯 活用例

### Excel / スプレッドシートでピボット分析

1. クエリ結果をCSVでエクスポート
2. Excelで開く
3. ピボットテーブルで自由に集計

### Looker Studio / Tableau でダッシュボード化

1. BigQueryに接続
2. クエリをビューとして保存
3. 可視化ツールでグラフ作成

### Pythonで自動レポート生成

```python
from google.cloud import bigquery
import pandas as pd

client = bigquery.Client()

query = """
SELECT ... (上記のクエリを貼り付け)
"""

df = client.query(query).to_dataframe()
print(df)
```

---

## 📝 補足

### gmv_target_datetime vs payment_paid

- **gmv_target_datetime**: GMV計上日時（推奨）
- **payment_paid**: 決済完了日時

通常は`gmv_target_datetime`を使用することをお勧めします。

### NULL値の扱い

`COALESCE()`関数でNULLを「その他」に変換しています。

```sql
COALESCE(item_type, 'その他') AS item_type
```

これにより、カテゴリ未分類のデータも集計対象に含まれます。

---

## 🚀 実行方法

### BigQuery コンソール

1. [BigQuery Console](https://console.cloud.google.com/bigquery)を開く
2. クエリエディタに上記のSQLをコピー
3. 「実行」をクリック
4. 結果をCSV / JSON でエクスポート

### bqコマンドライン

```bash
bq query --use_legacy_sql=false --format=csv \
'SELECT ... (クエリ)' > output.csv
```

---

作成日: 2025-10-06  
更新日: 2025-10-06


