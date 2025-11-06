# スニダン マーケティング経営報告 - クイックスタートガイド

## 📋 概要

2025年1月〜10月のスニダンのマーケティングコストとKPI（Buy UU / Payment Count / GMV）を可視化する経営報告書を作成します。

## ✅ 生成されるファイル

1. **snkrdunk_marketing_executive_report.png** - 経営会議用ビジュアルダッシュボード
2. **snkrdunk_marketing_report.xlsx** - 詳細データExcelファイル
3. **コンソール出力** - エグゼクティブサマリー（直近3ヶ月のトレンド等）

## 🚀 3ステップで実行

### ステップ1: デジタル広告費用CSVを準備

`digital_ad_cost_template.csv` をコピーして、実際の広告費用を入力します。

```csv
month,digital_ad_cost_million
2025-01-01,15.5
2025-02-01,16.2
2025-03-01,14.8
...
```

**注意**: `digital_ad_cost_million` は百万円単位です。

### ステップ2: BigQuery設定（初回のみ）

BigQueryから実データを取得する場合、以下を確認してください：

- Google Cloud認証情報の設定
- `dwh_jp.order_payments` テーブルへのアクセス権限

### ステップ3: スクリプト実行

#### サンプルデータで試す（推奨：初回）

```bash
cd "/Users/atsuhiro.ishida/Desktop/cursor data"
python3 snkrdunk_marketing_report.py
```

#### 実データで実行（本番）

`snkrdunk_marketing_report.py` の最後の部分を編集：

```python
results = analyzer.run_analysis(
    use_bigquery=True,                           # ← 変更
    ad_cost_csv='digital_ad_cost_2025.csv',     # ← 実際のファイル名
    start_date='2025-01-01',
    end_date='2025-10-31'
)
```

実行：

```bash
python3 snkrdunk_marketing_report.py
```

## 📊 出力内容

### PNG画像（経営報告用）

9つのグラフを含むダッシュボード：
- 月次GMV推移
- マーケティングコスト内訳（広告 vs クーポン）
- Buy UU推移
- Payment Count推移
- 新規比率推移
- CAC（新規顧客獲得コスト）推移
- ROAS（広告費回収率）推移
- マーケティングコスト率推移
- 直近3ヶ月サマリーテーブル

### Excelファイル（詳細分析用）

全19カラムのデータ：
- 月
- GMV（総額/新規/既存）
- Buy UU（総数/新規/既存）
- Payment Count（総数/新規/既存）
- 平均単価
- デジタル広告費用
- クーポン値引き
- 総マーケティングコスト
- CAC、ROAS、ROI、マーケティングコスト率、CPO

### コンソール出力

```
====================================================================================================
スニダン マーケティング KPI 経営サマリー | 2025年1月〜10月
====================================================================================================

【全期間サマリー（2025年1月〜10月）】
  期間: 2025年01月 〜 2025年10月

  ■ ビジネスKPI
    - 総GMV: 5,884.1百万円
    - 総Buy UU: 344,685人（新規: 86,345人）
    - 総Payment Count: 396,383件
    - 平均単価: 14,837円

  ■ マーケティングコスト
    - 総マーケティングコスト: 372.0百万円
      ├ デジタル広告: 147.2百万円 (39.6%)
      └ クーポン値引き: 224.8百万円 (60.4%)

  ■ マーケティング効率指標
    - CAC（新規顧客獲得コスト）: 4,308円
    - ROAS（広告費回収率）: 15.82x
    - マーケティングコスト率: 6.3%（対GMV比）
...
```

## 🎯 主要指標の見方

### ROAS（広告費回収率）
- **15.82x** = マーケティングコスト1円に対して15.82円のGMVを獲得
- **目安**: 1.0x以上で損益分岐点、高いほど効率的

### CAC（新規顧客獲得コスト）
- **4,308円** = 新規顧客1人を獲得するのにかかったコスト
- **目安**: 顧客のLTV（生涯価値）と比較して評価

### マーケティングコスト率
- **6.3%** = GMVに対するマーケティングコストの比率
- **目安**: 業界平均や目標値と比較

## 🔧 月次レポート運用

### 毎月の定例作業（推奨）

1. **月初（翌月5日頃）**
   - BigQueryで最新データ確認
   - 広告費用CSVを更新

2. **レポート生成**
   ```bash
   python3 snkrdunk_marketing_report.py
   ```

3. **配布**
   - PNG画像 → 経営会議資料に添付
   - Excel → Slack/メールで共有（詳細分析用）
   - サマリー → 月次報告メールに転記

## 📁 関連ファイル

- `snkrdunk_marketing_report_README.md` - 詳細マニュアル
- `snkrdunk_marketing_kpi_query.sql` - BigQueryクエリ
- `requirements.txt` - 必要なPythonパッケージ

## ❓ トラブルシューティング

### エラー: "No module named 'openpyxl'"

```bash
pip3 install openpyxl
```

### エラー: BigQueryデータ取得失敗

- Google Cloud認証を確認
- 環境変数 `GOOGLE_APPLICATION_CREDENTIALS` の設定確認

### グラフの日本語が文字化け

- macOS: Hiragino Sansフォントが利用可能か確認
- 必要に応じてスクリプトのフォント設定を調整

## 📞 お問い合わせ

ご不明点やカスタマイズのご相談は、データ分析チームまでお問い合わせください。

---

**最終更新**: 2025年10月10日

