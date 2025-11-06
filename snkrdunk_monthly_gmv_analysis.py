#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
スニダン月間GMV分析
payment tableを使用した月次GMV推移の可視化と分析
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['Hiragino Sans', 'Yu Gothic', 'Meiryo', 'DejaVu Sans']
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.unicode_minus'] = False

# グラフスタイル設定
sns.set_style("whitegrid")
sns.set_palette("husl")


class SNKRDUNKMonthlyGMVAnalyzer:
    """スニダン月間GMV分析クラス"""
    
    def __init__(self, data_source='bigquery'):
        """
        初期化
        
        Parameters:
        -----------
        data_source : str
            'bigquery' または 'csv'（テスト用）
        """
        self.data_source = data_source
        self.df = None
        self.monthly_gmv = None
        
    def load_data_from_bigquery(self, start_date=None, end_date=None):
        """
        BigQueryからpayment dataを取得
        
        Parameters:
        -----------
        start_date : str
            開始日（YYYY-MM-DD形式）
        end_date : str
            終了日（YYYY-MM-DD形式）
        """
        try:
            from google.cloud import bigquery
            
            # デフォルト期間：過去12ヶ月
            if end_date is None:
                end_date = datetime.now().strftime('%Y-%m-%d')
            if start_date is None:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            
            client = bigquery.Client()
            
            query = f"""
            SELECT
                payment_id,
                order_id,
                payment_amount,
                payment_status.id as payment_status_id,
                payment_status.name as payment_status_name,
                payment_type.id as payment_type_id,
                payment_type.name as payment_type_name,
                gmv_target_datetime.date_jst as gmv_date,
                gmv_target_datetime.month_jst as gmv_month,
                payment_paid.date_jst as payment_date,
                payment_paid.month_jst as payment_month,
                order_created.date_jst as order_date,
                is_first_purchase,
                is_cart_order,
                is_y2s,
                is_wasabi,
                is_retail,
                item_type,
                primary_brand_name.jp as brand_name,
                buyer.user_id as buyer_id,
                seller.user_id as seller_id,
                coupon.amount as coupon_amount,
                price,
                regular_price
            FROM
                `dwh_jp.order_payments`
            WHERE
                gmv_target_datetime.date_jst BETWEEN '{start_date}' AND '{end_date}'
                AND payment_status.id IN (4, 5, 6)  -- 完了、配送済み、受取済みステータス
                AND payment_amount > 0
            ORDER BY
                gmv_target_datetime.date_jst
            """
            
            print(f"BigQueryからデータを取得中... ({start_date} ~ {end_date})")
            self.df = client.query(query).to_dataframe()
            print(f"取得完了: {len(self.df):,}件のレコード")
            
            return self.df
            
        except ImportError:
            print("Error: google-cloud-bigquery がインストールされていません")
            print("pip install google-cloud-bigquery でインストールしてください")
            return None
        except Exception as e:
            print(f"BigQueryからのデータ取得エラー: {e}")
            return None
    
    def generate_sample_data(self, months=12):
        """
        サンプルデータ生成（テスト用）
        
        Parameters:
        -----------
        months : int
            生成する月数
        """
        print(f"サンプルデータを生成中... ({months}ヶ月分)")
        
        np.random.seed(42)
        
        # 基準日
        end_date = datetime.now().replace(day=1)
        dates = []
        
        # 月別データ生成
        for i in range(months):
            month_start = end_date - timedelta(days=30 * (months - i))
            month_start = month_start.replace(day=1)
            
            # 1ヶ月分のトランザクション数（成長トレンド付き）
            base_transactions = 30000
            growth_factor = 1 + (i * 0.015)  # 月1.5%成長
            seasonal_factor = [0.85, 0.9, 1.1, 1.0, 1.05, 0.95, 
                             0.9, 0.95, 1.15, 1.2, 1.25, 1.3][i % 12]
            
            num_transactions = int(base_transactions * growth_factor * seasonal_factor)
            
            # 1ヶ月分のトランザクション生成
            for _ in range(num_transactions):
                # 平均価格15,000円、標準偏差10,000円
                amount = max(1000, int(np.random.normal(15000, 10000)))
                
                dates.append({
                    'gmv_month': month_start,
                    'payment_amount': amount,
                    'is_first_purchase': np.random.choice([True, False], p=[0.3, 0.7]),
                    'is_y2s': np.random.choice([True, False], p=[0.15, 0.85]),
                    'is_wasabi': np.random.choice([True, False], p=[0.05, 0.95]),
                    'is_retail': np.random.choice([True, False], p=[0.2, 0.8]),
                    'item_type': np.random.choice(['sneaker', 'apparel', 'accessory'], 
                                                  p=[0.7, 0.25, 0.05]),
                    'payment_type_name': np.random.choice(['credit_card', 'convenience', 'paypay'],
                                                          p=[0.6, 0.3, 0.1])
                })
        
        self.df = pd.DataFrame(dates)
        print(f"生成完了: {len(self.df):,}件のサンプルトランザクション")
        
        return self.df
    
    def calculate_monthly_gmv(self):
        """月間GMVを計算"""
        if self.df is None or len(self.df) == 0:
            print("Error: データがロードされていません")
            return None
        
        # 月別GMV集計
        monthly_agg = self.df.groupby('gmv_month').agg({
            'payment_amount': ['sum', 'count', 'mean', 'median'],
            'is_first_purchase': 'sum',
            'is_y2s': 'sum',
            'is_wasabi': 'sum',
            'is_retail': 'sum'
        }).reset_index()
        
        # カラム名を整形
        monthly_agg.columns = ['month', 'gmv', 'transaction_count', 'avg_price', 
                               'median_price', 'first_purchase_count', 
                               'y2s_count', 'wasabi_count', 'retail_count']
        
        # 百万円単位に変換
        monthly_agg['gmv_million'] = monthly_agg['gmv'] / 1_000_000
        
        # 前月比計算
        monthly_agg['gmv_mom'] = monthly_agg['gmv'].pct_change() * 100
        
        # 前年同月比計算（12ヶ月前と比較）
        monthly_agg['gmv_yoy'] = monthly_agg['gmv'].pct_change(periods=12) * 100
        
        self.monthly_gmv = monthly_agg
        
        return monthly_agg
    
    def print_summary(self):
        """サマリー統計を出力"""
        if self.monthly_gmv is None:
            print("Error: 月間GMVが計算されていません")
            return
        
        print("\n" + "="*80)
        print("スニダン月間GMV分析サマリー")
        print("="*80)
        
        # 全体統計
        total_gmv = self.monthly_gmv['gmv'].sum()
        total_transactions = self.monthly_gmv['transaction_count'].sum()
        avg_monthly_gmv = self.monthly_gmv['gmv'].mean()
        
        print(f"\n【全期間統計】")
        print(f"  対象期間: {self.monthly_gmv['month'].min().strftime('%Y年%m月')} ~ "
              f"{self.monthly_gmv['month'].max().strftime('%Y年%m月')}")
        print(f"  総GMV: {total_gmv/1_000_000:,.1f}百万円")
        print(f"  総トランザクション数: {total_transactions:,.0f}件")
        print(f"  月平均GMV: {avg_monthly_gmv/1_000_000:,.1f}百万円")
        print(f"  月平均トランザクション数: {total_transactions/len(self.monthly_gmv):,.0f}件")
        
        # 直近3ヶ月
        recent_3m = self.monthly_gmv.tail(3)
        print(f"\n【直近3ヶ月の推移】")
        for _, row in recent_3m.iterrows():
            mom_str = f"{row['gmv_mom']:+.1f}%" if not pd.isna(row['gmv_mom']) else "N/A"
            yoy_str = f"{row['gmv_yoy']:+.1f}%" if not pd.isna(row['gmv_yoy']) else "N/A"
            
            print(f"  {row['month'].strftime('%Y年%m月')}: "
                  f"{row['gmv_million']:,.1f}M円 "
                  f"(前月比: {mom_str}, 前年比: {yoy_str})")
            print(f"    - トランザクション数: {row['transaction_count']:,.0f}件")
            print(f"    - 平均単価: {row['avg_price']:,.0f}円")
            print(f"    - 初回購入: {row['first_purchase_count']:,.0f}件")
        
        # 成長率分析
        if len(self.monthly_gmv) >= 2:
            recent_growth = self.monthly_gmv.tail(3)['gmv_mom'].mean()
            print(f"\n【成長率分析】")
            print(f"  直近3ヶ月平均前月比: {recent_growth:.1f}%")
            
            if len(self.monthly_gmv) >= 12:
                yoy_growth = self.monthly_gmv.tail(1)['gmv_yoy'].values[0]
                if not pd.isna(yoy_growth):
                    print(f"  最新月の前年同月比: {yoy_growth:+.1f}%")
        
        print("="*80 + "\n")
    
    def create_visualizations(self):
        """可視化グラフを作成"""
        if self.monthly_gmv is None:
            print("Error: 月間GMVが計算されていません")
            return
        
        fig = plt.figure(figsize=(18, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # 1. 月間GMV推移
        ax1 = fig.add_subplot(gs[0, :])
        ax1.plot(self.monthly_gmv['month'], self.monthly_gmv['gmv_million'], 
                marker='o', linewidth=3, markersize=8, color='#2E86AB')
        ax1.fill_between(self.monthly_gmv['month'], self.monthly_gmv['gmv_million'], 
                         alpha=0.3, color='#2E86AB')
        ax1.set_title('月間GMV推移', fontsize=16, fontweight='bold', pad=20)
        ax1.set_xlabel('年月', fontsize=12)
        ax1.set_ylabel('GMV（百万円）', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # 数値ラベル追加
        for idx, row in self.monthly_gmv.iterrows():
            if idx % 2 == 0:  # 2ヶ月おきに表示
                ax1.text(row['month'], row['gmv_million'] + 50, 
                        f"{row['gmv_million']:.0f}M", 
                        ha='center', fontsize=9, fontweight='bold')
        
        # 2. 前月比成長率
        ax2 = fig.add_subplot(gs[1, 0])
        colors = ['green' if x >= 0 else 'red' for x in self.monthly_gmv['gmv_mom'].fillna(0)]
        ax2.bar(self.monthly_gmv['month'], self.monthly_gmv['gmv_mom'].fillna(0), 
               color=colors, alpha=0.7)
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        ax2.set_title('前月比成長率', fontsize=14, fontweight='bold')
        ax2.set_xlabel('年月', fontsize=11)
        ax2.set_ylabel('成長率（%）', fontsize=11)
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(True, alpha=0.3)
        
        # 3. トランザクション数推移
        ax3 = fig.add_subplot(gs[1, 1])
        ax3.plot(self.monthly_gmv['month'], self.monthly_gmv['transaction_count'], 
                marker='s', linewidth=2, markersize=6, color='#F18F01')
        ax3.set_title('月間トランザクション数推移', fontsize=14, fontweight='bold')
        ax3.set_xlabel('年月', fontsize=11)
        ax3.set_ylabel('トランザクション数', fontsize=11)
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(True, alpha=0.3)
        
        # 4. 平均単価推移
        ax4 = fig.add_subplot(gs[2, 0])
        ax4.plot(self.monthly_gmv['month'], self.monthly_gmv['avg_price'], 
                marker='^', linewidth=2, markersize=6, color='#A23B72', label='平均単価')
        ax4.plot(self.monthly_gmv['month'], self.monthly_gmv['median_price'], 
                marker='v', linewidth=2, markersize=6, color='#C73E1D', 
                linestyle='--', label='中央値')
        ax4.set_title('平均単価 vs 中央値', fontsize=14, fontweight='bold')
        ax4.set_xlabel('年月', fontsize=11)
        ax4.set_ylabel('単価（円）', fontsize=11)
        ax4.tick_params(axis='x', rotation=45)
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # 5. セグメント別内訳（直近月）
        ax5 = fig.add_subplot(gs[2, 1])
        latest = self.monthly_gmv.iloc[-1]
        
        segments = ['初回購入', 'Y2S', 'WASABI', 'リテール']
        values = [
            latest['first_purchase_count'],
            latest['y2s_count'],
            latest['wasabi_count'],
            latest['retail_count']
        ]
        
        colors_pie = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']
        ax5.pie(values, labels=segments, autopct='%1.1f%%', startangle=90,
               colors=colors_pie, textprops={'fontsize': 10, 'fontweight': 'bold'})
        ax5.set_title(f'セグメント別内訳\n({latest["month"].strftime("%Y年%m月")})', 
                     fontsize=14, fontweight='bold')
        
        # 全体タイトル
        fig.suptitle('スニダン月間GMV分析ダッシュボード', 
                    fontsize=20, fontweight='bold', y=0.98)
        
        # 保存
        output_file = 'snkrdunk_monthly_gmv_analysis.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        print(f"グラフを保存しました: {output_file}")
        
        plt.show()
        
        return fig
    
    def export_to_csv(self, filename='snkrdunk_monthly_gmv.csv'):
        """月間GMVデータをCSVにエクスポート"""
        if self.monthly_gmv is None:
            print("Error: 月間GMVが計算されていません")
            return
        
        self.monthly_gmv.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"CSVファイルをエクスポートしました: {filename}")
    
    def run_analysis(self, use_bigquery=False, start_date=None, end_date=None):
        """
        分析を実行
        
        Parameters:
        -----------
        use_bigquery : bool
            Trueの場合BigQueryから取得、Falseの場合サンプルデータ使用
        start_date : str
            開始日（BigQuery使用時のみ）
        end_date : str
            終了日（BigQuery使用時のみ）
        """
        print("\n" + "="*80)
        print("スニダン月間GMV分析を開始します")
        print("="*80 + "\n")
        
        # データ取得
        if use_bigquery:
            self.load_data_from_bigquery(start_date, end_date)
        else:
            print("※ サンプルデータを使用します")
            print("  BigQueryから実データを取得する場合は、use_bigquery=True を指定してください\n")
            self.generate_sample_data(months=12)
        
        if self.df is None or len(self.df) == 0:
            print("Error: データの取得に失敗しました")
            return
        
        # GMV計算
        self.calculate_monthly_gmv()
        
        # サマリー出力
        self.print_summary()
        
        # 可視化
        self.create_visualizations()
        
        # CSV出力
        self.export_to_csv()
        
        print("\n分析が完了しました！")
        
        return self.monthly_gmv


def main():
    """メイン実行関数"""
    analyzer = SNKRDUNKMonthlyGMVAnalyzer()
    
    # 分析実行
    # BigQueryを使用する場合: use_bigquery=True を指定
    # 期間を指定する場合: start_date='2024-01-01', end_date='2024-12-31'
    
    results = analyzer.run_analysis(
        use_bigquery=False,  # ← Trueに変更するとBigQueryから実データ取得
        # start_date='2024-01-01',
        # end_date='2024-12-31'
    )
    
    return results


if __name__ == "__main__":
    main()


