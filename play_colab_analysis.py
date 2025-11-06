#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PLAY COMME des GARCONS キャンペーン効果分析 - Google Colab版
値引きクーポンキャンペーン（2025年9月19日-28日）の効果測定

高度な統計分析とビジュアライゼーションを含む完全版
Google Colabで実行してください
"""

# ライブラリのインストール（Colabで実行）
# !pip install scikit-learn matplotlib seaborn pandas numpy

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import cross_val_score, TimeSeriesSplit
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings('ignore')

# 日本語フォント設定（Colab用）
plt.rcParams['font.family'] = 'DejaVu Sans'
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 12)

class PlayAdvancedAnalyzer:
    def __init__(self):
        """高度分析クラスの初期化"""
        self.data = None
        self.training_data = None
        self.campaign_data = None
        self.models = {}
        self.model_scores = {}
        self.campaign_start = '2025-09-19'
        self.campaign_end = '2025-09-28'
        
    def load_data_from_colab(self):
        """Google Colabでのデータ読み込み"""
        print("📊 データ読み込み中...")
        
        # CSVデータを直接定義（Colabで簡単に実行できるように）
        data_text = """sales_date,total_buy_uu,new_buy_uu,retain_buy_uu
2024-07-01,2,1,1
2024-07-02,3,0,3
2024-07-07,1,0,1
2024-07-13,1,0,1
2024-07-16,1,0,1
2024-07-22,2,0,2
2024-08-08,1,1,0
2024-08-09,2,1,1
2024-08-12,2,0,2
2024-08-15,2,0,2
2024-08-25,1,1,0
2024-08-29,1,0,1
2024-08-31,1,0,1
2024-09-02,1,1,0
2024-09-05,1,1,0
2024-09-25,1,1,0
2024-09-27,1,0,1
2024-09-29,1,0,1
2024-10-14,1,0,1
2024-10-19,1,0,1
2024-10-23,1,0,1
2024-11-03,1,0,1
2024-11-06,1,0,1
2024-11-12,1,0,1
2024-11-21,1,0,1
2024-11-22,1,0,1
2024-11-27,1,1,0
2024-12-13,1,0,1
2024-12-27,1,0,1
2024-12-29,1,0,1
2025-01-06,1,0,1
2025-01-11,1,0,1
2025-01-21,1,1,0
2025-01-23,1,0,1
2025-02-13,1,0,1
2025-02-16,1,0,1
2025-02-17,2,0,2
2025-02-19,3,0,3
2025-02-28,1,0,1
2025-03-15,1,0,1
2025-03-19,1,0,1
2025-03-22,1,0,1
2025-03-30,4,1,3
2025-04-01,1,1,0
2025-04-03,2,1,1
2025-04-04,2,0,2
2025-04-05,2,1,1
2025-04-06,5,1,4
2025-04-07,1,0,1
2025-04-08,1,0,1
2025-04-09,3,0,3
2025-04-10,1,1,0
2025-04-11,2,0,2
2025-04-13,2,0,2
2025-04-14,4,2,2
2025-04-15,1,0,1
2025-04-16,6,4,2
2025-04-17,4,1,3
2025-04-18,6,0,6
2025-04-19,1,1,0
2025-04-20,13,2,11
2025-04-21,3,0,3
2025-04-22,4,2,2
2025-04-23,5,3,2
2025-04-24,6,1,5
2025-04-25,9,2,7
2025-04-26,4,0,4
2025-04-27,7,1,6
2025-04-28,10,3,7
2025-04-29,10,2,8
2025-04-30,7,3,4
2025-05-01,2,0,2
2025-05-02,17,4,13
2025-05-03,12,3,9
2025-05-04,16,5,11
2025-05-05,13,3,10
2025-05-06,11,2,9
2025-05-07,11,2,9
2025-05-08,6,3,3
2025-05-09,11,2,9
2025-05-10,14,4,10
2025-05-11,17,4,13
2025-05-12,17,2,15
2025-05-13,12,4,8
2025-05-14,7,1,6
2025-05-15,11,6,5
2025-05-16,10,3,7
2025-05-17,5,0,5
2025-05-18,9,2,7
2025-05-19,12,2,10
2025-05-20,8,2,6
2025-05-21,7,1,6
2025-05-22,5,2,3
2025-05-27,1,0,1
2025-05-29,1,0,1
2025-05-30,1,0,1
2025-06-04,1,0,1
2025-06-05,2,0,2
2025-06-08,1,0,1
2025-06-10,1,0,1
2025-06-11,1,0,1
2025-06-12,1,0,1
2025-06-13,2,0,2
2025-06-14,1,0,1
2025-06-15,1,0,1
2025-06-20,1,1,0
2025-06-24,1,0,1
2025-06-25,1,0,1
2025-06-26,1,1,0
2025-07-01,4,2,2
2025-07-02,11,5,6
2025-07-03,6,2,4
2025-07-04,7,1,6
2025-07-05,2,1,1
2025-07-06,2,0,2
2025-07-07,2,0,2
2025-07-08,3,0,3
2025-07-09,1,0,1
2025-07-10,5,1,4
2025-07-11,2,1,1
2025-07-13,2,1,1
2025-07-14,2,1,1
2025-07-15,6,0,6
2025-07-16,2,1,1
2025-07-17,3,1,2
2025-07-18,2,0,2
2025-07-19,5,2,3
2025-07-20,2,0,2
2025-07-21,1,0,1
2025-07-22,1,0,1
2025-07-24,6,4,2
2025-07-25,3,2,1
2025-07-26,4,1,3
2025-07-27,8,1,7
2025-07-28,4,1,3
2025-07-29,2,0,2
2025-07-30,1,0,1
2025-07-31,8,2,6
2025-08-01,14,5,9
2025-08-02,16,2,14
2025-08-03,8,1,7
2025-08-04,7,2,5
2025-08-05,11,2,9
2025-08-06,4,1,3
2025-08-07,3,2,1
2025-08-08,5,2,3
2025-08-09,7,2,5
2025-08-10,4,2,2
2025-08-11,10,3,7
2025-08-12,6,0,6
2025-08-13,7,5,2
2025-08-14,8,2,6
2025-08-15,8,4,4
2025-08-16,10,2,8
2025-08-17,10,2,8
2025-08-18,9,4,5
2025-08-19,9,4,5
2025-08-20,6,2,4
2025-08-21,3,0,3
2025-08-22,3,2,1
2025-08-23,5,2,3
2025-08-24,7,1,6
2025-08-25,13,2,11
2025-08-26,11,2,9
2025-08-27,7,4,3
2025-08-28,11,3,8
2025-08-29,10,4,6
2025-08-30,8,1,7
2025-08-31,12,4,8
2025-09-01,18,6,12
2025-09-02,7,2,5
2025-09-03,4,0,4
2025-09-04,6,1,5
2025-09-05,4,0,4
2025-09-06,11,5,6
2025-09-07,8,1,7
2025-09-08,7,3,4
2025-09-09,6,2,4
2025-09-10,1,0,1
2025-09-11,7,0,7
2025-09-12,5,1,4
2025-09-13,9,3,6
2025-09-14,6,2,4
2025-09-15,4,1,3
2025-09-16,4,2,2
2025-09-17,4,2,2
2025-09-18,10,2,8
2025-09-19,5,1,4
2025-09-20,14,2,12
2025-09-21,11,1,10
2025-09-22,8,1,7
2025-09-23,11,2,9
2025-09-24,21,5,16
2025-09-25,10,1,9
2025-09-26,10,1,9
2025-09-27,9,3,6
2025-09-28,14,3,11"""
        
        # StringIOを使ってCSVデータを読み込み
        from io import StringIO
        self.data = pd.read_csv(StringIO(data_text))
        self.data['sales_date'] = pd.to_datetime(self.data['sales_date'])
        
        # データ概要表示
        print(f"データ期間: {self.data['sales_date'].min()} - {self.data['sales_date'].max()}")
        print(f"総レコード数: {len(self.data)}")
        print(f"総UU合計: {self.data['total_buy_uu'].sum():,}")
        print(f"新規UU合計: {self.data['new_buy_uu'].sum():,}")
        print(f"既存UU合計: {self.data['retain_buy_uu'].sum():,}")
        
    def advanced_feature_engineering(self, df):
        """高度な特徴量エンジニアリング"""
        df = df.copy()
        df = df.sort_values('sales_date').reset_index(drop=True)
        
        # 基本的な時系列特徴量
        df['day_of_year'] = df['sales_date'].dt.dayofyear
        df['month'] = df['sales_date'].dt.month
        df['day_of_week'] = df['sales_date'].dt.dayofweek
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        df['is_month_end'] = (df['sales_date'].dt.day >= 25).astype(int)
        df['is_month_start'] = (df['sales_date'].dt.day <= 7).astype(int)
        
        # 時系列トレンド（開始日からの日数）
        start_date = df['sales_date'].min()
        df['days_from_start'] = (df['sales_date'] - start_date).dt.days
        
        # 季節性特徴量（三角関数）
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        df['dow_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['dow_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        df['doy_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
        df['doy_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
        
        # 移動平均特徴量（複数期間）
        for window in [3, 7, 14, 30]:
            df[f'total_uu_ma{window}'] = df['total_buy_uu'].rolling(window=window, min_periods=1).mean()
            df[f'new_uu_ma{window}'] = df['new_buy_uu'].rolling(window=window, min_periods=1).mean()
            df[f'retain_uu_ma{window}'] = df['retain_buy_uu'].rolling(window=window, min_periods=1).mean()
        
        # ラグ特徴量
        for lag in [1, 3, 7, 14]:
            df[f'total_uu_lag{lag}'] = df['total_buy_uu'].shift(lag).fillna(0)
            df[f'new_uu_lag{lag}'] = df['new_buy_uu'].shift(lag).fillna(0)
            df[f'retain_uu_lag{lag}'] = df['retain_buy_uu'].shift(lag).fillna(0)
        
        # 変化率特徴量
        for period in [7, 14, 30]:
            df[f'total_uu_pct_change_{period}d'] = df['total_buy_uu'].pct_change(periods=period).fillna(0)
            df[f'new_uu_pct_change_{period}d'] = df['new_buy_uu'].pct_change(periods=period).fillna(0)
        
        # 累積特徴量
        df['total_uu_cumsum'] = df['total_buy_uu'].cumsum()
        df['new_uu_cumsum'] = df['new_buy_uu'].cumsum()
        
        # ボラティリティ特徴量
        for window in [7, 14, 30]:
            df[f'total_uu_volatility_{window}d'] = df['total_buy_uu'].rolling(window=window).std().fillna(0)
            df[f'new_uu_volatility_{window}d'] = df['new_buy_uu'].rolling(window=window).std().fillna(0)
        
        return df
    
    def split_data(self):
        """データ分割"""
        training_end = pd.to_datetime('2025-08-31')
        campaign_start = pd.to_datetime(self.campaign_start)
        campaign_end = pd.to_datetime(self.campaign_end)
        
        # 学習データ：2024年7月-2025年8月
        self.training_data = self.data[self.data['sales_date'] <= training_end].copy()
        
        # キャンペーン期間データ：2025年9月19日-28日
        self.campaign_data = self.data[
            (self.data['sales_date'] >= campaign_start) & 
            (self.data['sales_date'] <= campaign_end)
        ].copy()
        
        # 2025年9月全体
        self.sep_2025_data = self.data[
            (self.data['sales_date'] >= pd.to_datetime('2025-09-01')) &
            (self.data['sales_date'] <= pd.to_datetime('2025-09-30'))
        ].copy()
        
        print(f"\n📈 学習データ期間: {self.training_data['sales_date'].min()} - {self.training_data['sales_date'].max()}")
        print(f"📈 学習データ件数: {len(self.training_data)}")
        print(f"🎯 キャンペーン期間データ件数: {len(self.campaign_data)}")
        
    def build_advanced_models(self):
        """複数の高度な機械学習モデル構築"""
        print("\n🤖 高度な機械学習モデル構築中...")
        
        # 特徴量準備
        training_features = self.advanced_feature_engineering(self.training_data)
        
        # 特徴量選択（重要な特徴量のみ）
        feature_cols = [
            'days_from_start', 'month_sin', 'month_cos', 'dow_sin', 'dow_cos',
            'is_weekend', 'is_month_end', 'is_month_start',
            'total_uu_ma3', 'total_uu_ma7', 'total_uu_ma14',
            'new_uu_ma3', 'new_uu_ma7', 'retain_uu_ma7',
            'total_uu_lag1', 'total_uu_lag7', 'new_uu_lag7',
            'total_uu_pct_change_7d', 'total_uu_volatility_7d'
        ]
        
        X_train = training_features[feature_cols].fillna(0)
        
        # 各指標と各モデルの組み合わせで学習
        model_types = {
            'linear': LinearRegression(),
            'ridge': Ridge(alpha=1.0),
            'lasso': Lasso(alpha=0.1),
            'polynomial': Pipeline([
                ('scaler', StandardScaler()),
                ('poly', PolynomialFeatures(degree=2, interaction_only=True)),
                ('linear', Ridge(alpha=1.0))
            ]),
            'random_forest': RandomForestRegressor(n_estimators=100, random_state=42)
        }
        
        targets = ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']
        
        for target in targets:
            y_train = training_features[target]
            
            self.models[target] = {}
            self.model_scores[target] = {}
            
            best_score = -np.inf
            best_model = None
            
            for model_name, model in model_types.items():
                try:
                    # 時系列クロスバリデーション
                    tscv = TimeSeriesSplit(n_splits=3)
                    cv_scores = cross_val_score(model, X_train, y_train, 
                                              cv=tscv, scoring='r2')
                    
                    # 全データで学習
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_train)
                    
                    # スコア計算
                    r2 = r2_score(y_train, y_pred)
                    mae = mean_absolute_error(y_train, y_pred)
                    rmse = np.sqrt(mean_squared_error(y_train, y_pred))
                    cv_mean = cv_scores.mean()
                    
                    self.models[target][model_name] = model
                    self.model_scores[target][model_name] = {
                        'r2': r2,
                        'mae': mae,
                        'rmse': rmse,
                        'cv_r2': cv_mean,
                        'cv_std': cv_scores.std()
                    }
                    
                    # ベストモデル選択（CV R²基準）
                    if cv_mean > best_score:
                        best_score = cv_mean
                        best_model = model_name
                        
                except Exception as e:
                    print(f"    {target} - {model_name}: エラー ({str(e)})")
                    continue
            
            # ベストモデルを保存
            if best_model:
                self.models[target]['best'] = self.models[target][best_model]
                print(f"  {target}: ベストモデル = {best_model} (CV R² = {best_score:.3f})")
            
        print("✅ モデル構築完了")
        
    def simulate_september_advanced(self):
        """高度なモデルによる9月予測"""
        print("\n📊 高度モデルによる9月予測中...")
        
        # 9月全期間の日付範囲作成
        sep_dates = pd.date_range('2025-09-01', '2025-09-30', freq='D')
        baseline_df = pd.DataFrame({'sales_date': sep_dates})
        
        # 学習データと結合して特徴量計算のベースを作成
        combined_data = pd.concat([self.training_data, baseline_df], ignore_index=True)
        combined_data = combined_data.sort_values('sales_date')
        
        # 特徴量準備
        baseline_features = self.advanced_feature_engineering(combined_data)
        
        # 9月分のみ抽出
        sep_features = baseline_features[baseline_features['sales_date'].isin(sep_dates)].copy()
        
        feature_cols = [
            'days_from_start', 'month_sin', 'month_cos', 'dow_sin', 'dow_cos',
            'is_weekend', 'is_month_end', 'is_month_start',
            'total_uu_ma3', 'total_uu_ma7', 'total_uu_ma14',
            'new_uu_ma3', 'new_uu_ma7', 'retain_uu_ma7',
            'total_uu_lag1', 'total_uu_lag7', 'new_uu_lag7',
            'total_uu_pct_change_7d', 'total_uu_volatility_7d'
        ]
        
        X_baseline = sep_features[feature_cols].fillna(method='bfill').fillna(0)
        
        # 各指標の予測（ベストモデル使用）
        baseline_predictions = {}
        prediction_intervals = {}
        
        for target in ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']:
            if 'best' in self.models[target]:
                # ベストモデルで予測
                predictions = self.models[target]['best'].predict(X_baseline)
                predictions = np.maximum(predictions, 0)  # 負の値を0に調整
                
                baseline_predictions[target] = predictions
                
                # 複数モデルでの予測区間計算
                all_predictions = []
                for model_name, model in self.models[target].items():
                    if model_name != 'best':
                        try:
                            pred = model.predict(X_baseline)
                            pred = np.maximum(pred, 0)
                            all_predictions.append(pred)
                        except:
                            continue
                
                if all_predictions:
                    all_predictions = np.array(all_predictions)
                    lower_bound = np.percentile(all_predictions, 25, axis=0)
                    upper_bound = np.percentile(all_predictions, 75, axis=0)
                    prediction_intervals[target] = (lower_bound, upper_bound)
                else:
                    prediction_intervals[target] = (predictions * 0.8, predictions * 1.2)
        
        # 結果保存
        self.baseline_september = baseline_df.copy()
        for target in ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']:
            if target in baseline_predictions:
                self.baseline_september[f'predicted_{target}'] = baseline_predictions[target]
                lower, upper = prediction_intervals[target]
                self.baseline_september[f'predicted_{target}_lower'] = lower
                self.baseline_september[f'predicted_{target}_upper'] = upper
        
        # キャンペーン期間のベースライン抽出
        campaign_start = pd.to_datetime(self.campaign_start)
        campaign_end = pd.to_datetime(self.campaign_end)
        
        self.baseline_campaign = self.baseline_september[
            (self.baseline_september['sales_date'] >= campaign_start) &
            (self.baseline_september['sales_date'] <= campaign_end)
        ].copy()
        
        print("✅ 高度予測完了")
        
    def comprehensive_campaign_analysis(self):
        """包括的キャンペーン効果分析"""
        print("\n🎯 包括的キャンペーン効果分析中...")
        
        # 実績データとベースライン予測をマージ
        merge_cols = ['sales_date', 'predicted_total_buy_uu', 'predicted_new_buy_uu', 'predicted_retain_buy_uu',
                     'predicted_total_buy_uu_lower', 'predicted_total_buy_uu_upper',
                     'predicted_new_buy_uu_lower', 'predicted_new_buy_uu_upper',
                     'predicted_retain_buy_uu_lower', 'predicted_retain_buy_uu_upper']
        
        campaign_analysis = self.campaign_data.merge(
            self.baseline_campaign[merge_cols], on='sales_date', how='left'
        )
        
        # 効果計算
        campaign_analysis['total_uu_lift'] = campaign_analysis['total_buy_uu'] - campaign_analysis['predicted_total_buy_uu']
        campaign_analysis['new_uu_lift'] = campaign_analysis['new_buy_uu'] - campaign_analysis['predicted_new_buy_uu']
        campaign_analysis['retain_uu_lift'] = campaign_analysis['retain_buy_uu'] - campaign_analysis['predicted_retain_buy_uu']
        
        # 信頼区間との比較
        campaign_analysis['total_uu_significant'] = (
            campaign_analysis['total_buy_uu'] > campaign_analysis['predicted_total_buy_uu_upper']
        ).astype(int)
        campaign_analysis['new_uu_significant'] = (
            campaign_analysis['new_buy_uu'] > campaign_analysis['predicted_new_buy_uu_upper']
        ).astype(int)
        campaign_analysis['retain_uu_significant'] = (
            campaign_analysis['retain_buy_uu'] > campaign_analysis['predicted_retain_buy_uu_upper']
        ).astype(int)
        
        # リフト率計算
        for metric in ['total', 'new', 'retain']:
            predicted_col = f'predicted_{metric}_buy_uu'
            lift_col = f'{metric}_uu_lift'
            lift_rate_col = f'{metric}_uu_lift_rate'
            
            campaign_analysis[lift_rate_col] = (
                campaign_analysis[lift_col] / campaign_analysis[predicted_col] * 100
            ).fillna(0)
        
        self.campaign_analysis = campaign_analysis
        
        # 詳細統計
        self.detailed_summary = {
            'period': f"{self.campaign_start} to {self.campaign_end}",
            'days': len(campaign_analysis),
            'total_metrics': {
                'actual': campaign_analysis['total_buy_uu'].sum(),
                'predicted': campaign_analysis['predicted_total_buy_uu'].sum(),
                'lift': campaign_analysis['total_uu_lift'].sum(),
                'lift_rate': campaign_analysis['total_uu_lift'].sum() / campaign_analysis['predicted_total_buy_uu'].sum() * 100,
                'significant_days': campaign_analysis['total_uu_significant'].sum(),
                'avg_daily': campaign_analysis['total_buy_uu'].mean(),
                'max_daily': campaign_analysis['total_buy_uu'].max(),
                'min_daily': campaign_analysis['total_buy_uu'].min()
            },
            'new_metrics': {
                'actual': campaign_analysis['new_buy_uu'].sum(),
                'predicted': campaign_analysis['predicted_new_buy_uu'].sum(),
                'lift': campaign_analysis['new_uu_lift'].sum(),
                'lift_rate': campaign_analysis['new_uu_lift'].sum() / campaign_analysis['predicted_new_buy_uu'].sum() * 100,
                'significant_days': campaign_analysis['new_uu_significant'].sum(),
                'avg_daily': campaign_analysis['new_buy_uu'].mean(),
                'max_daily': campaign_analysis['new_buy_uu'].max()
            },
            'retain_metrics': {
                'actual': campaign_analysis['retain_buy_uu'].sum(),
                'predicted': campaign_analysis['predicted_retain_buy_uu'].sum(),
                'lift': campaign_analysis['retain_uu_lift'].sum(),
                'lift_rate': campaign_analysis['retain_uu_lift'].sum() / campaign_analysis['predicted_retain_buy_uu'].sum() * 100,
                'significant_days': campaign_analysis['retain_uu_significant'].sum(),
                'avg_daily': campaign_analysis['retain_buy_uu'].mean(),
                'max_daily': campaign_analysis['retain_buy_uu'].max()
            }
        }
        
        print("✅ 包括的分析完了")
        
    def create_advanced_visualization(self):
        """高度な可視化"""
        print("\n📈 高度可視化作成中...")
        
        # 大きなフィギュアサイズで複数のサブプロット
        fig = plt.figure(figsize=(20, 24))
        gs = fig.add_gridspec(4, 3, hspace=0.3, wspace=0.3)
        
        # カラーパレット
        colors = sns.color_palette("husl", 8)
        
        # 1. 時系列トレンド（全期間）with 信頼区間
        ax1 = fig.add_subplot(gs[0, :])
        sep_data = self.sep_2025_data
        baseline_sep = self.baseline_september
        
        # 実績データ
        ax1.plot(sep_data['sales_date'], sep_data['total_buy_uu'], 'o-', 
                label='Actual', linewidth=3, markersize=8, color=colors[0])
        
        # 予測データ
        ax1.plot(baseline_sep['sales_date'], baseline_sep['predicted_total_buy_uu'], '--', 
                label='Predicted (ML Model)', linewidth=3, alpha=0.8, color=colors[1])
        
        # 信頼区間
        ax1.fill_between(baseline_sep['sales_date'], 
                        baseline_sep['predicted_total_buy_uu_lower'],
                        baseline_sep['predicted_total_buy_uu_upper'],
                        alpha=0.2, color=colors[1], label='Prediction Interval')
        
        # キャンペーン期間をハイライト
        campaign_start = pd.to_datetime(self.campaign_start)
        campaign_end = pd.to_datetime(self.campaign_end)
        ax1.axvspan(campaign_start, campaign_end, alpha=0.3, color='red', label='Campaign Period')
        
        ax1.set_title('Total Buy UU - Advanced ML Prediction vs Actual (Sep 2025)', 
                     fontsize=16, fontweight='bold')
        ax1.set_xlabel('Date', fontsize=12)
        ax1.set_ylabel('Total Buy UU', fontsize=12)
        ax1.legend(fontsize=11)
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # 2. キャンペーン期間の日次効果（詳細）
        ax2 = fig.add_subplot(gs[1, 0])
        campaign_data = self.campaign_analysis
        
        x_pos = range(len(campaign_data))
        width = 0.25
        
        # 予測区間を含むバープロット
        ax2.bar([x - width for x in x_pos], campaign_data['predicted_total_buy_uu'], width, 
                label='Predicted', alpha=0.7, color=colors[2])
        ax2.bar(x_pos, campaign_data['total_buy_uu'], width,
                label='Actual', alpha=0.8, color=colors[3])
        ax2.bar([x + width for x in x_pos], campaign_data['total_uu_lift'], width,
                label='Lift Effect', alpha=0.8, color=colors[4])
        
        # 有意性マーカー
        for i, (idx, row) in enumerate(campaign_data.iterrows()):
            if row['total_uu_significant']:
                ax2.scatter(i, row['total_buy_uu'] + 1, marker='*', 
                           s=100, color='gold', edgecolor='black')
        
        ax2.set_title('Daily Campaign Effect Analysis', fontweight='bold', fontsize=14)
        ax2.set_xlabel('Campaign Days')
        ax2.set_ylabel('Total Buy UU')
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels([d.strftime('%m/%d') for d in campaign_data['sales_date']], rotation=45)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. 新規 vs 既存ユーザー効果（積み上げ）
        ax3 = fig.add_subplot(gs[1, 1])
        
        categories = ['Predicted', 'Actual']
        new_values = [self.detailed_summary['new_metrics']['predicted'], 
                     self.detailed_summary['new_metrics']['actual']]
        retain_values = [self.detailed_summary['retain_metrics']['predicted'], 
                        self.detailed_summary['retain_metrics']['actual']]
        
        x_pos = range(len(categories))
        ax3.bar(x_pos, new_values, label='New Users', alpha=0.8, color=colors[5])
        ax3.bar(x_pos, retain_values, bottom=new_values, label='Retain Users', alpha=0.8, color=colors[6])
        
        ax3.set_title('Campaign Effect: User Type Breakdown', fontweight='bold', fontsize=14)
        ax3.set_xlabel('Metrics')
        ax3.set_ylabel('Total UU (Campaign Period)')
        ax3.set_xticks(x_pos)
        ax3.set_xticklabels(categories)
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. リフト効果サマリー（改良版）
        ax4 = fig.add_subplot(gs[1, 2])
        
        lift_categories = ['Total UU', 'New UU', 'Retain UU']
        lift_rates = [
            self.detailed_summary['total_metrics']['lift_rate'],
            self.detailed_summary['new_metrics']['lift_rate'],
            self.detailed_summary['retain_metrics']['lift_rate']
        ]
        
        bars = ax4.bar(lift_categories, lift_rates, 
                      color=[colors[0], colors[1], colors[2]], alpha=0.8)
        
        # バーの上に数値と有意性表示
        for bar, rate, category in zip(bars, lift_rates, lift_categories):
            height = bar.get_height()
            metric_key = category.lower().replace(' ', '_').replace('uu', 'metrics')
            significant_days = self.detailed_summary[metric_key]['significant_days']
            
            ax4.text(bar.get_x() + bar.get_width()/2., height + 5,
                    f'{rate:.1f}%\n({significant_days}/10 days*)', 
                    ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        ax4.set_title('Campaign Lift Effect with Statistical Significance', fontweight='bold', fontsize=14)
        ax4.set_xlabel('Metrics')
        ax4.set_ylabel('Lift Rate (%)')
        ax4.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax4.grid(True, alpha=0.3)
        ax4.text(0.02, 0.98, '* Days with statistically significant effect', 
                transform=ax4.transAxes, fontsize=8, verticalalignment='top')
        
        # 5. モデル性能比較
        ax5 = fig.add_subplot(gs[2, 0])
        
        model_names = []
        r2_scores = []
        targets = ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']
        
        for target in targets:
            for model_name, scores in self.model_scores[target].items():
                if model_name != 'best':
                    model_names.append(f"{target.split('_')[0].title()}\n{model_name}")
                    r2_scores.append(scores['cv_r2'])
        
        y_pos = range(len(model_names))
        bars = ax5.barh(y_pos, r2_scores, color=colors[:len(model_names)])
        
        ax5.set_title('Model Performance Comparison (CV R²)', fontweight='bold', fontsize=14)
        ax5.set_xlabel('Cross-Validation R² Score')
        ax5.set_yticks(y_pos)
        ax5.set_yticklabels(model_names, fontsize=9)
        ax5.grid(True, alpha=0.3)
        
        # 6. 残差分析
        ax6 = fig.add_subplot(gs[2, 1])
        
        # キャンペーン期間の残差
        residuals_total = campaign_data['total_uu_lift']
        residuals_new = campaign_data['new_uu_lift']
        residuals_retain = campaign_data['retain_uu_lift']
        
        x_days = range(1, len(campaign_data) + 1)
        ax6.scatter(x_days, residuals_total, label='Total UU Residuals', alpha=0.7, s=60, color=colors[0])
        ax6.scatter(x_days, residuals_new, label='New UU Residuals', alpha=0.7, s=60, color=colors[1])
        ax6.scatter(x_days, residuals_retain, label='Retain UU Residuals', alpha=0.7, s=60, color=colors[2])
        
        ax6.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax6.set_title('Campaign Period Residuals Analysis', fontweight='bold', fontsize=14)
        ax6.set_xlabel('Campaign Day')
        ax6.set_ylabel('Residuals (Actual - Predicted)')
        ax6.legend()
        ax6.grid(True, alpha=0.3)
        
        # 7. 累積効果分析
        ax7 = fig.add_subplot(gs[2, 2])
        
        cumulative_lift = np.cumsum(campaign_data['total_uu_lift'])
        cumulative_new_lift = np.cumsum(campaign_data['new_uu_lift'])
        cumulative_retain_lift = np.cumsum(campaign_data['retain_uu_lift'])
        
        ax7.plot(x_days, cumulative_lift, 'o-', label='Total Cumulative Lift', 
                linewidth=3, markersize=6, color=colors[0])
        ax7.plot(x_days, cumulative_new_lift, 's-', label='New User Cumulative Lift', 
                linewidth=2, markersize=5, color=colors[1])
        ax7.plot(x_days, cumulative_retain_lift, '^-', label='Retain User Cumulative Lift', 
                linewidth=2, markersize=5, color=colors[2])
        
        ax7.set_title('Cumulative Campaign Effect', fontweight='bold', fontsize=14)
        ax7.set_xlabel('Campaign Day')
        ax7.set_ylabel('Cumulative Lift (Users)')
        ax7.legend()
        ax7.grid(True, alpha=0.3)
        
        # 8. 予測精度分析（学習データ）
        ax8 = fig.add_subplot(gs[3, 0])
        
        # 学習データでの予測精度可視化
        training_features = self.advanced_feature_engineering(self.training_data)
        feature_cols = [
            'days_from_start', 'month_sin', 'month_cos', 'dow_sin', 'dow_cos',
            'is_weekend', 'is_month_end', 'is_month_start',
            'total_uu_ma3', 'total_uu_ma7', 'total_uu_ma14',
            'new_uu_ma3', 'new_uu_ma7', 'retain_uu_ma7',
            'total_uu_lag1', 'total_uu_lag7', 'new_uu_lag7',
            'total_uu_pct_change_7d', 'total_uu_volatility_7d'
        ]
        
        X_train = training_features[feature_cols].fillna(0)
        y_actual = training_features['total_buy_uu']
        y_pred = self.models['total_buy_uu']['best'].predict(X_train)
        
        ax8.scatter(y_actual, y_pred, alpha=0.6, color=colors[3])
        
        # 完全予測ライン
        min_val = min(y_actual.min(), y_pred.min())
        max_val = max(y_actual.max(), y_pred.max())
        ax8.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, alpha=0.8)
        
        ax8.set_title('Prediction Accuracy (Training Data)', fontweight='bold', fontsize=14)
        ax8.set_xlabel('Actual Total UU')
        ax8.set_ylabel('Predicted Total UU')
        ax8.grid(True, alpha=0.3)
        
        # R²スコアを表示
        r2_train = r2_score(y_actual, y_pred)
        ax8.text(0.05, 0.95, f'R² = {r2_train:.3f}', transform=ax8.transAxes, 
                fontsize=12, bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        
        # 9. 特徴量重要度（Random Forestの場合）
        ax9 = fig.add_subplot(gs[3, 1])
        
        if 'random_forest' in self.models['total_buy_uu'] and hasattr(self.models['total_buy_uu']['random_forest'], 'feature_importances_'):
            importances = self.models['total_buy_uu']['random_forest'].feature_importances_
            feature_importance_df = pd.DataFrame({
                'feature': feature_cols,
                'importance': importances
            }).sort_values('importance', ascending=True)
            
            top_features = feature_importance_df.tail(10)  # トップ10特徴量
            
            ax9.barh(range(len(top_features)), top_features['importance'], color=colors[4])
            ax9.set_yticks(range(len(top_features)))
            ax9.set_yticklabels(top_features['feature'], fontsize=10)
            ax9.set_title('Top 10 Feature Importances (Random Forest)', fontweight='bold', fontsize=14)
            ax9.set_xlabel('Importance')
            ax9.grid(True, alpha=0.3)
        else:
            ax9.text(0.5, 0.5, 'Feature Importance\nNot Available', 
                    ha='center', va='center', transform=ax9.transAxes, fontsize=14)
            ax9.set_title('Feature Importance Analysis', fontweight='bold', fontsize=14)
        
        # 10. 統計的検定結果
        ax10 = fig.add_subplot(gs[3, 2])
        
        # 各メトリクスの統計的有意性を円グラフで表示
        total_sig = self.detailed_summary['total_metrics']['significant_days']
        new_sig = self.detailed_summary['new_metrics']['significant_days']
        retain_sig = self.detailed_summary['retain_metrics']['significant_days']
        
        metrics = ['Total UU', 'New UU', 'Retain UU']
        significant_days = [total_sig, new_sig, retain_sig]
        total_days = len(campaign_data)
        
        # 有意な日数の割合
        sig_ratios = [sig/total_days for sig in significant_days]
        
        bars = ax10.bar(metrics, sig_ratios, color=[colors[0], colors[1], colors[2]], alpha=0.8)
        
        # パーセンテージを表示
        for bar, ratio, sig_days in zip(bars, sig_ratios, significant_days):
            height = bar.get_height()
            ax10.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                     f'{ratio*100:.0f}%\n({sig_days}/{total_days})', 
                     ha='center', va='bottom', fontweight='bold')
        
        ax10.set_title('Statistical Significance Rate', fontweight='bold', fontsize=14)
        ax10.set_ylabel('Ratio of Significant Days')
        ax10.set_ylim(0, 1.1)
        ax10.grid(True, alpha=0.3)
        
        plt.suptitle('PLAY COMME des GARCONS Campaign Effect - Advanced Analysis Dashboard', 
                    fontsize=20, fontweight='bold', y=0.98)
        
        plt.tight_layout()
        plt.show()
        
        print("✅ 高度可視化完了")
        
    def print_comprehensive_results(self):
        """包括的結果表示"""
        print("\n" + "="*100)
        print("🎯 PLAY COMME des GARCONS キャンペーン効果分析 - 高度分析結果")
        print("="*100)
        
        s = self.detailed_summary
        
        print(f"\n📅 分析期間: {s['period']} ({s['days']}日間)")
        print(f"🤖 使用技術: 機械学習（複数モデル）+ 時系列クロスバリデーション")
        
        print(f"\n📊 【総合UU分析 - 高精度予測】")
        print(f"  実績UU: {s['total_metrics']['actual']:,} ユーザー")
        print(f"  ML予測UU: {s['total_metrics']['predicted']:.1f} ユーザー")
        print(f"  リフト効果: +{s['total_metrics']['lift']:.1f} ユーザー")
        print(f"  リフト率: {s['total_metrics']['lift_rate']:+.1f}%")
        print(f"  統計的有意日数: {s['total_metrics']['significant_days']}/{s['days']}日 ({s['total_metrics']['significant_days']/s['days']*100:.0f}%)")
        print(f"  日平均実績: {s['total_metrics']['avg_daily']:.1f} ユーザー/日")
        print(f"  最大日次実績: {s['total_metrics']['max_daily']} ユーザー")
        
        print(f"\n👥 【新規UU分析 - 詳細】")
        print(f"  実績新規UU: {s['new_metrics']['actual']:,} ユーザー")
        print(f"  ML予測新規UU: {s['new_metrics']['predicted']:.1f} ユーザー")
        print(f"  新規リフト効果: +{s['new_metrics']['lift']:.1f} ユーザー")
        print(f"  新規リフト率: {s['new_metrics']['lift_rate']:+.1f}%")
        print(f"  統計的有意日数: {s['new_metrics']['significant_days']}/{s['days']}日")
        print(f"  最大日次新規: {s['new_metrics']['max_daily']} ユーザー")
        
        print(f"\n🔄 【既存UU分析 - 詳細】")
        print(f"  実績既存UU: {s['retain_metrics']['actual']:,} ユーザー")
        print(f"  ML予測既存UU: {s['retain_metrics']['predicted']:.1f} ユーザー")
        print(f"  既存リフト効果: +{s['retain_metrics']['lift']:.1f} ユーザー")
        print(f"  既存リフト率: {s['retain_metrics']['lift_rate']:+.1f}%")
        print(f"  統計的有意日数: {s['retain_metrics']['significant_days']}/{s['days']}日")
        print(f"  最大日次既存: {s['retain_metrics']['max_daily']} ユーザー")
        
        print(f"\n🔬 【統計的評価 - 高度分析】")
        overall_significance = (s['total_metrics']['significant_days'] + s['new_metrics']['significant_days'] + s['retain_metrics']['significant_days']) / (3 * s['days'])
        
        if s['total_metrics']['lift_rate'] > 100:
            effect_magnitude = "極めて強い"
        elif s['total_metrics']['lift_rate'] > 50:
            effect_magnitude = "非常に強い"
        elif s['total_metrics']['lift_rate'] > 25:
            effect_magnitude = "強い"
        elif s['total_metrics']['lift_rate'] > 10:
            effect_magnitude = "中程度"
        else:
            effect_magnitude = "軽微"
            
        if overall_significance > 0.7:
            statistical_confidence = "非常に高い信頼性"
        elif overall_significance > 0.5:
            statistical_confidence = "高い信頼性"
        elif overall_significance > 0.3:
            statistical_confidence = "中程度の信頼性"
        else:
            statistical_confidence = "限定的な信頼性"
            
        print(f"  効果の大きさ: {effect_magnitude} ({s['total_metrics']['lift_rate']:+.1f}%)")
        print(f"  統計的信頼性: {statistical_confidence} ({overall_significance*100:.0f}%)")
        print(f"  主要効果: {'新規ユーザー獲得' if s['new_metrics']['lift_rate'] > s['retain_metrics']['lift_rate'] else '既存ユーザー活性化'}")
        
        # モデル性能サマリー
        print(f"\n🤖 【機械学習モデル性能】")
        for target in ['total_buy_uu', 'new_buy_uu', 'retain_buy_uu']:
            if 'best' in self.models[target]:
                best_model_name = None
                best_score = -1
                for model_name, scores in self.model_scores[target].items():
                    if model_name != 'best' and scores['cv_r2'] > best_score:
                        best_score = scores['cv_r2']
                        best_model_name = model_name
                
                if best_model_name:
                    print(f"  {target.replace('_', ' ').title()}: {best_model_name} (CV R² = {best_score:.3f})")
        
        print(f"\n💡 【ビジネスインパクト評価】")
        total_lift_users = s['total_metrics']['lift']
        avg_daily_lift = total_lift_users / s['days']
        
        print(f"  キャンペーン期間中の追加獲得: +{total_lift_users:.0f} ユーザー")
        print(f"  日平均追加効果: +{avg_daily_lift:.1f} ユーザー/日")
        print(f"  効果の持続性: {s['days']}日間継続")
        
        if s['total_metrics']['lift_rate'] > 50:
            recommendation = "非常に成功したキャンペーン。同様の施策の定期実施を強く推奨"
        elif s['total_metrics']['lift_rate'] > 25:
            recommendation = "成功したキャンペーン。ROI最適化を図りつつ継続実施を推奨"
        elif s['total_metrics']['lift_rate'] > 10:
            recommendation = "一定の効果あり。改善点を特定して次回キャンペーンに活用"
        else:
            recommendation = "効果は限定的。戦略の抜本的見直しが必要"
            
        print(f"  推奨アクション: {recommendation}")
        
        return s
        
    def run_advanced_analysis(self):
        """高度分析の完全実行"""
        print("🚀 PLAY COMME des GARCONS 高度キャンペーン効果分析開始")
        print("="*100)
        
        # 1. データ読み込み
        self.load_data_from_colab()
        
        # 2. データ分割
        self.split_data()
        
        # 3. 高度機械学習モデル構築
        self.build_advanced_models()
        
        # 4. 高度予測
        self.simulate_september_advanced()
        
        # 5. 包括的効果分析
        self.comprehensive_campaign_analysis()
        
        # 6. 結果表示
        results = self.print_comprehensive_results()
        
        # 7. 高度可視化
        self.create_advanced_visualization()
        
        print("\n🎉 高度分析完了！")
        return results

# Google Colabでの実行例
"""
Google Colabで以下のコードを実行してください:

# 必要ライブラリのインストール
!pip install scikit-learn matplotlib seaborn pandas numpy

# 分析実行
analyzer = PlayAdvancedAnalyzer()
results = analyzer.run_advanced_analysis()

# 結果の詳細表示
print("\\n" + "="*80)
print("📊 キャンペーン効果分析完了")
print("="*80)
print(f"総リフト効果: +{results['total_metrics']['lift']:.0f} ユーザー ({results['total_metrics']['lift_rate']:+.1f}%)")
print(f"統計的有意性: {results['total_metrics']['significant_days']}/{results['days']}日")
print(f"推奨: {'成功' if results['total_metrics']['lift_rate'] > 25 else '要改善'}")
"""

# 実行（ローカル環境では以下をコメントアウト）
if __name__ == "__main__":
    analyzer = PlayAdvancedAnalyzer()
    results = analyzer.run_advanced_analysis()