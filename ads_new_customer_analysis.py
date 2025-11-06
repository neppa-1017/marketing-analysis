"""
デジタル広告経由の新規顧客購入商品分析
期間: 2025年10月度
目的: 新規ユーザーがどのような商品に興味を持っているかを定量分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import font_manager
import numpy as np
from datetime import datetime

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['Hiragino Sans', 'Yu Gothic', 'Meirio', 'Takao', 'IPAexGothic', 'IPAPGothic']
plt.rcParams['axes.unicode_minus'] = False

# データ読み込み
df = pd.read_csv('/Users/atsuhiro.ishida/Desktop/cursor data/2510itemlist_ads.csv')

print("=" * 80)
print("デジタル広告経由 新規顧客購入商品分析 (2025年10月度)")
print("=" * 80)
print(f"\n■ データ概要")
print(f"総レコード数: {len(df):,}件")
print(f"期間: {df['date'].min()} 〜 {df['date'].max()}")
print(f"総コンバージョン数: {df['cv_cnt'].sum():,}件")
print(f"新規購入CV数: {df['first_purchase_cv_cnt'].sum():,}件")
print(f"リピート購入CV数: {df['second_purchase_cv_cnt'].sum():,}件")
print(f"新規購入比率: {df['first_purchase_cv_cnt'].sum() / df['cv_cnt'].sum() * 100:.1f}%")

# ========================================
# 1. カテゴリ別分析
# ========================================
print("\n" + "=" * 80)
print("1. カテゴリ別分析")
print("=" * 80)

category_analysis = df.groupby('category').agg({
    'cv_cnt': 'sum',
    'first_purchase_cv_cnt': 'sum',
    'second_purchase_cv_cnt': 'sum',
    'fku': 'count'
}).sort_values('cv_cnt', ascending=False)

category_analysis['新規比率(%)'] = (category_analysis['first_purchase_cv_cnt'] / 
                                    category_analysis['cv_cnt'] * 100).round(1)
category_analysis['商品数'] = category_analysis['fku']

print("\n【カテゴリ別コンバージョン数】")
print(category_analysis[['cv_cnt', 'first_purchase_cv_cnt', 'second_purchase_cv_cnt', 
                         '新規比率(%)', '商品数']].to_string())

# 新規購入が多いカテゴリトップ5
print("\n【新規購入が多いカテゴリ TOP5】")
top_new_categories = category_analysis.nlargest(5, 'first_purchase_cv_cnt')[
    ['first_purchase_cv_cnt', 'cv_cnt', '新規比率(%)']
]
print(top_new_categories.to_string())

# ========================================
# 2. ブランド別分析
# ========================================
print("\n" + "=" * 80)
print("2. ブランド別分析")
print("=" * 80)

brand_analysis = df.groupby('brand').agg({
    'cv_cnt': 'sum',
    'first_purchase_cv_cnt': 'sum',
    'second_purchase_cv_cnt': 'sum',
    'fku': 'count'
}).sort_values('first_purchase_cv_cnt', ascending=False)

brand_analysis['新規比率(%)'] = (brand_analysis['first_purchase_cv_cnt'] / 
                                brand_analysis['cv_cnt'] * 100).round(1)
brand_analysis['商品数'] = brand_analysis['fku']

print("\n【新規購入が多いブランド TOP15】")
print(brand_analysis.head(15)[['first_purchase_cv_cnt', 'cv_cnt', '新規比率(%)', '商品数']].to_string())

# ========================================
# 3. 商品（FKU）別分析
# ========================================
print("\n" + "=" * 80)
print("3. 商品別分析")
print("=" * 80)

# 新規購入が多い商品
print("\n【新規購入が多い商品 TOP20】")
top_new_products = df.nlargest(20, 'first_purchase_cv_cnt')[
    ['fku', 'category', 'brand', 'first_purchase_cv_cnt', 'cv_cnt']
]
for idx, row in enumerate(top_new_products.itertuples(), 1):
    print(f"{idx:2d}. [{row.category}] {row.brand} - {row.fku[:60]}")
    print(f"    新規CV: {row.first_purchase_cv_cnt}件 / 総CV: {row.cv_cnt}件")

# ========================================
# 4. メディアソース/キャンペーン別分析
# ========================================
print("\n" + "=" * 80)
print("4. メディアソース・キャンペーン別分析")
print("=" * 80)

campaign_analysis = df.groupby('campaign').agg({
    'cv_cnt': 'sum',
    'first_purchase_cv_cnt': 'sum',
    'second_purchase_cv_cnt': 'sum',
    'fku': 'count'
}).sort_values('first_purchase_cv_cnt', ascending=False)

campaign_analysis['新規比率(%)'] = (campaign_analysis['first_purchase_cv_cnt'] / 
                                   campaign_analysis['cv_cnt'] * 100).round(1)

print("\n【キャンペーン別パフォーマンス】")
print(campaign_analysis[['first_purchase_cv_cnt', 'cv_cnt', '新規比率(%)']].to_string())

# ========================================
# 5. カテゴリ×ブランドのクロス分析
# ========================================
print("\n" + "=" * 80)
print("5. カテゴリ×ブランド クロス分析（新規購入）")
print("=" * 80)

# 新規購入が多い組み合わせTOP20
category_brand = df.groupby(['category', 'brand']).agg({
    'first_purchase_cv_cnt': 'sum',
    'cv_cnt': 'sum',
    'fku': 'count'
}).sort_values('first_purchase_cv_cnt', ascending=False).head(20)

print("\n【新規購入が多いカテゴリ×ブランド組み合わせ TOP20】")
for idx, (cat_brand, row) in enumerate(category_brand.iterrows(), 1):
    category, brand = cat_brand
    print(f"{idx:2d}. {category} × {brand}")
    print(f"    新規CV: {row['first_purchase_cv_cnt']}件 / 総CV: {row['cv_cnt']}件 / 商品数: {row['fku']}件")

# ========================================
# 6. 日別トレンド分析
# ========================================
print("\n" + "=" * 80)
print("6. 日別トレンド分析")
print("=" * 80)

daily_trend = df.groupby('date').agg({
    'cv_cnt': 'sum',
    'first_purchase_cv_cnt': 'sum',
    'second_purchase_cv_cnt': 'sum',
    'fku': 'count'
}).sort_values('date')

daily_trend['新規比率(%)'] = (daily_trend['first_purchase_cv_cnt'] / 
                             daily_trend['cv_cnt'] * 100).round(1)

print("\n【日別推移サマリー】")
print(f"最高新規CV日: {daily_trend['first_purchase_cv_cnt'].idxmax()} ({daily_trend['first_purchase_cv_cnt'].max()}件)")
print(f"最低新規CV日: {daily_trend['first_purchase_cv_cnt'].idxmin()} ({daily_trend['first_purchase_cv_cnt'].min()}件)")
print(f"平均新規CV/日: {daily_trend['first_purchase_cv_cnt'].mean():.1f}件")
print(f"平均新規比率: {daily_trend['新規比率(%)'].mean():.1f}%")

# ========================================
# 7. 洞察・示唆
# ========================================
print("\n" + "=" * 80)
print("7. 主要インサイト・マーケティング示唆")
print("=" * 80)

total_new_cv = df['first_purchase_cv_cnt'].sum()
total_cv = df['cv_cnt'].sum()

# カテゴリ集中度
top3_categories = category_analysis.head(3)
top3_category_share = top3_categories['first_purchase_cv_cnt'].sum() / total_new_cv * 100

# ブランド集中度
top3_brands = brand_analysis.head(3)
top3_brand_share = top3_brands['first_purchase_cv_cnt'].sum() / total_new_cv * 100

# 商品集中度
top10_products = df.nlargest(10, 'first_purchase_cv_cnt')
top10_product_share = top10_products['first_purchase_cv_cnt'].sum() / total_new_cv * 100

print(f"""
【新規顧客獲得の特徴】

1. カテゴリ集中度
   - TOP3カテゴリで新規CVの{top3_category_share:.1f}%を占める
   - 最重要カテゴリ: {category_analysis.index[0]}（新規CV {category_analysis.iloc[0]['first_purchase_cv_cnt']:.0f}件）
   - 2位: {category_analysis.index[1]}（新規CV {category_analysis.iloc[1]['first_purchase_cv_cnt']:.0f}件）
   - 3位: {category_analysis.index[2]}（新規CV {category_analysis.iloc[2]['first_purchase_cv_cnt']:.0f}件）

2. ブランド集中度
   - TOP3ブランドで新規CVの{top3_brand_share:.1f}%を占める
   - 最重要ブランド: {brand_analysis.index[0]}（新規CV {brand_analysis.iloc[0]['first_purchase_cv_cnt']:.0f}件）
   - 2位: {brand_analysis.index[1]}（新規CV {brand_analysis.iloc[1]['first_purchase_cv_cnt']:.0f}件）
   - 3位: {brand_analysis.index[2]}（新規CV {brand_analysis.iloc[2]['first_purchase_cv_cnt']:.0f}件）

3. 商品集中度
   - TOP10商品で新規CVの{top10_product_share:.1f}%を占める
   - ロングテール性: {'高い' if top10_product_share < 30 else '中程度' if top10_product_share < 50 else '低い'}

4. 新規比率
   - 全体新規比率: {total_new_cv / total_cv * 100:.1f}%
   - 最も新規比率が高いカテゴリ: {category_analysis.nlargest(1, '新規比率(%)').index[0]} ({category_analysis.nlargest(1, '新規比率(%)').iloc[0]['新規比率(%)']:.1f}%)
""")

print("\n【マーケティング推奨アクション】")

# カテゴリ別の示唆
top_category = category_analysis.index[0]
top_category_new_ratio = category_analysis.iloc[0]['新規比率(%)']

print(f"""
✓ カテゴリ戦略
  - {top_category}カテゴリは新規獲得の主力（新規比率{top_category_new_ratio:.1f}%）
  - この層向けの広告クリエイティブ強化を推奨
  - 商品ラインナップの拡充・在庫確保が重要

✓ ブランド戦略
  - {brand_analysis.index[0]}ブランドが新規顧客獲得のキーブランド
  - このブランド商品のPLA（ショッピング広告）予算配分を増強
  - 関連ブランドへのクロスセル施策を検討

✓ キャンペーン最適化
  - Shopping_sneaker_apparelキャンペーンが主力
  - 商品フィード最適化・価格競争力の確保が重要
  - カテゴリ別キャンペーン分割も検討の余地あり

✓ 顧客育成戦略
  - 新規比率{total_new_cv / total_cv * 100:.1f}%は{'高い' if (total_new_cv / total_cv * 100) > 30 else '適切'}水準
  - 初回購入後のリテンション施策（メール、リターゲティング）が重要
  - 2回目購入を促すクーポン・ポイント施策を検討
""")

# ========================================
# 8. 可視化
# ========================================
print("\n" + "=" * 80)
print("8. グラフ出力")
print("=" * 80)

fig = plt.figure(figsize=(20, 12))

# 1. カテゴリ別新規購入CV数（TOP10）
ax1 = plt.subplot(2, 3, 1)
top10_cat = category_analysis.head(10)['first_purchase_cv_cnt'].sort_values()
top10_cat.plot(kind='barh', ax=ax1, color='#2E86AB')
ax1.set_title('カテゴリ別 新規購入CV数 (TOP10)', fontsize=14, fontweight='bold', pad=15)
ax1.set_xlabel('新規購入CV数', fontsize=11)
ax1.grid(axis='x', alpha=0.3)

# 2. ブランド別新規購入CV数（TOP10）
ax2 = plt.subplot(2, 3, 2)
top10_brand = brand_analysis.head(10)['first_purchase_cv_cnt'].sort_values()
top10_brand.plot(kind='barh', ax=ax2, color='#A23B72')
ax2.set_title('ブランド別 新規購入CV数 (TOP10)', fontsize=14, fontweight='bold', pad=15)
ax2.set_xlabel('新規購入CV数', fontsize=11)
ax2.grid(axis='x', alpha=0.3)

# 3. カテゴリ別新規比率
ax3 = plt.subplot(2, 3, 3)
cat_ratio = category_analysis.sort_values('新規比率(%)', ascending=False).head(10)['新規比率(%)'].sort_values()
cat_ratio.plot(kind='barh', ax=ax3, color='#F18F01')
ax3.set_title('カテゴリ別 新規購入比率 (TOP10)', fontsize=14, fontweight='bold', pad=15)
ax3.set_xlabel('新規比率 (%)', fontsize=11)
ax3.grid(axis='x', alpha=0.3)

# 4. 日別トレンド
ax4 = plt.subplot(2, 3, 4)
daily_trend.plot(y=['first_purchase_cv_cnt', 'second_purchase_cv_cnt'], 
                 ax=ax4, marker='o', linewidth=2)
ax4.set_title('日別 新規/リピート購入CV推移', fontsize=14, fontweight='bold', pad=15)
ax4.set_xlabel('日付', fontsize=11)
ax4.set_ylabel('CV数', fontsize=11)
ax4.legend(['新規購入', 'リピート購入'], fontsize=10)
ax4.grid(alpha=0.3)
plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45, ha='right')

# 5. カテゴリ別構成比（円グラフ）
ax5 = plt.subplot(2, 3, 5)
category_top5 = category_analysis.head(5)['first_purchase_cv_cnt']
category_others = category_analysis.iloc[5:]['first_purchase_cv_cnt'].sum()
pie_data = pd.concat([category_top5, pd.Series({'その他': category_others})])
colors_pie = plt.cm.Set3(range(len(pie_data)))
ax5.pie(pie_data, labels=pie_data.index, autopct='%1.1f%%', startangle=90, colors=colors_pie)
ax5.set_title('カテゴリ別 新規購入構成比 (TOP5+その他)', fontsize=14, fontweight='bold', pad=15)

# 6. ブランド別構成比（円グラフ）
ax6 = plt.subplot(2, 3, 6)
brand_top5 = brand_analysis.head(5)['first_purchase_cv_cnt']
brand_others = brand_analysis.iloc[5:]['first_purchase_cv_cnt'].sum()
pie_data2 = pd.concat([brand_top5, pd.Series({'その他': brand_others})])
colors_pie2 = plt.cm.Pastel1(range(len(pie_data2)))
ax6.pie(pie_data2, labels=pie_data2.index, autopct='%1.1f%%', startangle=90, colors=colors_pie2)
ax6.set_title('ブランド別 新規購入構成比 (TOP5+その他)', fontsize=14, fontweight='bold', pad=15)

plt.tight_layout()
output_path = '/Users/atsuhiro.ishida/Desktop/cursor data/ads_new_customer_analysis.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"\n✓ グラフを保存しました: {output_path}")

# ========================================
# 9. Excel詳細レポート出力
# ========================================
print("\n" + "=" * 80)
print("9. Excel詳細レポート出力")
print("=" * 80)

excel_path = '/Users/atsuhiro.ishida/Desktop/cursor data/ads_new_customer_analysis.xlsx'
with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
    # シート1: サマリー
    summary_df = pd.DataFrame({
        '指標': ['総コンバージョン数', '新規購入CV数', 'リピート購入CV数', '新規購入比率', 
                'ユニーク商品数', 'カテゴリ数', 'ブランド数'],
        '値': [
            f"{df['cv_cnt'].sum():,}件",
            f"{df['first_purchase_cv_cnt'].sum():,}件",
            f"{df['second_purchase_cv_cnt'].sum():,}件",
            f"{df['first_purchase_cv_cnt'].sum() / df['cv_cnt'].sum() * 100:.1f}%",
            f"{df['fku'].nunique():,}商品",
            f"{df['category'].nunique()}カテゴリ",
            f"{df['brand'].nunique()}ブランド"
        ]
    })
    summary_df.to_excel(writer, sheet_name='サマリー', index=False)
    
    # シート2: カテゴリ別
    category_analysis.to_excel(writer, sheet_name='カテゴリ別分析')
    
    # シート3: ブランド別
    brand_analysis.to_excel(writer, sheet_name='ブランド別分析')
    
    # シート4: 商品別（新規購入TOP100）
    product_detail = df.nlargest(100, 'first_purchase_cv_cnt')[
        ['fku', 'category', 'brand', 'first_purchase_cv_cnt', 'cv_cnt', 'sndn_url']
    ]
    product_detail.to_excel(writer, sheet_name='商品別TOP100', index=False)
    
    # シート5: キャンペーン別
    campaign_analysis.to_excel(writer, sheet_name='キャンペーン別')
    
    # シート6: 日別トレンド
    daily_trend.to_excel(writer, sheet_name='日別トレンド')
    
    # シート7: カテゴリ×ブランド
    category_brand.to_excel(writer, sheet_name='カテゴリxブランド')

print(f"✓ Excel詳細レポートを保存しました: {excel_path}")

print("\n" + "=" * 80)
print("分析完了")
print("=" * 80)

