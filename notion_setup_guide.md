# Notion API セットアップガイド

Notion APIを使用してプログラムからページを作成するための設定手順です。

## 📋 必要なもの

1. Notionアカウント
2. Notion Integration（インテグレーション）の作成
3. 親ページ（marketing配下）へのアクセス権限

## 🚀 セットアップ手順

### ステップ1: Notion Integrationを作成

1. **Notion Integrations ページにアクセス**
   - https://www.notion.so/my-integrations にアクセス
   - Notionにログイン

2. **新しいIntegrationを作成**
   - 「+ New integration」をクリック
   - 名前: 「Marketing KPI Reporter」（任意の名前でOK）
   - Associated workspace: ワークスペースを選択
   - Type: 「Internal」を選択
   - 「Submit」をクリック

3. **Integration Tokenをコピー**
   - 作成後に表示される「Internal Integration Token」をコピー
   - 形式: `secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - ⚠️ このトークンは安全に保管してください

### ステップ2: 親ページIDを取得

1. **Notionで「marketing」配下のページを開く**
   - ブラウザでNotionの該当ページを開く

2. **ページURLからIDを取得**
   - URLの形式: `https://www.notion.so/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx?...`
   - `xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx` の部分（32文字）がページID
   - ハイフンが含まれている場合は削除してください
   
   例:
   ```
   URL: https://www.notion.so/myworkspace/Marketing-a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
   ページID: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
   ```

### ステップ3: IntegrationをページにConnect

1. **該当ページ（marketing配下）を開く**
   - Notionで親ページを開く

2. **Integrationを接続**
   - ページ右上の「…」（More）をクリック
   - 「Add connections」をクリック
   - 先ほど作成した「Marketing KPI Reporter」を選択
   - 「Confirm」をクリック

### ステップ4: スクリプトに設定情報を渡す

#### 方法A: 環境変数で設定（推奨）

```bash
# 環境変数に設定
export NOTION_TOKEN="secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export NOTION_PARENT_PAGE_ID="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# スクリプト実行
python3 create_notion_page.py
```

#### 方法B: 実行時に入力

```bash
# スクリプトを実行すると入力プロンプトが表示されます
python3 create_notion_page.py

# プロンプトに従って入力
Notion Integration Token を入力してください: secret_xxx...
親ページID（marketing配下のページID）を入力してください: xxxxxxxx...
```

#### 方法C: スクリプトに直接記述（非推奨）

```python
# create_notion_page.py の main() 関数内で直接指定
token = "secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
parent_page_id = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

creator = NotionPageCreator(token=token, parent_page_id=parent_page_id)
```

## ✅ 実行

```bash
cd "/Users/atsuhiro.ishida/Desktop/cursor data"
python3 create_notion_page.py
```

成功すると以下のように表示されます：

```
================================================================================
✅ 成功！以下のURLからアクセスできます：

🔗 https://www.notion.so/FY25-Q2-25-9-12-xxxxxxxxxxxxxxxx
================================================================================
```

## 🔧 トラブルシューティング

### エラー: "unauthorized"

**原因**: Integration Tokenが無効、または期限切れ

**解決策**:
1. https://www.notion.so/my-integrations でトークンを再確認
2. 必要に応じて新しいトークンを生成

### エラー: "object_not_found"

**原因**: 親ページIDが間違っている、またはIntegrationがページにConnectされていない

**解決策**:
1. ページIDを再確認（URLから正しくコピー）
2. 該当ページで「Add connections」から Integration を接続

### エラー: "validation_error"

**原因**: ページIDの形式が間違っている

**解決策**:
1. ページIDにハイフン（-）が含まれている場合は削除
2. 32文字の英数字のみであることを確認

### 必要なパッケージがない

```bash
pip3 install requests
```

## 📝 補足情報

### Notion APIの制限

- **レート制限**: 1秒あたり3リクエスト
- **ブロック数制限**: 1回のリクエストで最大100ブロック

本スクリプトは制限内で動作するように設計されています。

### セキュリティ

- Integration Tokenは絶対に公開しないでください
- GitにコミットしないようGitignoreに追加してください
- 環境変数での管理を推奨します

```bash
# .gitignore に追加
.env
*_token.txt
```

## 🔗 参考リンク

- [Notion API Documentation](https://developers.notion.com/)
- [Notion API - Create a page](https://developers.notion.com/reference/post-page)
- [Notion Integrations](https://www.notion.so/my-integrations)

---

**最終更新**: 2025年10月10日

