"""
スニダンユーザー 9segs分析 - 可視化スクリプト
ブランド選好を可視化するためのダッシュボード生成
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from matplotlib import font_manager
import warnings
warnings.filterwarnings('ignore')

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['Hiragino Sans', 'Yu Gothic', 'Meiryo', 'MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

# カラーパレット設定
SEGMENT_COLORS = {
    'VIP': '#8B0000',              # Dark Red
    'Premium Frequent': '#DC143C',  # Crimson
    'Volume Buyer': '#FF6347',      # Tomato
    'High Value': '#4169E1',        # Royal Blue
    'Core': '#1E90FF',              # Dodger Blue
    'Standard': '#87CEEB',          # Sky Blue
    'Potential VIP': '#32CD32',     # Lime Green
    'Occasional': '#98FB98',        # Pale Green
    'Light User': '#D3D3D3',        # Light Gray
}

class NineSegsVisualizer:
    """9segs分析の可視化クラス"""
    
    def __init__(self, segment_summary_path, brand_preference_path):
        """
        Parameters:
        -----------
        segment_summary_path : str
            セグメントサマリーCSVのパス
        brand_preference_path : str
            ブランド選好CSVのパス
        """
        self.segment_summary = pd.read_csv(segment_summary_path)
        self.brand_preference = pd.read_csv(brand_preference_path)
        
    def plot_segment_matrix(self, figsize=(12, 10)):
        """9セグメントマトリクスをヒートマップで可視化"""
        
        # マトリクス用にデータを整形
        matrix_data = self.segment_summary.pivot_table(
            index='frequency_segment',
            columns='monetary_segment',
            values='gmv_share_pct',
            aggfunc='sum'
        )
        
        # 行・列の順序を指定
        row_order = ['High', 'Medium', 'Low']
        col_order = ['Standard', 'Premium', 'High']
        matrix_data = matrix_data.reindex(index=row_order, columns=col_order)
        
        # プロット
        fig, ax = plt.subplots(figsize=figsize)
        
        sns.heatmap(
            matrix_data,
            annot=True,
            fmt='.1f',
            cmap='YlOrRd',
            cbar_kws={'label': 'GMV Share (%)'},
            linewidths=2,
            linecolor='white',
            ax=ax
        )
        
        # セグメント名をアノテーション
        for i, freq in enumerate(row_order):
            for j, mon in enumerate(col_order):
                seg_name = self.segment_summary[
                    (self.segment_summary['frequency_segment'] == freq) &
                    (self.segment_summary['monetary_segment'] == mon)
                ]['segment_name'].values
                
                if len(seg_name) > 0:
                    ax.text(
                        j + 0.5, i + 0.3,
                        seg_name[0],
                        ha='center', va='center',
                        fontsize=10, fontweight='bold',
                        color='white'
                    )
        
        ax.set_title('スニダンユーザー 9セグメント分布（GMVシェア）', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('購入金額（Monetary）', fontsize=12, fontweight='bold')
        ax.set_ylabel('購入頻度（Frequency）', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        return fig
    
    def plot_segment_overview(self, figsize=(16, 10)):
        """セグメント概要を複数グラフで可視化"""
        
        fig, axes = plt.subplots(2, 2, figsize=figsize)
        
        # ソート
        df = self.segment_summary.sort_values('priority')
        
        # 1. ユーザー構成比
        ax1 = axes[0, 0]
        bars1 = ax1.barh(df['segment_name'], df['user_composition_pct'], 
                         color=[SEGMENT_COLORS[seg] for seg in df['segment_name']])
        ax1.set_xlabel('ユーザー構成比 (%)', fontweight='bold')
        ax1.set_title('セグメント別ユーザー構成', fontweight='bold', fontsize=12)
        ax1.grid(axis='x', alpha=0.3)
        
        # 値ラベル追加
        for bar in bars1:
            width = bar.get_width()
            ax1.text(width, bar.get_y() + bar.get_height()/2, 
                    f'{width:.1f}%',
                    ha='left', va='center', fontsize=9)
        
        # 2. GMVシェア
        ax2 = axes[0, 1]
        bars2 = ax2.barh(df['segment_name'], df['gmv_share_pct'],
                         color=[SEGMENT_COLORS[seg] for seg in df['segment_name']])
        ax2.set_xlabel('GMVシェア (%)', fontweight='bold')
        ax2.set_title('セグメント別GMV貢献度', fontweight='bold', fontsize=12)
        ax2.grid(axis='x', alpha=0.3)
        
        for bar in bars2:
            width = bar.get_width()
            ax2.text(width, bar.get_y() + bar.get_height()/2, 
                    f'{width:.1f}%',
                    ha='left', va='center', fontsize=9)
        
        # 3. 平均購入単価
        ax3 = axes[1, 0]
        bars3 = ax3.barh(df['segment_name'], df['avg_unit_price'] / 1000,
                         color=[SEGMENT_COLORS[seg] for seg in df['segment_name']])
        ax3.set_xlabel('平均購入単価 (千円)', fontweight='bold')
        ax3.set_title('セグメント別平均単価', fontweight='bold', fontsize=12)
        ax3.grid(axis='x', alpha=0.3)
        
        for bar in bars3:
            width = bar.get_width()
            ax3.text(width, bar.get_y() + bar.get_height()/2, 
                    f'{width:.1f}k',
                    ha='left', va='center', fontsize=9)
        
        # 4. 平均購入頻度
        ax4 = axes[1, 1]
        bars4 = ax4.barh(df['segment_name'], df['avg_frequency'],
                         color=[SEGMENT_COLORS[seg] for seg in df['segment_name']])
        ax4.set_xlabel('平均購入回数（12ヶ月）', fontweight='bold')
        ax4.set_title('セグメント別購入頻度', fontweight='bold', fontsize=12)
        ax4.grid(axis='x', alpha=0.3)
        
        for bar in bars4:
            width = bar.get_width()
            ax4.text(width, bar.get_y() + bar.get_height()/2, 
                    f'{width:.1f}回',
                    ha='left', va='center', fontsize=9)
        
        plt.suptitle('スニダンユーザー 9セグメント分析 - 概要', 
                     fontsize=16, fontweight='bold', y=0.995)
        plt.tight_layout()
        return fig
    
    def plot_top_brands_by_segment(self, segment_name, top_n=10, figsize=(12, 8)):
        """特定セグメントのTop Nブランドを可視化"""
        
        # データ抽出
        df = self.brand_preference[
            (self.brand_preference['segment_name'] == segment_name) &
            (self.brand_preference['brand_rank_by_gmv'] <= top_n)
        ].sort_values('brand_rank_by_gmv')
        
        if len(df) == 0:
            print(f"セグメント '{segment_name}' のデータが見つかりません")
            return None
        
        fig, axes = plt.subplots(1, 2, figsize=figsize)
        
        # 1. GMVランキング
        ax1 = axes[0]
        bars1 = ax1.barh(df['brand_name'], df['gmv'] / 1000000,
                         color=SEGMENT_COLORS.get(segment_name, '#4169E1'))
        ax1.set_xlabel('GMV (百万円)', fontweight='bold')
        ax1.set_title(f'Top {top_n} ブランド（GMV）', fontweight='bold')
        ax1.invert_yaxis()
        ax1.grid(axis='x', alpha=0.3)
        
        for bar in bars1:
            width = bar.get_width()
            ax1.text(width, bar.get_y() + bar.get_height()/2,
                    f'{width:.1f}M',
                    ha='left', va='center', fontsize=9)
        
        # 2. 購入UU
        ax2 = axes[1]
        bars2 = ax2.barh(df['brand_name'], df['buy_uu'],
                         color=SEGMENT_COLORS.get(segment_name, '#4169E1'))
        ax2.set_xlabel('購入ユニークユーザー数', fontweight='bold')
        ax2.set_title(f'Top {top_n} ブランド（Buy UU）', fontweight='bold')
        ax2.invert_yaxis()
        ax2.grid(axis='x', alpha=0.3)
        
        for bar in bars2:
            width = bar.get_width()
            ax2.text(width, bar.get_y() + bar.get_height()/2,
                    f'{int(width)}',
                    ha='left', va='center', fontsize=9)
        
        plt.suptitle(f'{segment_name}セグメント - ブランドランキング',
                     fontsize=14, fontweight='bold')
        plt.tight_layout()
        return fig
    
    def plot_all_segments_top_brands(self, top_n=5, figsize=(20, 12)):
        """全セグメントのTop Nブランドを一覧表示"""
        
        segments = self.segment_summary.sort_values('priority')['segment_name'].tolist()
        
        fig, axes = plt.subplots(3, 3, figsize=figsize)
        axes = axes.flatten()
        
        for idx, segment_name in enumerate(segments):
            ax = axes[idx]
            
            # データ抽出
            df = self.brand_preference[
                (self.brand_preference['segment_name'] == segment_name) &
                (self.brand_preference['brand_rank_by_gmv'] <= top_n)
            ].sort_values('brand_rank_by_gmv')
            
            if len(df) > 0:
                bars = ax.barh(df['brand_name'], df['gmv_share_pct'],
                              color=SEGMENT_COLORS.get(segment_name, '#4169E1'))
                ax.set_xlabel('GMVシェア (%)', fontsize=9)
                ax.set_title(segment_name, fontweight='bold', fontsize=11,
                            color=SEGMENT_COLORS.get(segment_name, '#000000'))
                ax.invert_yaxis()
                ax.grid(axis='x', alpha=0.3)
                ax.tick_params(axis='both', labelsize=8)
                
                # 値ラベル
                for bar in bars:
                    width = bar.get_width()
                    ax.text(width, bar.get_y() + bar.get_height()/2,
                           f'{width:.1f}%',
                           ha='left', va='center', fontsize=7)
        
        plt.suptitle('全セグメント ブランド選好Top5（GMVシェア）',
                     fontsize=16, fontweight='bold')
        plt.tight_layout()
        return fig
    
    def create_dashboard(self, output_path='snkrdunk_9segs_dashboard.png'):
        """統合ダッシュボードを生成"""
        
        print("9segs分析ダッシュボードを生成中...")
        
        # 1. セグメントマトリクス
        print("  - セグメントマトリクス生成中...")
        fig1 = self.plot_segment_matrix()
        fig1.savefig(output_path.replace('.png', '_matrix.png'), dpi=300, bbox_inches='tight')
        plt.close(fig1)
        
        # 2. セグメント概要
        print("  - セグメント概要生成中...")
        fig2 = self.plot_segment_overview()
        fig2.savefig(output_path.replace('.png', '_overview.png'), dpi=300, bbox_inches='tight')
        plt.close(fig2)
        
        # 3. 全セグメントTop5ブランド
        print("  - 全セグメントブランドランキング生成中...")
        fig3 = self.plot_all_segments_top_brands()
        fig3.savefig(output_path.replace('.png', '_brands.png'), dpi=300, bbox_inches='tight')
        plt.close(fig3)
        
        print(f"✓ ダッシュボード生成完了")
        print(f"  - {output_path.replace('.png', '_matrix.png')}")
        print(f"  - {output_path.replace('.png', '_overview.png')}")
        print(f"  - {output_path.replace('.png', '_brands.png')}")


# ========================================
# 使用例
# ========================================
if __name__ == "__main__":
    
    # サンプルデータ生成（実際はBigQueryから取得したCSVを使用）
    print("=" * 60)
    print("スニダンユーザー 9segs分析 可視化ツール")
    print("=" * 60)
    
    # CSVファイルパスを指定
    segment_summary_path = "9segs_segment_summary.csv"  # セグメントサマリー
    brand_preference_path = "9segs_brand_preference.csv"  # ブランド選好
    
    # 可視化実行
    try:
        visualizer = NineSegsVisualizer(segment_summary_path, brand_preference_path)
        visualizer.create_dashboard()
        
        print("\n" + "=" * 60)
        print("可視化完了！")
        print("=" * 60)
        
    except FileNotFoundError as e:
        print(f"\nエラー: CSVファイルが見つかりません")
        print(f"  {e}")
        print("\n【手順】")
        print("1. BigQueryで以下のクエリを実行")
        print("   - snkrdunk_9segs_segmentation.sql")
        print("   - snkrdunk_9segs_brand_analysis.sql")
        print("2. 実行結果をCSVでダウンロード")
        print("3. 以下のファイル名で保存")
        print(f"   - {segment_summary_path}")
        print(f"   - {brand_preference_path}")
        print("4. 本スクリプトを再実行")


