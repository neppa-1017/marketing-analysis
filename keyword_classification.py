import pandas as pd
import re

# CSVファイルを読み込み
df = pd.read_csv('クエリ.csv')

# 分類ルールの定義
def classify_keyword(keyword):
    keyword_lower = keyword.lower()
    
    # 1. スニーカー関連
    sneaker_keywords = [
        'nike', 'adidas', 'new balance', 'jordan', 'air max', 'dunk', 'air force',
        'スニーカー', 'ナイキ', 'アディダス', 'ニューバランス', 'ジョーダン', 'エアマックス',
        'ダンク', 'エアフォース', 'スニーカーダンク', 'snkrdunk', 'snkr', 'sneaker',
        'サイズ感', '発売日', '抽選', 'ローファー', 'トラヴィス', 'フラグメント',
        'supreme', 'シュプリーム', 'ストリート', 'コラボ', '復刻', '限定'
    ]
    
    # 2. アパレル関連
    apparel_keywords = [
        '帽子', 'パーカー', 'tシャツ', 'シャツ', 'ブランド', 'ファッション',
        'ニューエラ', 'ストーンアイランド', 'ヨウジヤマモト', 'セリーヌ',
        'メンズ', 'ハイブランド', 'ストリート系', 'セットアップ', 'タンクトップ',
        'キーリング', '財布', 'キャップ', 'ニットポロ', 'パーカー', 'ma1'
    ]
    
    # 3. ホビー関連
    hobby_keywords = [
        'ポケモンカード', 'ポケカ', '遊戯王', 'ワンピースカード', 'ラブブ',
        'ベアブリック', 'ポップマート', 'ディズニーカード', 'ガンダムカード',
        'マジックザギャザリング', 'デュエマ', 'バトルパートナーズ', 'ロルカナ',
        '当たり', '抽選', '買取', '高額', 'レア', 'psa', '鑑定', '封入率',
        'インフェルノ', 'ホワイトフレア', 'ブラックボルト', 'ロケット団',
        'テラスタルフェス', 'メガブレイブ', 'ステラミラクル', 'バトルパートナーズ'
    ]
    
    # 4. サービス名称関連
    service_keywords = [
        'スニダン', 'snkrdunk', 'snkr', 'sneakerdunk', 'sunidann', 'sunidan',
        'sndk', 'sndn', 'snrk', 'snrkdunk', 'snkrdnk', 'snkrs', 'snkrdnk',
        'らくらく便', 'クーポン', '店舗', 'オンライン', '手数料', '発送方法',
        'ログイン', 'オファー', 'キャンセル料', '出品方法', '買取表'
    ]
    
    # 分類ロジック
    for keyword_list, category in [
        (sneaker_keywords, 'スニーカー'),
        (apparel_keywords, 'アパレル'),
        (hobby_keywords, 'ホビー'),
        (service_keywords, 'サービス名称')
    ]:
        for pattern in keyword_list:
            if pattern in keyword_lower:
                return category
    
    # デフォルトはサービス名称
    return 'サービス名称'

# 分類を実行
df['カテゴリ'] = df['上位のクエリ'].apply(classify_keyword)

# 結果を表示
print("分類結果:")
print(df['カテゴリ'].value_counts())
print("\n各カテゴリの詳細:")

for category in ['スニーカー', 'アパレル', 'ホビー', 'サービス名称']:
    print(f"\n=== {category} ===")
    category_data = df[df['カテゴリ'] == category]
    print(f"件数: {len(category_data)}")
    print("上位10件:")
    print(category_data[['上位のクエリ', 'クリック数', 'CTR']].head(10))

# CSVファイルに保存
df.to_csv('クエリ_分類済み.csv', index=False, encoding='utf-8-sig')
print("\n分類結果を 'クエリ_分類済み.csv' に保存しました。")