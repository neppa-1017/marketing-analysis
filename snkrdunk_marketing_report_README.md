# スニダン マーケティングKPI経営報告書

2025年1月〜10月のマーケティングコストとKPI（Buy UU / Payment Count / GMV）の推移を可視化し、経営報告用のフォーマットで出力するツールです。

## 📊 概要

本ツールは以下の分析を提供します：

### 分析対象データ
- **KPI指標**
  - Buy UU（購入ユーザー数）：新規/既存別
  - Payment Count（決済件数）：新規/既存別
  - GMV（流通総額）：新規/既存別
  
- **マーケティングコスト**
  - デジタル広告費用（Google Ads、Meta Ads等）
  - クーポン値引きコスト

### マーケティング効率指標
- **CAC** (Customer Acquisition Cost): 新規顧客獲得コスト
- **ROAS** (Return On Ad Spend): 広告費回収率
- **ROI**: 投資対効果
- **マーケティングコスト率**: GMVに対するマーケティングコストの比率
- **CPO** (Cost Per Order): 1注文あたりのコスト

## 🗂️ ファイル構成

```
snkrdunk_marketing_kpi_query.sql          # BigQueryクエリ（KPI取得用）
snkrdunk_marketing_report.py              # メイン分析スクリプト
digital_ad_cost_template.csv              # デジタル広告費用テンプレート
snkrdunk_marketing_report_README.md       # 本ドキュメント
```

## 🚀 使い方

### 1. データ準備

#### 1-1. KPIデータ（BigQueryから取得）

`snkrdunk_marketing_kpi_query.sql` を BigQuery で実行してKPIデータを取得します。

```sql
-- 期間: 2025年1月1日〜10月31日
-- 出力: Buy UU, Payment Count, GMV, クーポン値引きコスト
```

このクエリは以下を集計します：
- 月次のBuy UU（新規/既存別）
- 月次のPayment Count（新規/既存別）
- 月次のGMV（新規/既存別）
- クーポン値引きコスト（自動計算）

#### 1-2. デジタル広告費用データ（CSVで準備）

`digital_ad_cost_template.csv` を参考に、実際の広告費用データを準備します。

**CSVフォーマット:**
```csv
month,digital_ad_cost_million
2025-01-01,15.5
2025-02-01,16.2
...
```

- `month`: 月の開始日（YYYY-MM-DD形式）
- `digital_ad_cost_million`: デジタル広告費用（百万円単位）

**データ取得元の例:**
- Google Ads管理画面からエクスポート
- Meta Ads Manager からエクスポート
- 社内の広告費用管理スプレッドシート

### 2. 実行方法

#### 方法A: サンプルデータで試す（推奨：初回）

```bash
cd /Users/atsuhiro.ishida/Desktop/cursor\ data/
python snkrdunk_marketing_report.py
```

サンプルデータが自動生成され、レポートが作成されます。

#### 方法B: 実データで分析（本番）

1. BigQueryから実データを取得する設定に変更

```python
# snkrdunk_marketing_report.py の main() 関数を編集

results = analyzer.run_analysis(
    use_bigquery=True,                              # ← Trueに変更
    ad_cost_csv='digital_ad_cost_2025.csv',        # ← 実際のCSVパスを指定
    start_date='2025-01-01',
    end_date='2025-10-31'
)
```

2. 実行

```bash
python snkrdunk_marketing_report.py
```

### 3. 出力ファイル

実行が完了すると、以下のファイルが生成されます：

#### 📈 `snkrdunk_marketing_executive_report.png`
経営報告用のビジュアルダッシュボード（9つのグラフ + サマリーテーブル）

**グラフ内容:**
1. 月次GMV推移
2. マーケティングコスト内訳（広告 vs クーポン）
3. Buy UU推移
4. Payment Count推移
5. 新規比率推移（Buy UU & GMV）
6. CAC（新規顧客獲得コスト）推移
7. ROAS（広告費回収率）推移
8. マーケティングコスト率（対GMV比）
9. 直近3ヶ月サマリーテーブル

#### 📊 `snkrdunk_marketing_report.xlsx`
詳細データを含むExcelファイル

**シート内容:**
- 月次サマリー: 全KPIとマーケティング効率指標

**カラム:**
- 月
- GMV（百万円）、GMV新規、GMV既存
- Buy UU（人）、Buy UU新規、Buy UU既存
- Payment Count（件）、Payment Count新規、Payment Count既存
- 平均単価（円）
- デジタル広告費用（百万円）
- クーポン値引き（百万円）
- 総マーケティングコスト（百万円）
- CAC（円）
- ROAS（倍）
- ROI（%）
- マーケティングコスト率（%）
- CPO（円）

#### 📝 コンソール出力
エグゼクティブサマリーがターミナルに表示されます：
- 全期間の集計サマリー
- 直近3ヶ月のトレンド
- マーケティング効率指標の概要

## 📐 指標の定義

### CAC (Customer Acquisition Cost)
```
CAC = 総マーケティングコスト / 新規Buy UU
```
新規顧客を1人獲得するのにかかったコスト

### ROAS (Return On Ad Spend)
```
ROAS = GMV / 総マーケティングコスト
```
マーケティングコスト1円あたりに対して何円のGMVが生まれたか

### ROI (Return On Investment)
```
ROI = (ROAS - 1) × 100%
```
投資に対する純利益の割合

### マーケティングコスト率
```
マーケティングコスト率 = (総マーケティングコスト / GMV) × 100%
```
GMVに対するマーケティングコストの比率

### CPO (Cost Per Order)
```
CPO = 総マーケティングコスト / Payment Count
```
1注文を獲得するのにかかったコスト

## 🔧 カスタマイズ

### 期間を変更する

```python
results = analyzer.run_analysis(
    use_bigquery=True,
    ad_cost_csv='digital_ad_cost.csv',
    start_date='2025-01-01',    # ← 開始日を変更
    end_date='2025-12-31'       # ← 終了日を変更
)
```

### SQLクエリのカスタマイズ

`snkrdunk_marketing_kpi_query.sql` を編集して、以下を追加できます：
- 商品カテゴリ別の集計
- ブランド別の集計
- デバイス別の集計
- 地域別の集計

### グラフのカスタマイズ

`snkrdunk_marketing_report.py` の `create_executive_report_visualization()` メソッドを編集：
- グラフの種類変更
- カラースキーム変更
- 追加のKPI表示

## 📋 必要な環境

### Python パッケージ
```bash
pip install pandas numpy matplotlib seaborn google-cloud-bigquery openpyxl
```

または `requirements.txt` を使用：
```bash
pip install -r requirements.txt
```

### BigQuery アクセス
- Google Cloud Project へのアクセス権限
- `dwh_jp.order_payments` テーブルへの読み取り権限
- 認証情報の設定（`GOOGLE_APPLICATION_CREDENTIALS`環境変数）

## 💡 使用例

### ケース1: 毎月の定期レポート作成

```bash
# 1. BigQueryから最新データを取得（SQLを実行）
# 2. 広告費用CSVを更新
# 3. スクリプト実行
python snkrdunk_marketing_report.py

# 4. 出力ファイルを経営陣に共有
# - snkrdunk_marketing_executive_report.png → 経営会議資料
# - snkrdunk_marketing_report.xlsx → 詳細分析用
```

### ケース2: 特定期間の分析

```python
# 例: Q1（1-3月）のみを分析
analyzer = SNKRDUNKMarketingReportAnalyzer()
results = analyzer.run_analysis(
    use_bigquery=True,
    ad_cost_csv='digital_ad_cost_q1.csv',
    start_date='2025-01-01',
    end_date='2025-03-31'
)
```

### ケース3: クイックレビュー（サンプルデータ）

```python
# 設定ファイルの編集なしで実行
python snkrdunk_marketing_report.py
```

## 🎯 活用シーン

### 経営会議
- PNGファイルをプレゼン資料に挿入
- 直近3ヶ月のトレンドと成長率を報告
- ROAS・CAC等の効率指標で意思決定をサポート

### マーケティング戦略会議
- Excelファイルで詳細分析
- チャネル別の投資効率を比較
- 予算配分の最適化を検討

### 月次レビュー
- コンソール出力のサマリーで月次変化を確認
- 前月比成長率で進捗をモニタリング
- KPI達成状況の把握

## ⚠️ 注意事項

1. **データの正確性**
   - BigQueryのデータが最新であることを確認
   - 広告費用CSVの金額単位（百万円）に注意

2. **期間の整合性**
   - KPIデータと広告費用データの期間を一致させる
   - 月初（1日）の日付で統一

3. **指標の解釈**
   - ROASは1.0以上が損益分岐点
   - CACは業界平均や過去データと比較して評価
   - 新規比率の低下は必ずしも悪い指標ではない（リテンション成功の証）

## 🆘 トラブルシューティング

### エラー: BigQueryデータ取得失敗
```
解決策:
1. Google Cloud認証を確認
2. プロジェクトIDとテーブル名を確認
3. ネットワーク接続を確認
```

### エラー: グラフが表示されない
```
解決策:
1. matplotlib, seabornのインストールを確認
2. 日本語フォントの設定を確認（Mac: Hiragino Sans等）
```

### データが期待と異なる
```
解決策:
1. SQLクエリの期間フィルタを確認
2. payment_statusの条件（4,5,6）が適切か確認
3. サンプルデータで動作確認
```

## 📞 お問い合わせ

ご不明点やカスタマイズのご相談は、データ分析チームまでお問い合わせください。

---

**作成日**: 2025年10月10日  
**バージョン**: 1.0  
**作成者**: Data Analytics Team

