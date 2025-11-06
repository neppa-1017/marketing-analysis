#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
スニダン マーケティングコスト & KPI 経営報告書
2025年1月〜10月のマーケティング効率分析と可視化

【データソース】
- BigQuery: Buy UU, Payment Count, GMV, クーポン値引きコスト
- CSV: デジタル広告費用（別途準備）

【出力】
- 月次推移グラフ（KPI + マーケティングコスト）
- マーケティング効率指標（CAC, ROAS, ROI等）
- 経営サマリーテーブル
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['Hiragino Sans', 'Yu Gothic', 'Meiryo', 'DejaVu Sans']
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.unicode_minus'] = False

# グラフスタイル設定
sns.set_style("whitegrid")
sns.set_palette("husl")


class SNKRDUNKMarketingReportAnalyzer:
    """スニダン マーケティング経営報告分析クラス"""
    
    def __init__(self):
        """初期化"""
        self.df = None
        self.kpi_df = None
        self.ad_cost_df = None
        self.merged_df = None
        
    def load_kpi_data_from_bigquery(self, start_date='2025-01-01', end_date='2025-10-31'):
        """
        BigQueryからKPIデータを取得
        
        Parameters:
        -----------
        start_date : str
            開始日（YYYY-MM-DD形式）
        end_date : str
            終了日（YYYY-MM-DD形式）
        """
        try:
            from google.cloud import bigquery
            
            client = bigquery.Client()
            
            query = f"""
            WITH 
            monthly_kpi AS (
              SELECT
                gmv_target_datetime.month_jst AS month,
                
                -- Buy UU
                COUNT(DISTINCT buyer.user_id) AS buy_uu_total,
                COUNT(DISTINCT CASE WHEN is_first_purchase = TRUE THEN buyer.user_id END) AS buy_uu_new,
                COUNT(DISTINCT CASE WHEN is_first_purchase = FALSE THEN buyer.user_id END) AS buy_uu_existing,
                
                -- Payment Count
                COUNT(DISTINCT payment_id) AS payment_count_total,
                COUNT(DISTINCT CASE WHEN is_first_purchase = TRUE THEN payment_id END) AS payment_count_new,
                COUNT(DISTINCT CASE WHEN is_first_purchase = FALSE THEN payment_id END) AS payment_count_existing,
                
                -- GMV
                SUM(payment_amount) AS gmv_total,
                SUM(CASE WHEN is_first_purchase = TRUE THEN payment_amount END) AS gmv_new,
                SUM(CASE WHEN is_first_purchase = FALSE THEN payment_amount END) AS gmv_existing,
                
                -- クーポン値引きコスト
                SUM(COALESCE(coupon.amount, 0)) AS coupon_discount_cost,
                COUNT(DISTINCT CASE WHEN coupon.amount IS NOT NULL AND coupon.amount > 0 THEN payment_id END) AS coupon_used_count,
                
                -- 平均単価
                AVG(payment_amount) AS avg_payment_amount
                
              FROM `dwh_jp.order_payments`
              WHERE gmv_target_datetime.date_jst BETWEEN '{start_date}' AND '{end_date}'
                AND payment_status.id IN (4, 5, 6)
                AND payment_amount IS NOT NULL
                AND payment_amount > 0
              GROUP BY gmv_target_datetime.month_jst
            )
            
            SELECT
              month,
              buy_uu_total,
              buy_uu_new,
              buy_uu_existing,
              ROUND(buy_uu_new * 100.0 / NULLIF(buy_uu_total, 0), 1) AS buy_uu_new_ratio,
              payment_count_total,
              payment_count_new,
              payment_count_existing,
              ROUND(payment_count_new * 100.0 / NULLIF(payment_count_total, 0), 1) AS payment_count_new_ratio,
              ROUND(gmv_total / 1000000.0, 2) AS gmv_total_million,
              ROUND(gmv_new / 1000000.0, 2) AS gmv_new_million,
              ROUND(gmv_existing / 1000000.0, 2) AS gmv_existing_million,
              ROUND(gmv_new * 100.0 / NULLIF(gmv_total, 0), 1) AS gmv_new_ratio,
              ROUND(avg_payment_amount, 0) AS avg_payment_amount,
              ROUND(coupon_discount_cost / 1000000.0, 2) AS coupon_cost_million,
              coupon_used_count,
              ROUND(coupon_used_count * 100.0 / NULLIF(payment_count_total, 0), 1) AS coupon_usage_rate
            FROM monthly_kpi
            ORDER BY month
            """
            
            print(f"BigQueryからKPIデータを取得中... ({start_date} ~ {end_date})")
            self.kpi_df = client.query(query).to_dataframe()
            
            # 日付型に変換
            self.kpi_df['month'] = pd.to_datetime(self.kpi_df['month'])
            
            print(f"取得完了: {len(self.kpi_df)}ヶ月分のデータ")
            
            return self.kpi_df
            
        except ImportError:
            print("Error: google-cloud-bigquery がインストールされていません")
            print("pip install google-cloud-bigquery でインストールしてください")
            return None
        except Exception as e:
            print(f"BigQueryからのデータ取得エラー: {e}")
            return None
    
    def generate_sample_kpi_data(self):
        """サンプルKPIデータ生成（テスト用）"""
        print("サンプルKPIデータを生成中...")
        
        np.random.seed(42)
        
        # 2025年1月〜10月のデータ
        months = pd.date_range('2025-01-01', '2025-10-01', freq='MS')
        
        data = []
        for i, month in enumerate(months):
            # 成長トレンドを含むサンプルデータ
            base_buy_uu = 28000
            growth = 1 + (i * 0.025)  # 月2.5%成長
            seasonal = [1.0, 0.95, 0.98, 1.02, 1.05, 1.15, 1.18, 1.20, 1.22, 1.25][i]
            
            buy_uu_total = int(base_buy_uu * growth * seasonal)
            buy_uu_new = int(buy_uu_total * (0.30 - i * 0.01))  # 新規率は徐々に減少
            buy_uu_existing = buy_uu_total - buy_uu_new
            
            payment_count_total = int(buy_uu_total * 1.15)  # Buy UUの1.15倍
            payment_count_new = int(buy_uu_new * 1.08)
            payment_count_existing = payment_count_total - payment_count_new
            
            avg_price = 15000 + np.random.randint(-500, 500)
            gmv_total = payment_count_total * avg_price / 1_000_000  # 百万円単位
            gmv_new = payment_count_new * avg_price / 1_000_000
            gmv_existing = gmv_total - gmv_new
            
            # クーポンコスト（GMVの3-5%程度）
            coupon_cost = gmv_total * np.random.uniform(0.03, 0.05)
            coupon_used_count = int(payment_count_total * np.random.uniform(0.15, 0.25))
            
            data.append({
                'month': month,
                'buy_uu_total': buy_uu_total,
                'buy_uu_new': buy_uu_new,
                'buy_uu_existing': buy_uu_existing,
                'buy_uu_new_ratio': round(buy_uu_new * 100.0 / buy_uu_total, 1),
                'payment_count_total': payment_count_total,
                'payment_count_new': payment_count_new,
                'payment_count_existing': payment_count_existing,
                'payment_count_new_ratio': round(payment_count_new * 100.0 / payment_count_total, 1),
                'gmv_total_million': round(gmv_total, 2),
                'gmv_new_million': round(gmv_new, 2),
                'gmv_existing_million': round(gmv_existing, 2),
                'gmv_new_ratio': round(gmv_new * 100.0 / gmv_total, 1),
                'avg_payment_amount': avg_price,
                'coupon_cost_million': round(coupon_cost, 2),
                'coupon_used_count': coupon_used_count,
                'coupon_usage_rate': round(coupon_used_count * 100.0 / payment_count_total, 1)
            })
        
        self.kpi_df = pd.DataFrame(data)
        print(f"生成完了: {len(self.kpi_df)}ヶ月分のサンプルデータ")
        
        return self.kpi_df
    
    def load_digital_ad_cost(self, csv_path=None):
        """
        デジタル広告費用を読み込み
        
        Parameters:
        -----------
        csv_path : str
            CSVファイルパス（指定しない場合はサンプルデータ生成）
        """
        if csv_path and pd.io.common.file_exists(csv_path):
            print(f"デジタル広告費用データを読み込み中: {csv_path}")
            self.ad_cost_df = pd.read_csv(csv_path, parse_dates=['month'])
            print(f"読み込み完了: {len(self.ad_cost_df)}ヶ月分")
        else:
            print("デジタル広告費用のサンプルデータを生成中...")
            
            if self.kpi_df is None:
                print("Error: KPIデータが先に必要です")
                return None
            
            # サンプル広告費用生成（GMVの2-3%程度）
            ad_costs = []
            for _, row in self.kpi_df.iterrows():
                # GMVの2.5%前後を広告費として設定
                base_cost = row['gmv_total_million'] * 0.025
                cost = base_cost * np.random.uniform(0.9, 1.1)
                ad_costs.append({
                    'month': row['month'],
                    'digital_ad_cost_million': round(cost, 2)
                })
            
            self.ad_cost_df = pd.DataFrame(ad_costs)
            print(f"生成完了: {len(self.ad_cost_df)}ヶ月分")
        
        return self.ad_cost_df
    
    def merge_data(self):
        """KPIデータと広告費用データを統合"""
        if self.kpi_df is None:
            print("Error: KPIデータがありません")
            return None
        
        if self.ad_cost_df is None:
            print("Error: 広告費用データがありません")
            return None
        
        # データ統合
        self.merged_df = pd.merge(
            self.kpi_df,
            self.ad_cost_df,
            on='month',
            how='left'
        )
        
        # 広告費用が欠損している場合は0で埋める
        self.merged_df['digital_ad_cost_million'] = self.merged_df['digital_ad_cost_million'].fillna(0)
        
        # 総マーケティングコスト計算
        self.merged_df['total_marketing_cost_million'] = (
            self.merged_df['digital_ad_cost_million'] + 
            self.merged_df['coupon_cost_million']
        )
        
        # マーケティング効率指標を計算
        self._calculate_marketing_metrics()
        
        print(f"データ統合完了: {len(self.merged_df)}ヶ月分")
        
        return self.merged_df
    
    def _calculate_marketing_metrics(self):
        """マーケティング効率指標を計算"""
        df = self.merged_df
        
        # CAC (Customer Acquisition Cost) - 新規顧客獲得コスト
        df['cac'] = np.where(
            df['buy_uu_new'] > 0,
            (df['total_marketing_cost_million'] * 1_000_000) / df['buy_uu_new'],
            0
        )
        
        # ROAS (Return On Ad Spend) - 広告費回収率
        df['roas'] = np.where(
            df['total_marketing_cost_million'] > 0,
            df['gmv_total_million'] / df['total_marketing_cost_million'],
            0
        )
        
        # ROI (Return On Investment) - 投資対効果
        df['roi_percent'] = (df['roas'] - 1) * 100
        
        # マーケティングコスト率（対GMV比）
        df['marketing_cost_rate'] = np.where(
            df['gmv_total_million'] > 0,
            (df['total_marketing_cost_million'] / df['gmv_total_million']) * 100,
            0
        )
        
        # CPO (Cost Per Order) - 1注文あたりコスト
        df['cpo'] = np.where(
            df['payment_count_total'] > 0,
            (df['total_marketing_cost_million'] * 1_000_000) / df['payment_count_total'],
            0
        )
    
    def print_executive_summary(self):
        """エグゼクティブサマリーを出力"""
        if self.merged_df is None:
            print("Error: 統合データがありません")
            return
        
        df = self.merged_df
        
        print("\n" + "="*100)
        print("スニダン マーケティング KPI 経営サマリー | 2025年1月〜10月")
        print("="*100)
        
        # 全期間集計
        total_buy_uu = df['buy_uu_total'].sum()
        total_buy_uu_new = df['buy_uu_new'].sum()
        total_payment = df['payment_count_total'].sum()
        total_gmv = df['gmv_total_million'].sum()
        total_marketing_cost = df['total_marketing_cost_million'].sum()
        total_ad_cost = df['digital_ad_cost_million'].sum()
        total_coupon_cost = df['coupon_cost_million'].sum()
        
        avg_cac = total_marketing_cost * 1_000_000 / total_buy_uu_new if total_buy_uu_new > 0 else 0
        avg_roas = total_gmv / total_marketing_cost if total_marketing_cost > 0 else 0
        avg_marketing_rate = (total_marketing_cost / total_gmv) * 100 if total_gmv > 0 else 0
        
        print(f"\n【全期間サマリー（2025年1月〜10月）】")
        print(f"  期間: {df['month'].min().strftime('%Y年%m月')} 〜 {df['month'].max().strftime('%Y年%m月')}")
        print(f"\n  ■ ビジネスKPI")
        print(f"    - 総GMV: {total_gmv:,.1f}百万円")
        print(f"    - 総Buy UU: {total_buy_uu:,.0f}人（新規: {total_buy_uu_new:,.0f}人）")
        print(f"    - 総Payment Count: {total_payment:,.0f}件")
        print(f"    - 平均単価: {df['avg_payment_amount'].mean():,.0f}円")
        
        print(f"\n  ■ マーケティングコスト")
        print(f"    - 総マーケティングコスト: {total_marketing_cost:,.1f}百万円")
        print(f"      ├ デジタル広告: {total_ad_cost:,.1f}百万円 ({total_ad_cost/total_marketing_cost*100:.1f}%)")
        print(f"      └ クーポン値引き: {total_coupon_cost:,.1f}百万円 ({total_coupon_cost/total_marketing_cost*100:.1f}%)")
        
        print(f"\n  ■ マーケティング効率指標")
        print(f"    - CAC（新規顧客獲得コスト）: {avg_cac:,.0f}円")
        print(f"    - ROAS（広告費回収率）: {avg_roas:.2f}x")
        print(f"    - マーケティングコスト率: {avg_marketing_rate:.1f}%（対GMV比）")
        
        # 直近3ヶ月のトレンド
        recent_3m = df.tail(3)
        
        print(f"\n【直近3ヶ月のトレンド】")
        for _, row in recent_3m.iterrows():
            print(f"\n  {row['month'].strftime('%Y年%m月')}")
            print(f"    GMV: {row['gmv_total_million']:,.1f}M円 | "
                  f"Buy UU: {row['buy_uu_total']:,}人 | "
                  f"Payment: {row['payment_count_total']:,}件")
            print(f"    マーケティングコスト: {row['total_marketing_cost_million']:.1f}M円 "
                  f"(広告: {row['digital_ad_cost_million']:.1f}M | "
                  f"クーポン: {row['coupon_cost_million']:.1f}M)")
            print(f"    CAC: {row['cac']:,.0f}円 | ROAS: {row['roas']:.2f}x | "
                  f"コスト率: {row['marketing_cost_rate']:.1f}%")
        
        # 月次成長率
        if len(df) >= 2:
            latest = df.iloc[-1]
            previous = df.iloc[-2]
            
            gmv_growth = ((latest['gmv_total_million'] / previous['gmv_total_million']) - 1) * 100
            buy_uu_growth = ((latest['buy_uu_total'] / previous['buy_uu_total']) - 1) * 100
            
            print(f"\n【最新月の前月比成長率】")
            print(f"  GMV: {gmv_growth:+.1f}%")
            print(f"  Buy UU: {buy_uu_growth:+.1f}%")
        
        print("\n" + "="*100 + "\n")
    
    def create_executive_report_visualization(self):
        """経営報告用の可視化グラフを作成"""
        if self.merged_df is None:
            print("Error: 統合データがありません")
            return
        
        df = self.merged_df
        
        # フィギュアサイズを大きく設定
        fig = plt.figure(figsize=(20, 14))
        gs = fig.add_gridspec(4, 3, hspace=0.35, wspace=0.3)
        
        # カラーパレット
        color_gmv = '#2E86AB'
        color_buy_uu = '#A23B72'
        color_payment = '#F18F01'
        color_ad = '#E63946'
        color_coupon = '#F77F00'
        color_total_cost = '#C73E1D'
        
        # 1. GMV推移（左上、2列分）
        ax1 = fig.add_subplot(gs[0, :2])
        ax1.plot(df['month'], df['gmv_total_million'], 
                marker='o', linewidth=3, markersize=10, color=color_gmv, label='総GMV')
        ax1.fill_between(df['month'], df['gmv_total_million'], alpha=0.3, color=color_gmv)
        ax1.set_title('月次GMV推移', fontsize=16, fontweight='bold', pad=15)
        ax1.set_ylabel('GMV（百万円）', fontsize=13)
        ax1.legend(fontsize=11)
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # 数値ラベル
        for idx, row in df.iterrows():
            ax1.text(row['month'], row['gmv_total_million'] + 20, 
                    f"{row['gmv_total_million']:.0f}", 
                    ha='center', fontsize=9, fontweight='bold')
        
        # 2. マーケティングコスト内訳（右上）
        ax2 = fig.add_subplot(gs[0, 2])
        width = 20  # 棒の幅（日数）
        ax2.bar(df['month'], df['digital_ad_cost_million'], 
               width=width, label='デジタル広告', color=color_ad, alpha=0.8)
        ax2.bar(df['month'], df['coupon_cost_million'], 
               width=width, bottom=df['digital_ad_cost_million'],
               label='クーポン値引き', color=color_coupon, alpha=0.8)
        ax2.set_title('マーケティングコスト内訳', fontsize=16, fontweight='bold', pad=15)
        ax2.set_ylabel('コスト（百万円）', fontsize=13)
        ax2.legend(fontsize=10)
        ax2.grid(True, alpha=0.3, axis='y')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. Buy UU推移（左2段目）
        ax3 = fig.add_subplot(gs[1, 0])
        ax3.plot(df['month'], df['buy_uu_total'], 
                marker='s', linewidth=2.5, markersize=8, color=color_buy_uu, label='総Buy UU')
        ax3.fill_between(df['month'], df['buy_uu_total'], alpha=0.2, color=color_buy_uu)
        ax3.set_title('Buy UU推移', fontsize=14, fontweight='bold', pad=12)
        ax3.set_ylabel('Buy UU（人）', fontsize=12)
        ax3.legend(fontsize=10)
        ax3.grid(True, alpha=0.3)
        ax3.tick_params(axis='x', rotation=45)
        
        # 4. Payment Count推移（中2段目）
        ax4 = fig.add_subplot(gs[1, 1])
        ax4.plot(df['month'], df['payment_count_total'], 
                marker='^', linewidth=2.5, markersize=8, color=color_payment, label='総Payment Count')
        ax4.fill_between(df['month'], df['payment_count_total'], alpha=0.2, color=color_payment)
        ax4.set_title('Payment Count推移', fontsize=14, fontweight='bold', pad=12)
        ax4.set_ylabel('Payment Count（件）', fontsize=12)
        ax4.legend(fontsize=10)
        ax4.grid(True, alpha=0.3)
        ax4.tick_params(axis='x', rotation=45)
        
        # 5. 新規比率推移（右2段目）
        ax5 = fig.add_subplot(gs[1, 2])
        ax5.plot(df['month'], df['buy_uu_new_ratio'], 
                marker='o', linewidth=2, markersize=7, label='Buy UU新規比率', color=color_buy_uu)
        ax5.plot(df['month'], df['gmv_new_ratio'], 
                marker='s', linewidth=2, markersize=7, label='GMV新規比率', color=color_gmv)
        ax5.set_title('新規比率推移', fontsize=14, fontweight='bold', pad=12)
        ax5.set_ylabel('新規比率（%）', fontsize=12)
        ax5.legend(fontsize=10)
        ax5.grid(True, alpha=0.3)
        ax5.tick_params(axis='x', rotation=45)
        
        # 6. CAC推移（左3段目）
        ax6 = fig.add_subplot(gs[2, 0])
        ax6.plot(df['month'], df['cac'], 
                marker='D', linewidth=2.5, markersize=7, color='#E63946')
        ax6.set_title('CAC（新規顧客獲得コスト）推移', fontsize=14, fontweight='bold', pad=12)
        ax6.set_ylabel('CAC（円）', fontsize=12)
        ax6.grid(True, alpha=0.3)
        ax6.tick_params(axis='x', rotation=45)
        
        # 数値ラベル
        for idx, row in df.iterrows():
            if idx % 2 == 0:
                ax6.text(row['month'], row['cac'] + 50, 
                        f"{row['cac']:.0f}", 
                        ha='center', fontsize=8)
        
        # 7. ROAS推移（中3段目）
        ax7 = fig.add_subplot(gs[2, 1])
        ax7.plot(df['month'], df['roas'], 
                marker='o', linewidth=2.5, markersize=7, color='#2A9D8F')
        ax7.axhline(y=1.0, color='red', linestyle='--', linewidth=1.5, alpha=0.7, label='損益分岐点')
        ax7.set_title('ROAS（広告費回収率）推移', fontsize=14, fontweight='bold', pad=12)
        ax7.set_ylabel('ROAS（倍）', fontsize=12)
        ax7.legend(fontsize=10)
        ax7.grid(True, alpha=0.3)
        ax7.tick_params(axis='x', rotation=45)
        
        # 数値ラベル
        for idx, row in df.iterrows():
            if idx % 2 == 0:
                ax7.text(row['month'], row['roas'] + 0.1, 
                        f"{row['roas']:.2f}x", 
                        ha='center', fontsize=8)
        
        # 8. マーケティングコスト率（右3段目）
        ax8 = fig.add_subplot(gs[2, 2])
        ax8.plot(df['month'], df['marketing_cost_rate'], 
                marker='s', linewidth=2.5, markersize=7, color=color_total_cost)
        ax8.set_title('マーケティングコスト率（対GMV比）', fontsize=14, fontweight='bold', pad=12)
        ax8.set_ylabel('コスト率（%）', fontsize=12)
        ax8.grid(True, alpha=0.3)
        ax8.tick_params(axis='x', rotation=45)
        
        # 9. サマリーテーブル（最下段、全3列）
        ax9 = fig.add_subplot(gs[3, :])
        ax9.axis('tight')
        ax9.axis('off')
        
        # 直近3ヶ月のサマリーテーブル
        recent_3m = df.tail(3)
        
        table_data = []
        table_data.append(['月', 'GMV\n(百万円)', 'Buy UU\n(人)', 'Payment\n(件)', 
                          'マーケティング\nコスト(百万円)', 'CAC\n(円)', 'ROAS\n(倍)', 'コスト率\n(%)'])
        
        for _, row in recent_3m.iterrows():
            table_data.append([
                row['month'].strftime('%Y/%m'),
                f"{row['gmv_total_million']:.1f}",
                f"{row['buy_uu_total']:,.0f}",
                f"{row['payment_count_total']:,.0f}",
                f"{row['total_marketing_cost_million']:.1f}",
                f"{row['cac']:,.0f}",
                f"{row['roas']:.2f}",
                f"{row['marketing_cost_rate']:.1f}"
            ])
        
        table = ax9.table(cellText=table_data, cellLoc='center', loc='center',
                         bbox=[0, 0, 1, 1])
        table.auto_set_font_size(False)
        table.set_fontsize(11)
        table.scale(1, 2.5)
        
        # ヘッダー行のスタイル
        for i in range(len(table_data[0])):
            cell = table[(0, i)]
            cell.set_facecolor('#2E86AB')
            cell.set_text_props(weight='bold', color='white', fontsize=12)
        
        # データ行の交互背景色
        for i in range(1, len(table_data)):
            for j in range(len(table_data[0])):
                cell = table[(i, j)]
                if i % 2 == 0:
                    cell.set_facecolor('#f0f0f0')
                cell.set_text_props(fontsize=11)
        
        ax9.set_title('直近3ヶ月サマリー', fontsize=16, fontweight='bold', 
                     pad=20, loc='left')
        
        # 全体タイトル
        fig.suptitle('スニダン マーケティングKPI経営報告書 | 2025年1月〜10月', 
                    fontsize=22, fontweight='bold', y=0.995)
        
        # 保存
        output_file = 'snkrdunk_marketing_executive_report.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        print(f"\n経営報告書を保存しました: {output_file}")
        
        plt.show()
        
        return fig
    
    def export_to_excel(self, filename='snkrdunk_marketing_report.xlsx'):
        """経営報告データをExcelにエクスポート"""
        if self.merged_df is None:
            print("Error: 統合データがありません")
            return
        
        df = self.merged_df.copy()
        
        # 月を文字列に変換
        df['月'] = df['month'].dt.strftime('%Y年%m月')
        
        # カラム名を日本語に変換
        export_columns = {
            '月': df['月'],
            'GMV（百万円）': df['gmv_total_million'],
            'GMV新規（百万円）': df['gmv_new_million'],
            'GMV既存（百万円）': df['gmv_existing_million'],
            'Buy UU（人）': df['buy_uu_total'],
            'Buy UU新規（人）': df['buy_uu_new'],
            'Buy UU既存（人）': df['buy_uu_existing'],
            'Payment Count（件）': df['payment_count_total'],
            'Payment Count新規（件）': df['payment_count_new'],
            'Payment Count既存（件）': df['payment_count_existing'],
            '平均単価（円）': df['avg_payment_amount'],
            'デジタル広告費用（百万円）': df['digital_ad_cost_million'],
            'クーポン値引き（百万円）': df['coupon_cost_million'],
            '総マーケティングコスト（百万円）': df['total_marketing_cost_million'],
            'CAC（円）': df['cac'],
            'ROAS（倍）': df['roas'],
            'ROI（%）': df['roi_percent'],
            'マーケティングコスト率（%）': df['marketing_cost_rate'],
            'CPO（円）': df['cpo']
        }
        
        export_df = pd.DataFrame(export_columns)
        
        # Excelに出力
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            export_df.to_excel(writer, sheet_name='月次サマリー', index=False)
            
            # ワークブックとシートを取得
            workbook = writer.book
            worksheet = writer.sheets['月次サマリー']
            
            # カラム幅を自動調整
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"Excelファイルをエクスポートしました: {filename}")
    
    def run_analysis(self, use_bigquery=False, ad_cost_csv=None, 
                    start_date='2025-01-01', end_date='2025-10-31'):
        """
        分析を実行
        
        Parameters:
        -----------
        use_bigquery : bool
            Trueの場合BigQueryから取得、Falseの場合サンプルデータ使用
        ad_cost_csv : str
            デジタル広告費用CSVのパス（オプション）
        start_date : str
            開始日（BigQuery使用時）
        end_date : str
            終了日（BigQuery使用時）
        """
        print("\n" + "="*100)
        print("スニダン マーケティングKPI経営報告 分析開始")
        print("="*100 + "\n")
        
        # 1. KPIデータ取得
        if use_bigquery:
            self.load_kpi_data_from_bigquery(start_date, end_date)
        else:
            print("※ サンプルデータを使用します")
            print("  BigQueryから実データを取得する場合は、use_bigquery=True を指定してください\n")
            self.generate_sample_kpi_data()
        
        if self.kpi_df is None or len(self.kpi_df) == 0:
            print("Error: KPIデータの取得に失敗しました")
            return
        
        # 2. 広告費用データ取得
        self.load_digital_ad_cost(ad_cost_csv)
        
        if self.ad_cost_df is None or len(self.ad_cost_df) == 0:
            print("Error: 広告費用データの取得に失敗しました")
            return
        
        # 3. データ統合
        self.merge_data()
        
        if self.merged_df is None or len(self.merged_df) == 0:
            print("Error: データ統合に失敗しました")
            return
        
        # 4. エグゼクティブサマリー出力
        self.print_executive_summary()
        
        # 5. 可視化
        self.create_executive_report_visualization()
        
        # 6. Excel出力
        self.export_to_excel()
        
        print("\n" + "="*100)
        print("分析が完了しました！")
        print("="*100 + "\n")
        
        return self.merged_df


def main():
    """メイン実行関数"""
    analyzer = SNKRDUNKMarketingReportAnalyzer()
    
    # 分析実行
    # BigQueryを使用する場合: use_bigquery=True を指定
    # デジタル広告費用CSVがある場合: ad_cost_csv='path/to/digital_ad_cost.csv' を指定
    
    results = analyzer.run_analysis(
        use_bigquery=False,  # ← Trueに変更するとBigQueryから実データ取得
        ad_cost_csv=None,    # ← CSVパスを指定すると実データ読み込み
        start_date='2025-01-01',
        end_date='2025-10-31'
    )
    
    return results


if __name__ == "__main__":
    main()

