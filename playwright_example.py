#!/usr/bin/env python3
"""
Playwrightの実用的な例
Webスクレイピング、フォーム入力、スクリーンショット撮影などの機能をデモ
"""

from playwright.sync_api import sync_playwright
import time
import json

def web_scraping_example():
    """Webスクレイピングの例"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)  # ヘッドレスモードで実行
        page = browser.new_page()
        
        # ニュースサイトにアクセス
        print("ニュースサイトにアクセス中...")
        page.goto("https://news.ycombinator.com")
        
        # ページタイトルを取得
        title = page.title()
        print(f"ページタイトル: {title}")
        
        # ニュース記事のタイトルとリンクを取得
        articles = []
        story_elements = page.locator('.storylink').all()
        
        for i, element in enumerate(story_elements[:5]):  # 最初の5件のみ
            title_text = element.text_content()
            link = element.get_attribute('href')
            articles.append({
                'title': title_text,
                'link': link
            })
            print(f"記事 {i+1}: {title_text}")
        
        # 結果をJSONファイルに保存
        with open('/Users/atsuhiro.ishida/Desktop/cursor data/hackernews_articles.json', 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)
        
        print("記事データをJSONファイルに保存しました")
        browser.close()

def form_interaction_example():
    """フォーム操作の例"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # ブラウザを表示
        page = browser.new_page()
        
        # テスト用のフォームサイトにアクセス
        print("フォームサイトにアクセス中...")
        page.goto("https://httpbin.org/forms/post")
        
        # フォームにデータを入力
        page.fill('input[name="custname"]', 'テスト太郎')
        page.fill('input[name="custtel"]', '090-1234-5678')
        page.fill('input[name="custemail"]', 'test@example.com')
        page.select_option('select[name="size"]', 'large')
        page.check('input[name="topping"][value="bacon"]')
        page.check('input[name="topping"][value="cheese"]')
        page.fill('textarea[name="comments"]', 'Playwrightでフォームを自動入力しました')
        
        # スクリーンショットを撮影
        page.screenshot(path='/Users/atsuhiro.ishida/Desktop/cursor data/form_filled.png')
        print("フォーム入力完了のスクリーンショットを保存しました")
        
        # 少し待機
        time.sleep(2)
        browser.close()

def screenshot_example():
    """スクリーンショット撮影の例"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # 複数のサイトのスクリーンショットを撮影
        sites = [
            "https://www.google.com",
            "https://www.github.com",
            "https://www.stackoverflow.com"
        ]
        
        for i, site in enumerate(sites):
            print(f"{site} にアクセス中...")
            page.goto(site)
            page.wait_for_load_state("networkidle")
            
            # スクリーンショットを撮影
            filename = f'/Users/atsuhiro.ishida/Desktop/cursor data/screenshot_{i+1}.png'
            page.screenshot(path=filename)
            print(f"スクリーンショットを保存しました: {filename}")
        
        browser.close()

def pdf_generation_example():
    """PDF生成の例"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # HTMLコンテンツを作成
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Playwright PDF生成テスト</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                h1 { color: #333; }
                .content { margin-top: 20px; }
            </style>
        </head>
        <body>
            <h1>Playwright PDF生成テスト</h1>
            <div class="content">
                <p>これはPlaywrightを使用して生成されたPDFです。</p>
                <p>日時: """ + time.strftime("%Y-%m-%d %H:%M:%S") + """</p>
                <ul>
                    <li>Webスクレイピング</li>
                    <li>フォーム自動入力</li>
                    <li>スクリーンショット撮影</li>
                    <li>PDF生成</li>
                </ul>
            </div>
        </body>
        </html>
        """
        
        # HTMLコンテンツをページに設定
        page.set_content(html_content)
        
        # PDFを生成
        pdf_path = '/Users/atsuhiro.ishida/Desktop/cursor data/playwright_test.pdf'
        page.pdf(path=pdf_path, format='A4')
        print(f"PDFを生成しました: {pdf_path}")
        
        browser.close()

if __name__ == "__main__":
    print("=== Playwright実用例の実行 ===")
    
    print("\n1. Webスクレイピング例")
    web_scraping_example()
    
    print("\n2. フォーム操作例")
    form_interaction_example()
    
    print("\n3. スクリーンショット撮影例")
    screenshot_example()
    
    print("\n4. PDF生成例")
    pdf_generation_example()
    
    print("\n=== すべての例が完了しました ===")











