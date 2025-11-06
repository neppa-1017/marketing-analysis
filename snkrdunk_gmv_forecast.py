#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
スニダン2025年9月GMV予測モデル
NotionページのKOL施策データと業界トレンドを基にした予測分析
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

class SNKRDUNKGMVForecaster:
    def __init__(self):
        """スニダンGMV予測クラスの初期化"""
        self.base_monthly_gmv = 2000  # 月間ベースGMV（百万円）推定
        self.growth_rate = 0.15  # 年間成長率15%（業界平均）
        self.seasonal_factors = {
            1: 0.9, 2: 0.85, 3: 1.1, 4: 1.0, 5: 1.05, 6: 0.95,
            7: 0.9, 8: 0.95, 9: 1.15, 10: 1.2, 11: 1.25, 12: 1.3
        }  # 季節調整係数（9月は新学期需要で1.15）
        
    def get_kol_impact_data(self):
        """NotionページのKOL施策データを基にした影響度データ"""
        kol_campaigns = {
            'なかむ': {
                'period': '2025-07',
                'uu': 2463,
                'gmv': 4.41,  # 百万円
                'roi': 1.65,
                'cost': 0.5,  # 百万円
                'impact_duration': 2  # 影響期間（月）
            },
            'ハルキ': {
                'period': '2025-08',
                'uu': 309,
                'gmv': 1.2,  # 推定
                'roi': 2.0,  # STR100%から推定
                'cost': 0.3,  # 推定
                'impact_duration': 1.5
            },
            'Da-iCE和田颯': {
                'period': '2025-09',
                'uu': 1500,  # 予測（なかむとハルキの中間）
                'gmv': 3.0,  # 予測
                'roi': 1.8,  # 予測
                'cost': 0.7,  # 推定
                'impact_duration': 2
            },
            '藤原裕': {
                'period': '2025-11',
                'uu': 2000,  # 予測
                'gmv': 3.5,  # 予測
                'roi': 1.7,
                'cost': 0.6,
                'impact_duration': 2
            }
        }
        return kol_campaigns
    
    def get_sns_impact_data(self):
        """SNS効果データ（Notionページから）"""
        sns_campaigns = {
            'PIN FOR LOVE': {
                'period': '2025-09',
                'follower_gain': 304,
                'reach': 68687,
                'engagement': 2066,
                'conversion_rate': 0.02  # 推定
            },
            'Big Into Energy': {
                'period': '2025-08',
                'follower_gain': 247,
                'reach': 68528,
                'engagement': 1397,
                'conversion_rate': 0.018
            }
        }
        return sns_campaigns
    
    def calculate_base_trend(self, target_month=9, target_year=2025):
        """基本トレンド計算"""
        # 2024年を基準年とする
        base_year = 2024
        months_elapsed = (target_year - base_year) * 12 + target_month - 1
        
        # 複利成長計算
        growth_factor = (1 + self.growth_rate) ** (months_elapsed / 12)
        
        # 季節調整
        seasonal_factor = self.seasonal_factors[target_month]
        
        base_gmv = self.base_monthly_gmv * growth_factor * seasonal_factor
        
        return base_gmv
    
    def calculate_kol_impact(self, target_month=9):
        """KOL施策の影響計算"""
        kol_data = self.get_kol_impact_data()
        total_impact = 0
        
        for campaign, data in kol_data.items():
            campaign_month = int(data['period'].split('-')[1])
            
            # 影響期間内かチェック
            if abs(campaign_month - target_month) <= data['impact_duration']:
                # 距離に応じた減衰効果
                distance = abs(campaign_month - target_month)
                decay_factor = max(0.3, 1 - (distance * 0.3))
                
                impact = data['gmv'] * decay_factor
                total_impact += impact
                
                print(f"{campaign}: {impact:.2f}百万円の影響 (減衰係数: {decay_factor:.2f})")
        
        return total_impact
    
    def calculate_sns_impact(self, target_month=9):
        """SNS施策の影響計算"""
        sns_data = self.get_sns_impact_data()
        total_impact = 0
        
        # フォロワー増加による長期的影響
        total_followers_gained = sum(data['follower_gain'] for data in sns_data.values())
        
        # フォロワー1人あたりの月間GMV貢献度（推定）
        gmv_per_follower = 0.5  # 千円
        
        follower_impact = total_followers_gained * gmv_per_follower / 1000  # 百万円換算
        
        # エンゲージメントによる直接的影響
        for campaign, data in sns_data.items():
            engagement_impact = data['reach'] * data['conversion_rate'] * 15 / 1000000  # 平均単価15,000円
            total_impact += engagement_impact
        
        total_impact += follower_impact
        
        return total_impact
    
    def calculate_market_factors(self):
        """市場要因の計算"""
        factors = {
            'スニーカー市場成長': 1.12,  # 年12%成長（検索結果より）
            '中古市場拡大': 1.08,      # 8%上乗せ
            '新機能効果': 1.05,        # クリーニングオプション等
            '競合激化': 0.95,          # 5%のマイナス影響
            'マクロ経済': 0.98         # 経済不安による2%減
        }
        
        total_factor = 1
        for factor, value in factors.items():
            total_factor *= value
            
        return total_factor, factors
    
    def forecast_september_gmv(self):
        """2025年9月GMV予測"""
        print("=" * 60)
        print("スニダン 2025年9月 GMV予測分析")
        print("=" * 60)
        
        # 1. 基本トレンド
        base_gmv = self.calculate_base_trend(9, 2025)
        print(f"\n1. 基本トレンド GMV: {base_gmv:.1f}百万円")
        print(f"   - ベースGMV: {self.base_monthly_gmv}百万円")
        print(f"   - 年間成長率: {self.growth_rate*100}%")
        print(f"   - 9月季節係数: {self.seasonal_factors[9]}")
        
        # 2. KOL施策影響
        kol_impact = self.calculate_kol_impact(9)
        print(f"\n2. KOL施策影響: +{kol_impact:.1f}百万円")
        
        # 3. SNS施策影響
        sns_impact = self.calculate_sns_impact(9)
        print(f"\n3. SNS施策影響: +{sns_impact:.1f}百万円")
        
        # 4. 市場要因
        market_factor, factors = self.calculate_market_factors()
        market_adjusted_gmv = base_gmv * market_factor
        print(f"\n4. 市場要因調整:")
        for factor, value in factors.items():
            print(f"   - {factor}: {(value-1)*100:+.1f}%")
        print(f"   調整後ベースGMV: {market_adjusted_gmv:.1f}百万円")
        
        # 5. 最終予測
        final_gmv = market_adjusted_gmv + kol_impact + sns_impact
        
        # 信頼区間計算
        uncertainty = 0.15  # 15%の不確実性
        lower_bound = final_gmv * (1 - uncertainty)
        upper_bound = final_gmv * (1 + uncertainty)
        
        print(f"\n" + "=" * 60)
        print("【最終予測結果】")
        print(f"2025年9月 スニダンGMV予測: {final_gmv:.1f}百万円")
        print(f"信頼区間: {lower_bound:.1f} - {upper_bound:.1f}百万円")
        print(f"前年同月比: +{((final_gmv/base_gmv*market_factor)-1)*100:.1f}%")
        print("=" * 60)
        
        return {
            'predicted_gmv': final_gmv,
            'lower_bound': lower_bound,
            'upper_bound': upper_bound,
            'base_gmv': base_gmv,
            'kol_impact': kol_impact,
            'sns_impact': sns_impact,
            'market_factor': market_factor
        }
    
    def create_forecast_chart(self, results):
        """予測結果のチャート作成"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # チャート1: 構成要素別GMV
        components = ['Base GMV', 'KOL Impact', 'SNS Impact']
        values = [
            results['base_gmv'] * results['market_factor'],
            results['kol_impact'],
            results['sns_impact']
        ]
        colors = ['#2E86AB', '#A23B72', '#F18F01']
        
        ax1.bar(components, values, color=colors, alpha=0.8)
        ax1.set_title('GMV Forecast Components (Sep 2025)', fontsize=14, fontweight='bold')
        ax1.set_ylabel('GMV (Million JPY)')
        
        # 値をバーの上に表示
        for i, v in enumerate(values):
            ax1.text(i, v + 20, f'{v:.1f}M', ha='center', fontweight='bold')
        
        # チャート2: 信頼区間
        months = ['Aug 2025', 'Sep 2025', 'Oct 2025']
        predicted = [results['predicted_gmv'] * 0.95, results['predicted_gmv'], results['predicted_gmv'] * 1.1]
        lower = [results['lower_bound'] * 0.95, results['lower_bound'], results['lower_bound'] * 1.1]
        upper = [results['upper_bound'] * 0.95, results['upper_bound'], results['upper_bound'] * 1.1]
        
        ax2.plot(months, predicted, marker='o', linewidth=3, markersize=8, color='#2E86AB')
        ax2.fill_between(months, lower, upper, alpha=0.3, color='#2E86AB')
        ax2.set_title('GMV Forecast with Confidence Interval', fontsize=14, fontweight='bold')
        ax2.set_ylabel('GMV (Million JPY)')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('snkrdunk_gmv_forecast_sep2025.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig

def main():
    """メイン実行関数"""
    forecaster = SNKRDUNKGMVForecaster()
    results = forecaster.forecast_september_gmv()
    
    # チャート作成
    forecaster.create_forecast_chart(results)
    
    # 追加分析
    print("\n【追加分析】")
    print("1. KOL施策のROI効果:")
    print("   - なかむ施策: ROI 165% → 高い収益性")
    print("   - ハルキ施策: STR 100% → 完売効果")
    print("   - 9月は和田颯施策で追加ブースト期待")
    
    print("\n2. リスク要因:")
    print("   - 競合他社の動向")
    print("   - マクロ経済の影響")
    print("   - 新規KOL施策の効果不確実性")
    
    print("\n3. 上振れ要因:")
    print("   - 秋冬商品の需要拡大")
    print("   - 新機能（クリーニング等）の浸透")
    print("   - SNSバイラル効果の拡大")

if __name__ == "__main__":
    main()