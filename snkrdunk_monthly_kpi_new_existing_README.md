# スニダン 月次KPI集計（新規/既存別） - 実行ガイド

## 📊 概要

スニダンの月次KPI（Buy UU / Payment Count / GMV）を新規ユーザーと既存ユーザーに分けて集計するクエリです。

**対象期間**: 2025年1月〜2025年10月  
**データソース**: `dwh_jp.order_payments`

---

## 🎯 出力指標

### 新規ユーザー指標
- **buy_uu_new**: 新規購入ユニークユーザー数
- **payment_count_new**: 新規購入決済件数
- **gmv_new**: 新規GMV（円）
- **gmv_new_million_jpy**: 新規GMV（百万円）
- **avg_price_new**: 新規平均購入単価

### 既存ユーザー指標
- **buy_uu_existing**: 既存購入ユニークユーザー数
- **payment_count_existing**: 既存購入決済件数
- **gmv_existing**: 既存GMV（円）
- **gmv_existing_million_jpy**: 既存GMV（百万円）
- **avg_price_existing**: 既存平均購入単価

### 合計指標
- **buy_uu_total**: 合計購入ユニークユーザー数
- **payment_count_total**: 合計決済件数
- **gmv_total**: 合計GMV（円）
- **gmv_total_million_jpy**: 合計GMV（百万円）
- **avg_price_total**: 全体平均購入単価

### 構成比
- **new_uu_pct**: 新規ユーザー比率（%）
- **new_payment_pct**: 新規決済比率（%）
- **new_gmv_pct**: 新規GMV比率（%）
- **existing_uu_pct**: 既存ユーザー比率（%）
- **existing_payment_pct**: 既存決済比率（%）
- **existing_gmv_pct**: 既存GMV比率（%）

---

## 🚀 実行方法

### BigQueryコンソールで実行
1. BigQueryコンソールを開く
2. `snkrdunk_monthly_kpi_new_existing.sql` の内容をコピー
3. クエリエディタに貼り付け
4. 「実行」をクリック

### bqコマンドで実行
```bash
bq query --use_legacy_sql=false < snkrdunk_monthly_kpi_new_existing.sql
```

### CSVでダウンロード
```bash
bq query --use_legacy_sql=false --format=csv < snkrdunk_monthly_kpi_new_existing.sql > snkrdunk_monthly_kpi_2025.csv
```

---

## 📈 出力例

| target_month | target_month_jp | buy_uu_new | buy_uu_existing | buy_uu_total | gmv_new_million_jpy | gmv_existing_million_jpy | gmv_total_million_jpy | new_gmv_pct | existing_gmv_pct |
|--------------|-----------------|------------|-----------------|--------------|---------------------|--------------------------|----------------------|-------------|------------------|
| 2025-01-01   | 2025年01月      | 12,450     | 28,350          | 40,800       | 245.8               | 612.3                    | 858.1                | 28.6        | 71.4             |
| 2025-02-01   | 2025年02月      | 11,890     | 29,120          | 41,010       | 238.2               | 625.7                    | 863.9                | 27.6        | 72.4             |
| 2025-03-01   | 2025年03月      | 13,230     | 30,540          | 43,770       | 268.5               | 658.9                    | 927.4                | 29.0        | 71.0             |

---

## 📊 可視化イメージ

### 1. 新規 vs 既存 GMV推移（積み上げ棒グラフ）
```
  1000M │     [既存]
   800M │     [既存]     [既存]     [既存]
   600M │     [既存]     [既存]     [既存]
   400M │     [既存]     [既存]     [既存]
   200M │     [新規]     [新規]     [新規]
      0 └──────────────────────────────────
           1月        2月        3月
```

### 2. 新規比率トレンド（折れ線グラフ）
- 新規UU比率
- 新規GMV比率
- 新規決済比率

### 3. 平均購入単価比較（棒グラフ）
- 新規 vs 既存の単価差
- 月次トレンド

---

## 🔧 カスタマイズ

### 期間の変更
```sql
-- 2024年10月〜2025年9月に変更する場合
WHERE gmv_target_datetime.month_jst BETWEEN '2024-10-01' AND '2025-09-01'
```

### 前月比・前年同月比の追加
クエリ内のコメントアウトされた部分を使用：
```sql
-- 参考: 前月比・前年同月比の計算
-- のセクションを実行
```

### カテゴリ別の集計
```sql
-- SELECTに追加
primary_root_category.name_jp AS category_name,

-- GROUP BYに追加
, primary_root_category.name_jp
```

---

## 💡 活用シーン

### マーケティング分析
- 新規獲得施策の効果測定
- 既存リテンション状況の把握
- 新規/既存バランスの最適化

### 経営レポート
- 月次業績報告
- 成長ドライバーの特定
- KPI進捗管理

### 施策立案
- 新規獲得予算配分
- 既存向けクーポン施策
- LTV最大化戦略

---

## ⚠️ 注意事項

### データの定義
- **新規**: `is_first_purchase = TRUE`（初回購入）
- **既存**: `is_first_purchase = FALSE`（2回目以降の購入）

### 除外条件
- 決済ステータスが「完了・配送済み・受取済み」のみ
- 決済金額が0円以下のものは除外
- ユーザーIDがNULLのものは除外

### パフォーマンス
- 10ヶ月分のクエリ実行時間: 約30秒〜1分
- データ量に応じて変動

---

## 🔍 トラブルシューティング

### エラー: テーブルが見つからない
```
✓ プロジェクトIDが正しいか確認
✓ dwh_jp.order_payments テーブルへのアクセス権限があるか確認
```

### エラー: タイムアウト
```
✓ 期間を短くして実行（例: 3ヶ月ずつ）
✓ 不要なカラムを削除
```

### 値が0になる
```
✓ 期間指定が正しいか確認
✓ payment_status.id のフィルタ条件を確認
```

---

## 📁 関連ファイル

- `snkrdunk_monthly_kpi_new_existing.sql`: 本クエリ
- `snkrdunk_daily_kpi_query.sql`: 日次版クエリ
- `snkrdunk_9segs_segmentation.sql`: セグメント分析

---

## 📞 サポート

質問や問題がある場合は、以下を確認してください：
1. クエリの実行ログ
2. エラーメッセージの全文
3. 実行環境（BigQueryコンソール / bqコマンド）

