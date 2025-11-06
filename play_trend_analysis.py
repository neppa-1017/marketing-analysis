#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PLAY COMME des GARCONS キャンペーン効果分析 - トレンド分析版
直近3ヶ月のトレンドから成行きラインを作成してキャンペーン効果を測定

現実的なアプローチ：
- 直近3ヶ月（7-9月前半）のトレンド分析
- 線形回帰による成行き予測
- 実績との差分によるリフト効果測定
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

plt.rcParams['font.family'] = 'DejaVu Sans'
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)

class PlayTrendAnalyzer:
    def __init__(self):
        """トレンド分析クラス"""
        self.data = None
        self.trend_data = None
        self.campaign_data = None
        self.trend_models = {}
        self.predictions = {}
        
        # 期間設定
        self.trend_start = '2025-07-01'      # 直近3ヶ月開始
        self.trend_end = '2025-09-17'        # キャンペーン直前
        self.campaign_start = '2025-09-19'   # キャンペーン開始
        self.campaign_end = '2025-09-28'     # キャンペーン終了
        
    def load_and_prepare_data(self, filepath):
        """データ読み込みと準備"""
        print("📊 データ読み込み中...")
        
        self.data = pd.read_csv(filepath)
        self.data['sales_date'] = pd.to_datetime(self.data['sales_date'])
        self.data = self.data.sort_values('sales_date').reset_index(drop=True)
        
        # 直近3ヶ月のトレンドデータ
        trend_start = pd.to_datetime(self.trend_start)
        trend_end = pd.to_datetime(self.trend_end)
        
        self.trend_data = self.data[
            (self.data['sales_date'] >= trend_start) & 
            (self.data['sales_date'] <= trend_end)
        ].copy()
        
        # キャンペーン期間データ
        campaign_start = pd.to_datetime(self.campaign_start)
        campaign_end = pd.to_datetime(self.campaign_end)
        
        self.campaign_data = self.data[
            (self.data['sales_date'] >= campaign_start) & 
            (self.data['sales_date'] <= campaign_end)
        ].copy()
        
        print(f"全データ期間: {self.data['sales_date'].min()} - {self.data['sales_date'].max()}")
        print(f"トレンド分析期間: {self.trend_data['sales_date'].min()} - {self.trend_data['sales_date'].max()}")
        print(f"トレンドデータ件数: {len(self.trend_data)}")
        print(f"キャンペーンデータ件数: {len(self.campaign_data)}")
        
    def analyze_three_month_trend(self):
        """直近3ヶ月のトレンド分析"""
        print("\n📈 直近3ヶ月トレンド分析中...")
        
        # 日数を数値に変換（線形回帰用）
        trend_data = self.trend_data.copy()
        start_date = trend_data['sales_date'].min()
        trend_data['days_from_start'] = (trend_data['sales_date'] - start_date).dt.days
        
        targets = ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']
        
        for target in targets:
            print(f"\n📊 {target} トレンド分析:")
            
            X = trend_data[['days_from_start']]
            y = trend_data[target]
            
            # 線形回帰モデル
            model = LinearRegression()
            model.fit(X, y)
            
            # 予測精度
            y_pred = model.predict(X)
            r2 = r2_score(y, y_pred)
            mae = mean_absolute_error(y, y_pred)
            
            # トレンド情報
            slope = model.coef_[0]
            intercept = model.intercept_
            
            print(f"  線形トレンド: y = {slope:.4f}x + {intercept:.2f}")
            print(f"  R²スコア: {r2:.3f}")
            print(f"  MAE: {mae:.2f}")
            print(f"  日次変化: {slope:+.4f} ユーザー/日")
            print(f"  週次変化: {slope*7:+.3f} ユーザー/週")
            print(f"  月次変化: {slope*30:+.2f} ユーザー/月")
            
            # モデル保存
            self.trend_models[target] = {
                'model': model,
                'slope': slope,
                'intercept': intercept,
                'r2': r2,
                'mae': mae,
                'start_date': start_date
            }
            
            # トレンドの方向性
            if abs(slope) < 0.01:
                trend_direction = "横ばい"
            elif slope > 0:
                trend_direction = f"上昇傾向（+{slope*30:.1f}ユーザー/月）"
            else:
                trend_direction = f"下降傾向（{slope*30:.1f}ユーザー/月）"
            
            print(f"  トレンド方向: {trend_direction}")
            
        print("✅ トレンド分析完了")
    
    def generate_trend_forecast(self):
        """トレンドベース予測生成"""
        print("\n📊 トレンド予測生成中...")
        
        # キャンペーン期間の予測
        campaign_dates = pd.date_range(self.campaign_start, self.campaign_end, freq='D')
        forecast_df = pd.DataFrame({'sales_date': campaign_dates})
        
        targets = ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']
        
        for target in targets:
            if target in self.trend_models:
                model_info = self.trend_models[target]
                model = model_info['model']
                start_date = model_info['start_date']
                mae = model_info['mae']
                
                # キャンペーン期間の日数計算
                forecast_df['days_from_start'] = (forecast_df['sales_date'] - start_date).dt.days
                
                # 予測値計算
                X_forecast = forecast_df[['days_from_start']]
                forecast_values = model.predict(X_forecast)
                
                # 負の値を0に調整
                forecast_values = np.maximum(forecast_values, 0)
                
                # 信頼区間（MAEベース）
                forecast_lower = np.maximum(forecast_values - mae, 0)
                forecast_upper = forecast_values + mae
                
                # 結果保存
                forecast_df[f'predicted_{target}'] = forecast_values
                forecast_df[f'predicted_{target}_lower'] = forecast_lower
                forecast_df[f'predicted_{target}_upper'] = forecast_upper
                
                print(f"  {target}: 予測完了 (平均: {forecast_values.mean():.2f})")
        
        self.forecast_results = forecast_df
        print("✅ トレンド予測完了")
    
    def analyze_campaign_effect_trend(self):
        """トレンドベースキャンペーン効果分析"""
        print("\n🎯 トレンドベース効果分析中...")
        
        # 実績と予測をマージ
        campaign_analysis = self.campaign_data.merge(
            self.forecast_results, on='sales_date', how='left'
        )
        
        targets = ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']
        
        # 効果計算
        for target in targets:
            if f'predicted_{target}' in campaign_analysis.columns:
                # リフト計算
                campaign_analysis[f'{target}_lift'] = (
                    campaign_analysis[target] - campaign_analysis[f'predicted_{target}']
                )
                
                # リフト率計算
                campaign_analysis[f'{target}_lift_rate'] = (
                    campaign_analysis[f'{target}_lift'] / campaign_analysis[f'predicted_{target}'] * 100
                ).fillna(0)
                
                # 統計的有意性（予測上限を超えるか）
                campaign_analysis[f'{target}_significant'] = (
                    campaign_analysis[target] > campaign_analysis[f'predicted_{target}_upper']
                ).astype(int)
        
        self.trend_analysis = campaign_analysis
        
        # サマリー統計
        self.trend_summary = {}
        
        for target in targets:
            if f'predicted_{target}' in campaign_analysis.columns:
                actual_sum = campaign_analysis[target].sum()
                predicted_sum = campaign_analysis[f'predicted_{target}'].sum()
                lift_sum = campaign_analysis[f'{target}_lift'].sum()
                lift_rate = (lift_sum / predicted_sum * 100) if predicted_sum > 0 else 0
                significant_days = campaign_analysis[f'{target}_significant'].sum()
                
                self.trend_summary[target] = {
                    'actual': actual_sum,
                    'predicted': predicted_sum,
                    'lift': lift_sum,
                    'lift_rate': lift_rate,
                    'significant_days': significant_days,
                    'daily_avg_actual': campaign_analysis[target].mean(),
                    'daily_avg_predicted': campaign_analysis[f'predicted_{target}'].mean(),
                    'trend_info': self.trend_models[target]
                }
        
        print("✅ トレンド効果分析完了")
    
    def create_trend_visualization(self):
        """トレンド分析可視化"""
        print("\n📈 トレンド可視化作成中...")
        
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('PLAY COMME des GARCONS - Trend-based Campaign Analysis\n(3-Month Trend: Jul-Sep 17, 2025)', 
                    fontsize=16, fontweight='bold')
        
        colors = sns.color_palette("Set1", 8)
        
        # 1. 3ヶ月トレンド + 予測
        ax1 = axes[0, 0]
        
        # トレンドデータ
        ax1.plot(self.trend_data['sales_date'], self.trend_data['total_buy_uu'], 
                'o-', label='3-Month Trend Data', linewidth=2, markersize=5, color=colors[0])
        
        # トレンドライン
        trend_model = self.trend_models['total_buy_uu']['model']
        start_date = self.trend_models['total_buy_uu']['start_date']
        
        trend_dates = pd.date_range(self.trend_start, self.campaign_end, freq='D')
        trend_days = (trend_dates - start_date).days
        trend_predictions = trend_model.predict(trend_days.values.reshape(-1, 1))
        trend_predictions = np.maximum(trend_predictions, 0)
        
        ax1.plot(trend_dates, trend_predictions, '--', 
                label='Trend Line (Linear)', linewidth=2, color=colors[1], alpha=0.8)
        
        # キャンペーン期間実績
        ax1.plot(self.campaign_data['sales_date'], self.campaign_data['total_buy_uu'], 
                'o-', label='Campaign Actual', linewidth=3, markersize=8, color=colors[2])
        
        # キャンペーン期間ハイライト
        ax1.axvspan(pd.to_datetime(self.campaign_start), pd.to_datetime(self.campaign_end), 
                   alpha=0.2, color='red', label='Campaign Period')
        
        ax1.set_title('3-Month Trend Analysis', fontweight='bold')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('Total Buy UU')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # 2. キャンペーン期間詳細
        ax2 = axes[0, 1]
        
        if hasattr(self, 'trend_analysis'):
            campaign_data = self.trend_analysis
            x_pos = range(len(campaign_data))
            width = 0.35
            
            ax2.bar([x - width/2 for x in x_pos], campaign_data['predicted_total_buy_uu'], width, 
                    label='Trend Predicted', alpha=0.7, color=colors[3])
            ax2.bar([x + width/2 for x in x_pos], campaign_data['total_buy_uu'], width,
                    label='Actual', alpha=0.8, color=colors[4])
            
            # 有意性マーカー
            for i, (idx, row) in enumerate(campaign_data.iterrows()):
                if row['total_buy_uu_significant']:
                    ax2.scatter(i, row['total_buy_uu'] + 0.5, marker='*', 
                               s=100, color='gold', edgecolor='black')
            
            ax2.set_title('Campaign: Trend Prediction vs Actual', fontweight='bold')
            ax2.set_xlabel('Campaign Days')
            ax2.set_ylabel('Total Buy UU')
            ax2.set_xticks(x_pos)
            ax2.set_xticklabels([d.strftime('%m/%d') for d in campaign_data['sales_date']], rotation=45)
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        
        # 3. リフト効果サマリー
        ax3 = axes[0, 2]
        
        if hasattr(self, 'trend_summary'):
            categories = ['Total UU', 'New UU', 'Retain UU']
            lift_rates = [
                self.trend_summary['total_buy_uu']['lift_rate'],
                self.trend_summary['new_buy_uu']['lift_rate'],
                self.trend_summary['retain_buy_uu']['lift_rate']
            ]
            
            bars = ax3.bar(categories, lift_rates, 
                          color=[colors[0], colors[1], colors[2]], alpha=0.8)
            
            for bar, rate in zip(bars, lift_rates):
                height = bar.get_height()
                ax3.text(bar.get_x() + bar.get_width()/2., height + (1 if height > 0 else -2),
                        f'{rate:.1f}%', ha='center', va='bottom' if height > 0 else 'top', 
                        fontweight='bold')
            
            ax3.set_title('Trend-based Lift Effect', fontweight='bold')
            ax3.set_ylabel('Lift Rate (%)')
            ax3.axhline(y=0, color='black', linestyle='-', alpha=0.3)
            ax3.grid(True, alpha=0.3)
        
        # 4. 月別トレンド比較
        ax4 = axes[1, 0]
        
        # 月別平均の計算
        trend_data_monthly = self.trend_data.copy()
        trend_data_monthly['month'] = trend_data_monthly['sales_date'].dt.to_period('M')
        monthly_avg = trend_data_monthly.groupby('month')['total_buy_uu'].mean()
        
        campaign_avg = self.campaign_data['total_buy_uu'].mean()
        
        months = [str(m) for m in monthly_avg.index]
        values = list(monthly_avg.values) + [campaign_avg]
        months.append('Sep(Campaign)')
        
        bars = ax4.bar(months, values, color=colors[:len(values)], alpha=0.8)
        
        # キャンペーン期間を強調
        if len(bars) > 0:
            bars[-1].set_color('red')
            bars[-1].set_alpha(0.9)
        
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{value:.1f}', ha='center', va='bottom', fontweight='bold')
        
        ax4.set_title('Monthly Average Comparison', fontweight='bold')
        ax4.set_ylabel('Avg Daily Total UU')
        ax4.grid(True, alpha=0.3)
        ax4.tick_params(axis='x', rotation=45)
        
        # 5. 残差分析
        ax5 = axes[1, 1]
        
        if hasattr(self, 'trend_analysis'):
            residuals = self.trend_analysis['total_buy_uu_lift']
            x_days = range(1, len(residuals) + 1)
            
            colors_residual = ['green' if x > 0 else 'red' for x in residuals]
            bars = ax5.bar(x_days, residuals, color=colors_residual, alpha=0.7)
            
            ax5.axhline(y=0, color='black', linestyle='--', alpha=0.5)
            ax5.set_title('Daily Lift Effect (Residuals)', fontweight='bold')
            ax5.set_xlabel('Campaign Day')
            ax5.set_ylabel('Lift (Actual - Trend)')
            ax5.grid(True, alpha=0.3)
            
            # 累積効果
            cumulative_lift = np.cumsum(residuals)
            ax5_twin = ax5.twinx()
            ax5_twin.plot(x_days, cumulative_lift, 'o-', color='purple', linewidth=2, alpha=0.7)
            ax5_twin.set_ylabel('Cumulative Lift', color='purple')
        
        # 6. トレンド予測精度
        ax6 = axes[1, 2]
        
        # 学習データでの予測精度表示
        if hasattr(self, 'trend_models'):
            target = 'total_buy_uu'
            model_info = self.trend_models[target]
            
            # 実際 vs 予測のプロット
            trend_data = self.trend_data.copy()
            start_date = model_info['start_date']
            trend_data['days_from_start'] = (trend_data['sales_date'] - start_date).dt.days
            
            X = trend_data[['days_from_start']]
            y_actual = trend_data[target]
            y_pred = model_info['model'].predict(X)
            
            ax6.scatter(y_actual, y_pred, alpha=0.6, color=colors[5], s=50)
            
            # 完全予測ライン
            min_val = min(y_actual.min(), y_pred.min())
            max_val = max(y_actual.max(), y_pred.max())
            ax6.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, alpha=0.8)
            
            ax6.set_title('Trend Model Accuracy', fontweight='bold')
            ax6.set_xlabel('Actual Total UU')
            ax6.set_ylabel('Predicted Total UU')
            ax6.grid(True, alpha=0.3)
            
            # R²スコアを表示
            r2 = model_info['r2']
            ax6.text(0.05, 0.95, f'R² = {r2:.3f}', transform=ax6.transAxes, 
                    fontsize=12, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        
        plt.tight_layout()
        plt.savefig('play_trend_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ 可視化完了: play_trend_analysis.png")
    
    def print_trend_results(self):
        """トレンド分析結果表示"""
        print("\n" + "="*100)
        print("🎯 PLAY COMME des GARCONS - 3ヶ月トレンド分析結果")
        print("="*100)
        
        print(f"\n📋 分析手法: 直近3ヶ月線形トレンド分析")
        print(f"📅 トレンド期間: {self.trend_start} - {self.trend_end}")
        print(f"🎯 評価期間: {self.campaign_start} - {self.campaign_end}")
        print(f"📊 データ特性: 直近{len(self.trend_data)}件の実績ベース")
        
        if hasattr(self, 'trend_summary'):
            
            print(f"\n📊 【トレンドベース総合分析】")
            total_result = self.trend_summary['total_buy_uu']
            trend_info = total_result['trend_info']
            
            print(f"  実績UU: {total_result['actual']:,} ユーザー")
            print(f"  トレンド予測UU: {total_result['predicted']:.1f} ユーザー")
            print(f"  リフト効果: {total_result['lift']:+.1f} ユーザー")
            print(f"  リフト率: {total_result['lift_rate']:+.1f}%")
            print(f"  統計的有意日数: {total_result['significant_days']}/10日")
            print(f"  日平均実績: {total_result['daily_avg_actual']:.1f} ユーザー/日")
            print(f"  日平均予測: {total_result['daily_avg_predicted']:.1f} ユーザー/日")
            
            print(f"\n📈 【3ヶ月トレンド情報】")
            print(f"  トレンド方程式: y = {trend_info['slope']:.4f}x + {trend_info['intercept']:.2f}")
            print(f"  日次変化率: {trend_info['slope']:+.4f} ユーザー/日")
            print(f"  予測精度: R² = {trend_info['r2']:.3f}")
            print(f"  予測誤差: MAE = {trend_info['mae']:.2f}")
            
            print(f"\n👥 【ユーザータイプ別効果】")
            new_result = self.trend_summary['new_buy_uu']
            retain_result = self.trend_summary['retain_buy_uu']
            
            print(f"  新規UU効果: {new_result['lift']:+.1f} ユーザー ({new_result['lift_rate']:+.1f}%)")
            print(f"  既存UU効果: {retain_result['lift']:+.1f} ユーザー ({retain_result['lift_rate']:+.1f}%)")
            
            # 効果評価
            overall_lift = total_result['lift_rate']
            overall_significance = (total_result['significant_days'] + new_result['significant_days'] + retain_result['significant_days']) / 30
            
            print(f"\n💡 【トレンド分析結論】")
            
            if overall_lift > 30:
                effect_assessment = "非常に強いキャンペーン効果"
                recommendation = "大成功。積極的な横展開を推奨"
            elif overall_lift > 15:
                effect_assessment = "強いキャンペーン効果"
                recommendation = "成功。効果要因の分析と継続実施を推奨"
            elif overall_lift > 5:
                effect_assessment = "中程度のキャンペーン効果"
                recommendation = "一定効果あり。最適化して継続を推奨"
            elif overall_lift > 0:
                effect_assessment = "軽微なキャンペーン効果"
                recommendation = "限定的効果。改善策の検討を推奨"
            else:
                effect_assessment = "キャンペーン効果なし"
                recommendation = "効果不十分。戦略の抜本見直しを推奨"
            
            confidence = "高" if overall_significance > 0.5 else "中" if overall_significance > 0.3 else "低"
            
            print(f"  効果評価: {effect_assessment}")
            print(f"  統計的信頼性: {confidence} ({overall_significance*100:.0f}%)")
            print(f"  推奨アクション: {recommendation}")
            
            print(f"\n🔬 【トレンド分析の優位性】")
            print(f"  ✅ 現実的なベースライン（直近3ヶ月）")
            print(f"  ✅ シンプルで解釈しやすい手法")
            print(f"  ✅ データ量に適した分析")
            print(f"  ✅ 実務での意思決定に適用可能")
        
        return self.trend_summary if hasattr(self, 'trend_summary') else {}
    
    def generate_future_arima_plan(self):
        """将来のARIMA分析計画"""
        print("\n🔮 将来のARIMA分析計画...")
        
        current_data_points = len(self.data)
        
        # 1年後のデータ量予測
        days_per_month = 30
        months_to_add = 12
        future_data_points = current_data_points + (days_per_month * months_to_add)
        
        arima_plan = {
            'timeline': '2026年10月頃（1年後）',
            'expected_data_points': future_data_points,
            'recommended_models': [
                'ARIMA(p,d,q) - 基本時系列モデル',
                'SARIMA(p,d,q)(P,D,Q,s) - 季節性考慮',
                'ARIMAX - 外部変数含む',
                'Vector Autoregression (VAR) - 多変量時系列'
            ],
            'external_variables': [
                'マーケティング施策フラグ',
                'キャンペーン予算額',
                '競合他社動向',
                '季節性要因',
                '経済指標',
                '商品カテゴリ別トレンド'
            ],
            'advanced_techniques': [
                'Dynamic Factor Models',
                'State Space Models',
                'Machine Learning + ARIMA (Hybrid)',
                'Bayesian Structural Time Series'
            ]
        }
        
        self.future_plan = arima_plan
        
        print(f"  実施時期: {arima_plan['timeline']}")
        print(f"  予想データ量: {arima_plan['expected_data_points']}件")
        print(f"  推奨モデル数: {len(arima_plan['recommended_models'])}種類")
        print(f"  外部変数候補: {len(arima_plan['external_variables'])}個")
        
        return arima_plan
    
    def run_complete_trend_analysis(self, filepath):
        """完全トレンド分析実行"""
        print("🚀 PLAY COMME des GARCONS 完全トレンド分析開始")
        print("="*100)
        
        # 1. データ準備
        self.load_and_prepare_data(filepath)
        
        # 2. 3ヶ月トレンド分析
        self.analyze_three_month_trend()
        
        # 3. トレンド予測
        self.generate_trend_forecast()
        
        # 4. キャンペーン効果分析
        self.analyze_campaign_effect_trend()
        
        # 5. 結果表示
        results = self.print_trend_results()
        
        # 6. 将来計画
        future_plan = self.generate_future_arima_plan()
        
        # 7. 可視化
        self.create_trend_visualization()
        
        print("\n🎉 完全トレンド分析完了！")
        return results, future_plan

# 実行
if __name__ == "__main__":
    analyzer = PlayTrendAnalyzer()
    results, future_plan = analyzer.run_complete_trend_analysis('play分析 - シート1.csv')