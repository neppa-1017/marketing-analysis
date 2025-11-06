#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
メゾンマルジェラ アイテム月次GMV分析
スニダンでのメゾンマルジェラ商品の売上推定
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# 日本語フォント設定
plt.rcParams['font.family'] = 'DejaVu Sans'

class MaisonMargielaGMVAnalyzer:
    def __init__(self):
        """メゾンマルジェラGMV分析クラスの初期化"""
        # 基本パラメータ
        self.total_platform_gmv = 3440  # 2025年9月スニダン全体GMV予測（百万円）
        self.luxury_brand_share = 0.12  # ラグジュアリーブランドのシェア12%
        self.margiela_market_share = 0.08  # ラグジュアリーブランド内でのマルジェラシェア8%
        
        # カテゴリ別構成比（メゾンマルジェラ）
        self.category_mix = {
            'スニーカー': 0.45,  # GAT、Replica等
            'アパレル': 0.35,    # ジャケット、ニット等
            'アクセサリー': 0.20  # ウォレット、バッグ等
        }
        
        # 季節調整係数
        self.seasonal_factors = {
            1: 0.85, 2: 0.80, 3: 1.05, 4: 1.00, 5: 1.10, 6: 0.95,
            7: 0.90, 8: 0.95, 9: 1.20, 10: 1.25, 11: 1.30, 12: 1.40
        }  # 9月以降は秋冬需要で高い
    
    def get_kol_impact_data(self):
        """KOL施策でのマルジェラ関連データ"""
        return {
            'なかむ施策': {
                'period': '2025-07',
                'margiela_items': ['Maison Margiela Wallet'],
                'estimated_margiela_gmv': 0.8,  # 百万円（全体4.4百万円の約18%）
                'impact_factor': 1.3  # マルジェラへの注目度向上
            }
        }
    
    def calculate_base_margiela_gmv(self, target_month=9):
        """メゾンマルジェラの基本月次GMV計算"""
        # 全体GMVからマルジェラ分を算出
        luxury_gmv = self.total_platform_gmv * self.luxury_brand_share
        base_margiela_gmv = luxury_gmv * self.margiela_market_share
        
        # 季節調整
        seasonal_factor = self.seasonal_factors[target_month]
        adjusted_gmv = base_margiela_gmv * seasonal_factor
        
        return adjusted_gmv, base_margiela_gmv
    
    def calculate_category_breakdown(self, total_gmv):
        """カテゴリ別GMV分解"""
        breakdown = {}
        for category, ratio in self.category_mix.items():
            breakdown[category] = total_gmv * ratio
        return breakdown
    
    def calculate_kol_boost(self):
        """KOL施策によるブースト効果"""
        kol_data = self.get_kol_impact_data()
        boost_factor = 1.0
        
        for campaign, data in kol_data.items():
            # なかむ施策でマルジェラウォレットが人気商品として紹介
            boost_factor *= data['impact_factor']
        
        return boost_factor
    
    def estimate_monthly_trends(self):
        """月次トレンド推定（2025年1-12月）"""
        monthly_data = []
        
        for month in range(1, 13):
            adjusted_gmv, base_gmv = self.calculate_base_margiela_gmv(month)
            
            # KOL効果は7-9月に集中
            if month in [7, 8, 9]:
                kol_boost = self.calculate_kol_boost()
                adjusted_gmv *= kol_boost
            
            category_breakdown = self.calculate_category_breakdown(adjusted_gmv)
            
            monthly_data.append({
                'month': month,
                'total_gmv': adjusted_gmv,
                'base_gmv': base_gmv,
                'seasonal_factor': self.seasonal_factors[month],
                **category_breakdown
            })
        
        return pd.DataFrame(monthly_data)
    
    def analyze_margiela_performance(self):
        """メゾンマルジェラの業績分析"""
        print("=" * 60)
        print("メゾンマルジェラ アイテム月次GMV分析")
        print("=" * 60)
        
        # 9月の詳細分析
        sept_gmv, base_gmv = self.calculate_base_margiela_gmv(9)
        kol_boost = self.calculate_kol_boost()
        final_sept_gmv = sept_gmv * kol_boost
        
        print(f"\n【2025年9月 メゾンマルジェラGMV】")
        print(f"基本GMV: {base_gmv:.1f}百万円")
        print(f"季節調整後: {sept_gmv:.1f}百万円")
        print(f"KOLブースト効果: +{(kol_boost-1)*100:.0f}%")
        print(f"最終予測GMV: {final_sept_gmv:.1f}百万円")
        
        # カテゴリ別分解
        category_breakdown = self.calculate_category_breakdown(final_sept_gmv)
        print(f"\n【カテゴリ別GMV内訳】")
        for category, gmv in category_breakdown.items():
            print(f"{category}: {gmv:.1f}百万円 ({gmv/final_sept_gmv*100:.1f}%)")
        
        # 年間トレンド
        monthly_df = self.estimate_monthly_trends()
        annual_gmv = monthly_df['total_gmv'].sum()
        
        print(f"\n【年間予測】")
        print(f"2025年年間GMV予測: {annual_gmv:.1f}百万円")
        print(f"月平均GMV: {annual_gmv/12:.1f}百万円")
        print(f"スニダン全体に占める割合: {(annual_gmv/(self.total_platform_gmv*12))*100:.2f}%")
        
        return monthly_df, final_sept_gmv, category_breakdown
    
    def create_visualization(self, monthly_df):
        """可視化チャート作成"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # チャート1: 月次GMVトレンド
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        ax1.plot(months, monthly_df['total_gmv'], marker='o', linewidth=3, markersize=8, color='#2E86AB')
        ax1.set_title('Maison Margiela Monthly GMV Trend 2025', fontsize=14, fontweight='bold')
        ax1.set_ylabel('GMV (Million JPY)')
        ax1.tick_params(axis='x', rotation=45)
        ax1.grid(True, alpha=0.3)
        
        # チャート2: 季節要因 vs KOL効果
        base_line = monthly_df['base_gmv'] * monthly_df['seasonal_factor']
        ax2.plot(months, monthly_df['total_gmv'], label='Total GMV', marker='o', linewidth=3, color='#2E86AB')
        ax2.plot(months, base_line, label='Seasonal Only', marker='s', linewidth=2, color='#A23B72', alpha=0.7)
        ax2.set_title('GMV: Seasonal vs KOL Impact', fontsize=14, fontweight='bold')
        ax2.set_ylabel('GMV (Million JPY)')
        ax2.tick_params(axis='x', rotation=45)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # チャート3: カテゴリ別構成（9月）
        sept_data = monthly_df[monthly_df['month'] == 9].iloc[0]
        categories = ['スニーカー', 'アパレル', 'アクセサリー']
        values = [sept_data[cat] for cat in categories]
        colors = ['#2E86AB', '#A23B72', '#F18F01']
        
        ax3.pie(values, labels=categories, colors=colors, autopct='%1.1f%%', startangle=90)
        ax3.set_title('September Category Breakdown', fontsize=14, fontweight='bold')
        
        # チャート4: 四半期別比較
        q1 = monthly_df.iloc[0:3]['total_gmv'].sum()
        q2 = monthly_df.iloc[3:6]['total_gmv'].sum()
        q3 = monthly_df.iloc[6:9]['total_gmv'].sum()
        q4 = monthly_df.iloc[9:12]['total_gmv'].sum()
        
        quarters = ['Q1', 'Q2', 'Q3', 'Q4']
        q_values = [q1, q2, q3, q4]
        
        bars = ax4.bar(quarters, q_values, color=['#2E86AB', '#A23B72', '#F18F01', '#C73E1D'], alpha=0.8)
        ax4.set_title('Quarterly GMV Distribution', fontsize=14, fontweight='bold')
        ax4.set_ylabel('GMV (Million JPY)')
        
        # バーの上に値を表示
        for bar, value in zip(bars, q_values):
            ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                    f'{value:.1f}M', ha='center', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('maison_margiela_gmv_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def generate_insights(self, monthly_df, sept_gmv, category_breakdown):
        """インサイト生成"""
        print("\n" + "=" * 60)
        print("【主要インサイト】")
        print("=" * 60)
        
        # ピーク月の特定
        peak_month = monthly_df.loc[monthly_df['total_gmv'].idxmax(), 'month']
        peak_gmv = monthly_df['total_gmv'].max()
        
        print(f"\n1. 季節性分析:")
        print(f"   - ピーク月: {peak_month}月 ({peak_gmv:.1f}百万円)")
        print(f"   - 12月は年間最高(140%係数)")
        print(f"   - 2月は年間最低(80%係数)")
        
        print(f"\n2. KOL施策効果:")
        print(f"   - なかむ施策でマルジェラウォレットが注目")
        print(f"   - 7-9月期間で30%のブースト効果")
        print(f"   - アクセサリーカテゴリへの波及効果")
        
        print(f"\n3. カテゴリ構成:")
        for category, gmv in category_breakdown.items():
            print(f"   - {category}: {gmv:.1f}百万円 ({gmv/sept_gmv*100:.1f}%)")
        
        print(f"\n4. 競合比較推定:")
        print(f"   - ラグジュアリーブランド内シェア: 8%")
        print(f"   - 主要競合: Balenciaga, Golden Goose, Off-White")
        print(f"   - 差別化要因: アーカイブピース、GAT人気")
        
        print(f"\n5. 成長機会:")
        print(f"   - 秋冬アパレル強化余地")
        print(f"   - アクセサリー拡充可能性")
        print(f"   - 限定コラボレーション効果")

def main():
    """メイン実行関数"""
    analyzer = MaisonMargielaGMVAnalyzer()
    monthly_df, sept_gmv, category_breakdown = analyzer.analyze_margiela_performance()
    
    # 可視化
    analyzer.create_visualization(monthly_df)
    
    # インサイト生成
    analyzer.generate_insights(monthly_df, sept_gmv, category_breakdown)
    
    # データ出力
    print(f"\n【月次データ詳細】")
    print(monthly_df.round(1))

if __name__ == "__main__":
    main()