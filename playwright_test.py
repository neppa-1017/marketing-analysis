#!/usr/bin/env python3
"""
Playwrightの基本的なテストスクリプト
"""

from playwright.sync_api import sync_playwright
import time

def test_playwright():
    """Playwrightの基本的な動作をテストする"""
    
    with sync_playwright() as p:
        # ブラウザを起動（Chromiumを使用）
        browser = p.chromium.launch(headless=False)  # headless=Falseでブラウザを表示
        
        # 新しいページを作成
        page = browser.new_page()
        
        # Googleにアクセス
        print("Googleにアクセス中...")
        page.goto("https://www.google.com")
        
        # ページタイトルを取得
        title = page.title()
        print(f"ページタイトル: {title}")
        
        # 検索ボックスにテキストを入力（より確実なセレクターを使用）
        search_box = page.locator('textarea[name="q"], input[name="q"]')
        search_box.wait_for()
        search_box.fill("Playwright Python")
        
        # Enterキーで検索を実行
        search_box.press("Enter")
        
        # ページが読み込まれるまで待機
        page.wait_for_load_state("networkidle")
        
        # 検索結果のタイトルを取得
        results = page.locator('h3').all()
        print(f"検索結果数: {len(results)}")
        
        # 最初の3つの検索結果のタイトルを表示
        for i, result in enumerate(results[:3]):
            title_text = result.text_content()
            print(f"結果 {i+1}: {title_text}")
        
        # スクリーンショットを撮影
        screenshot_path = "/Users/atsuhiro.ishida/Desktop/cursor data/playwright_screenshot.png"
        page.screenshot(path=screenshot_path)
        print(f"スクリーンショットを保存しました: {screenshot_path}")
        
        # 少し待機してからブラウザを閉じる
        time.sleep(2)
        browser.close()
        
        print("Playwrightテストが完了しました！")

if __name__ == "__main__":
    test_playwright()
