# スニダンユーザー 9segs分析 - 実行ガイド

## 🎯 クイックスタート

### Step 1: セグメンテーション実行
```bash
# BigQueryで実行
bq query --use_legacy_sql=false < snkrdunk_9segs_segmentation.sql > 9segs_segment_summary.csv
```

### Step 2: ブランド選好分析
```bash
# BigQueryで実行
bq query --use_legacy_sql=false < snkrdunk_9segs_brand_analysis.sql > 9segs_brand_preference.csv
```

### Step 3: 可視化
```bash
# Pythonで実行
python3 snkrdunk_9segs_visualization.py
```

---

## 📁 ファイル構成

```
snkrdunk_9segs_analysis_design.md       # 分析設計書（詳細）
snkrdunk_9segs_segmentation.sql         # セグメンテーションクエリ
snkrdunk_9segs_brand_analysis.sql       # ブランド分析クエリ
snkrdunk_9segs_visualization.py         # 可視化スクリプト
snkrdunk_9segs_README.md                # このファイル
```

---

## 🔍 9セグメント定義

| セグメント | 頻度 | 金額 | 説明 |
|-----------|------|------|------|
| **VIP** | High (月1回以上) | High (5万円以上) | 最重要顧客 |
| **Premium Frequent** | High | Premium (2-5万円) | ヘビーユーザー |
| **Volume Buyer** | High | Standard (2万円未満) | 頻繁購入層 |
| **High Value** | Medium (3ヶ月1回) | High | 高単価ユーザー |
| **Core** | Medium | Premium | コア顧客層 |
| **Standard** | Medium | Standard | 標準顧客 |
| **Potential VIP** | Low (3ヶ月1回未満) | High | 育成対象 |
| **Occasional** | Low | Premium | 低頻度購入 |
| **Light User** | Low | Standard | ライトユーザー |

---

## 📊 出力データ

### 1. セグメントサマリー
- ユーザー数・構成比
- GMVシェア
- 平均購入単価・頻度

### 2. ブランド選好
- セグメント別Top20ブランド
- GMVシェア
- 購入UU

### 3. 可視化
- セグメントマトリクス
- セグメント概要ダッシュボード
- ブランドランキング

---

## 💡 活用シーン

### マーケティング
- セグメント別のキャンペーン設計
- パーソナライゼーション施策

### 商品戦略
- ブランド仕入れ戦略
- 在庫配分の最適化

### CRM
- ターゲティング精度向上
- リテンション施策

---

## ⚙️ カスタマイズ

### 閾値の変更
`snkrdunk_9segs_segmentation.sql` の以下を編集：

```sql
-- 頻度セグメント
WHEN frequency >= 12 THEN 'High'    -- 月1回以上
WHEN frequency >= 4 THEN 'Medium'   -- 3ヶ月に1回

-- 金額セグメント
WHEN avg_monetary >= 50000 THEN 'High'      -- 5万円以上
WHEN avg_monetary >= 20000 THEN 'Premium'   -- 2-5万円
```

### 期間の変更
```sql
WHERE gmv_target_datetime.date_jst >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
-- ↓ 例: 6ヶ月に変更
WHERE gmv_target_datetime.date_jst >= DATE_SUB(CURRENT_DATE(), INTERVAL 6 MONTH)
```

---

## 🚨 トラブルシューティング

### エラー: テーブルが見つからない
```
確認事項:
- プロジェクトID・データセット名
- テーブル名: dwh_jp.order_payments
```

### エラー: Pythonライブラリがない
```bash
pip install pandas matplotlib seaborn numpy
```

### エラー: CSVファイルが見つからない
```
BigQueryの実行結果を以下のファイル名で保存:
- 9segs_segment_summary.csv
- 9segs_brand_preference.csv
```

---

## 📞 サポート

詳細な分析設計は `snkrdunk_9segs_analysis_design.md` を参照してください。


