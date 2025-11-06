# スニダン Daily KPI集計クエリ

## 📊 集計指標

### 1. Buy UU (購入ユニークユーザー数)
- **新規**: `is_first_purchase = TRUE` のユーザー
- **既存**: `is_first_purchase = FALSE` のユーザー

### 2. List UU (出品ユニークユーザー数)
- **新規**: その日が初回出品日のセラー
- **既存**: 過去に出品経験があるセラー

### 3. Payment Count (決済件数)
- **新規**: 初回購入ユーザーの決済
- **既存**: リピートユーザーの決済

### 4. GMV (流通総額)
- **新規**: 初回購入ユーザーによるGMV
- **既存**: リピートユーザーによるGMV

## 🗓️ 集計期間
- **2025年6月1日 〜 2025年9月30日**
- 日次で集計

## 📝 使用方法

### 基本クエリ
```sql
-- snkrdunk_daily_kpi_query.sql を実行
```

### 出力カラム

| カラム名 | 説明 |
|---------|------|
| `date` | 集計日 (YYYY-MM-DD) |
| `buy_uu_new` | 新規購入UU |
| `buy_uu_existing` | 既存購入UU |
| `buy_uu_total` | 購入UU合計 |
| `list_uu_new` | 新規出品UU |
| `list_uu_existing` | 既存出品UU |
| `list_uu_total` | 出品UU合計 |
| `payment_count_new` | 新規決済件数 |
| `payment_count_existing` | 既存決済件数 |
| `payment_count_total` | 決済件数合計 |
| `gmv_new` | 新規GMV (円) |
| `gmv_existing` | 既存GMV (円) |
| `gmv_total` | GMV合計 (円) |

## 🔍 クエリの仕組み

### Step 1: seller_first_listing CTE
- 各出品者の初回出品日を特定
- `listing_at.date_jst` の最小値を取得

### Step 2: daily_payments CTE
- `gmv_target_datetime.date_jst` で日次に集計
- 新規/既存を判定するフラグを追加
  - `is_first_purchase`: 購入者の新規/既存
  - `is_first_listing`: 出品者の新規/既存

### Step 3: 最終集計
- 日付ごとにグループ化
- 新規/既存/合計を計算

## ⚠️ 注意事項

1. **GMV計上基準**
   - `gmv_target_datetime.date_jst` を使用
   - `payment_amount > 0` のデータのみ集計

2. **NULL値の扱い**
   - `payment_amount IS NOT NULL` で除外
   - `seller.user_id IS NOT NULL` で除外

3. **初回出品の定義**
   - `listing_at.date_jst` が最小の日を初回出品日とする
   - 過去のデータも含めて判定

## 📈 応用例

### 月次集計に変更する場合
```sql
SELECT
  FORMAT_DATE('%Y-%m', date) AS month,
  SUM(buy_uu_new) AS buy_uu_new,
  SUM(buy_uu_existing) AS buy_uu_existing,
  -- ... 他の指標も同様
FROM (
  -- 元のクエリ
) AS daily_data
GROUP BY month
ORDER BY month;
```

### 週次集計に変更する場合
```sql
SELECT
  DATE_TRUNC(date, WEEK(MONDAY)) AS week_start,
  SUM(buy_uu_new) AS buy_uu_new,
  -- ... 他の指標も同様
FROM (
  -- 元のクエリ
) AS daily_data
GROUP BY week_start
ORDER BY week_start;
```

### 新規率を計算する場合
```sql
SELECT
  date,
  buy_uu_new,
  buy_uu_total,
  SAFE_DIVIDE(buy_uu_new, buy_uu_total) * 100 AS buy_uu_new_rate,
  gmv_new,
  gmv_total,
  SAFE_DIVIDE(gmv_new, gmv_total) * 100 AS gmv_new_rate
FROM (
  -- 元のクエリ
) AS kpi_data
ORDER BY date;
```

## 🔧 カスタマイズ

### 期間を変更
```sql
WHERE gmv_target_datetime.date_jst BETWEEN '2025-01-01' AND '2025-12-31'
```

### 特定カテゴリのみ集計
```sql
WHERE gmv_target_datetime.date_jst BETWEEN '2025-06-01' AND '2025-09-30'
  AND primary_root_category.name_jp = 'スニーカー'
```

### Y2S/WASABI を除外
```sql
WHERE gmv_target_datetime.date_jst BETWEEN '2025-06-01' AND '2025-09-30'
  AND is_y2s = FALSE
  AND is_wasabi = FALSE
```


