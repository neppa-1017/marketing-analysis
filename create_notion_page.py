#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Notion APIを使用してマーケティングKPI進捗ページを作成
"""

import os
import json
import requests
from datetime import datetime

class NotionPageCreator:
    """Notionページ作成クラス"""
    
    def __init__(self, token=None, parent_page_id=None):
        """
        初期化
        
        Parameters:
        -----------
        token : str
            Notion Integration Token
        parent_page_id : str
            親ページID（marketing配下のページ）
        """
        self.token = token or os.environ.get('NOTION_TOKEN')
        self.parent_page_id = parent_page_id or os.environ.get('NOTION_PARENT_PAGE_ID')
        
        if not self.token:
            raise ValueError("Notion Tokenが設定されていません。環境変数 NOTION_TOKEN を設定するか、引数で渡してください。")
        
        if not self.parent_page_id:
            raise ValueError("親ページIDが設定されていません。環境変数 NOTION_PARENT_PAGE_ID を設定するか、引数で渡してください。")
        
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
        self.base_url = "https://api.notion.com/v1"
    
    def create_marketing_kpi_page(self):
        """マーケティングKPI進捗ページを作成"""
        
        page_title = "FY25 Q2 (25/9~12) マーケティングKPI進捗"
        
        # ページの構造を定義
        page_data = {
            "parent": {"page_id": self.parent_page_id},
            "properties": {
                "title": {
                    "title": [
                        {
                            "text": {
                                "content": page_title
                            }
                        }
                    ]
                }
            },
            "children": self._build_page_content()
        }
        
        # APIリクエスト
        response = requests.post(
            f"{self.base_url}/pages",
            headers=self.headers,
            json=page_data
        )
        
        if response.status_code == 200:
            result = response.json()
            page_url = result.get('url')
            page_id = result.get('id')
            
            print(f"✅ Notionページを作成しました！")
            print(f"📄 ページURL: {page_url}")
            print(f"🆔 ページID: {page_id}")
            
            return {
                'url': page_url,
                'id': page_id,
                'success': True
            }
        else:
            print(f"❌ エラーが発生しました: {response.status_code}")
            print(f"エラー詳細: {response.text}")
            
            return {
                'success': False,
                'error': response.text
            }
    
    def _build_page_content(self):
        """ページコンテンツを構築"""
        
        today = datetime.now().strftime('%Y年%m月%d日')
        
        content = [
            # メタ情報
            self._paragraph(f"**作成日**: {today}"),
            self._paragraph(f"**更新日**: {today}"),
            self._paragraph("**担当**: マーケティングチーム"),
            self._divider(),
            
            # 1. KPI進捗
            self._heading_1("1. KPI進捗"),
            self._heading_2("📊 2025年1月からのプロフィット・ロス推移"),
            self._heading_3("全体サマリー（2025年1月〜10月）"),
            self._paragraph("※ BigQueryから取得したデータをこちらに記載します"),
            
            self._heading_3("プロフィット・ロス分析"),
            self._paragraph("**プロフィット要因:**"),
            self._bulleted_list_item("📈 GMV成長率: 前月比 +X%、前年同月比 +Y%"),
            self._bulleted_list_item("📈 新規顧客獲得: X,XXX人（前月比 +X%）"),
            self._bulleted_list_item("📈 ROAS改善: XX.Xx（前月比 +X.X%）"),
            self._bulleted_list_item("📈 コンバージョン率向上: X.X%（前月比 +X.Xpt）"),
            
            self._paragraph("**ロス要因:**"),
            self._bulleted_list_item("📉 CAC上昇: X,XXX円（前月比 +X%）"),
            self._bulleted_list_item("📉 クーポン利用率増加: XX%（前月比 +Xpt）"),
            self._bulleted_list_item("📉 広告CPM上昇: XX%（特にMeta Ads）"),
            self._bulleted_list_item("📉 リテンション率低下: XX%（前月比 -Xpt）"),
            
            self._heading_3("📅 当月（10月）進捗概況"),
            self._paragraph("**全体サマリー:**"),
            self._bulleted_list_item("GMV: XXX百万円（目標: XXX百万円、達成率: XX%）"),
            self._bulleted_list_item("Buy UU: XX,XXX人（目標: XX,XXX人、達成率: XX%）"),
            self._bulleted_list_item("マーケティングコスト: XX百万円（予算: XX百万円、消化率: XX%）"),
            self._bulleted_list_item("ROAS: XX.Xx（目標: XX.X）"),
            
            self._paragraph("**主要トピック:**"),
            self._bulleted_list_item("10月は○○○により、GMVが前月比+X%と好調に推移"),
            self._bulleted_list_item("一方で、○○○の影響により、CACが前月比+X%上昇"),
            self._bulleted_list_item("○○施策により、新規Buy UU獲得が計画を上回る"),
            
            self._divider(),
            
            # クーポン施策
            self._heading_3("🎟️ クーポン施策"),
            self._heading_4("クーポン配信実績"),
            self._paragraph("※ クーポン管理システムから取得したデータをこちらに記載します"),
            
            self._heading_4("クーポン施策の評価"),
            self._paragraph("**✅ うまくいっていること:**"),
            self._bulleted_list_item("新規ウェルカムクーポンの利用率がXX%と高水準を維持"),
            self._bulleted_list_item("○○○セグメント向けクーポンのROASがXX.Xと目標超過"),
            
            self._paragraph("**⚠️ 課題・改善点:**"),
            self._bulleted_list_item("リピート促進クーポンの利用率がXX%と想定を下回る"),
            self._bulleted_list_item("値引き額の増加により、マージン圧迫の懸念"),
            
            self._paragraph("**📋 次月アクション:**"),
            self._to_do("クーポン値引き率の最適化テスト実施"),
            self._to_do("高LTVセグメントへの配信強化"),
            self._to_do("利用率向上施策の検討"),
            
            self._divider(),
            
            # デジタルマーケティング
            self._heading_3("💻 デジタルマーケティング"),
            self._heading_4("チャネル別広告実績"),
            self._paragraph("※ 広告管理画面から取得したデータをこちらに記載します"),
            
            self._heading_4("デジタル施策の評価"),
            self._paragraph("**✅ うまくいっていること:**"),
            self._bulleted_list_item("Google検索広告のROASがXX.Xと高効率を維持"),
            self._bulleted_list_item("○○○クリエイティブのCTRが前月比+XX%改善"),
            self._bulleted_list_item("○○○セグメントへの配信効率が向上"),
            
            self._paragraph("**⚠️ 課題・改善点:**"),
            self._bulleted_list_item("Meta AdsのCPMが前月比+XX%上昇、CPAも悪化傾向"),
            self._bulleted_list_item("ディスプレイ広告のCVRがX.X%と低水準"),
            
            self._paragraph("**📋 次月アクション:**"),
            self._to_do("Meta Ads のクリエイティブ刷新（ABテスト実施）"),
            self._to_do("リターゲティング配信の強化"),
            self._to_do("予算配分の最適化（Google検索にシフト）"),
            
            self._divider(),
            
            # 2. This Week's Summary
            self._heading_1("2. This Week's Summary"),
            self._paragraph(f"**更新日**: {today}（第X週）"),
            
            self._heading_2("🎯 今週の重要施策"),
            
            self._heading_3("1. クーポン施策"),
            self._heading_4("✅ 進行中の施策"),
            
            self._paragraph("**施策A: ○○○キャンペーン**"),
            self._bulleted_list_item("**目的**: ○○○の促進"),
            self._bulleted_list_item("**期間**: 10月X日〜10月X日"),
            self._bulleted_list_item("**進捗**: 配信数 X,XXX件、利用数 X,XXX件、獲得GMV XX百万円"),
            self._bulleted_list_item("**状況**: 🟢 順調"),
            self._bulleted_list_item("**コメント**: ○○○"),
            
            self._heading_4("⚠️ 課題・ブロッカー"),
            self._numbered_list_item("**課題1: ○○○** - 内容: ○○○、対応: ○○○、担当: ○○○、期限: 10月X日"),
            
            self._divider(),
            
            self._heading_3("2. デジタルマーケティング施策"),
            self._heading_4("✅ 進行中の施策"),
            
            self._paragraph("**施策A: ○○○広告キャンペーン**"),
            self._bulleted_list_item("**チャネル**: Google Ads / Meta Ads / LINE Ads"),
            self._bulleted_list_item("**目的**: ○○○"),
            self._bulleted_list_item("**期間**: 10月X日〜10月X日"),
            self._bulleted_list_item("**予算**: XX百万円"),
            self._bulleted_list_item("**進捗**: 広告費消化 XX百万円、獲得CV X,XXX件、CPA X,XXX円、ROAS XX.X"),
            self._bulleted_list_item("**状況**: 🟢 順調"),
            
            self._heading_4("⚠️ 課題・ブロッカー"),
            self._numbered_list_item("**課題1: ○○○** - 内容: ○○○、対応: ○○○、担当: ○○○、期限: 10月X日"),
            
            self._divider(),
            
            self._heading_3("📅 来週の予定"),
            self._paragraph("**クーポン施策:**"),
            self._to_do("○○○キャンペーン開始（10月X日〜）"),
            self._to_do("○○○セグメント向けクーポン配信"),
            
            self._paragraph("**デジタルマーケティング:**"),
            self._to_do("○○○広告キャンペーン開始（10月X日〜）"),
            self._to_do("Meta Adsクリエイティブ刷新"),
            
            self._divider(),
            
            # 3. プロジェクトスケジュール
            self._heading_1("3. プロジェクトスケジュール"),
            
            self._paragraph("**参考ページ**: https://www.notion.so/FY25-Q2-25-9-12-262e20a361ab80fcb1c0ec65123335f3"),
            
            self._heading_2("📅 Q2主要プロジェクト一覧"),
            
            self._heading_3("9月"),
            self._paragraph("※ プロジェクト一覧をこちらに記載します"),
            
            self._heading_3("10月"),
            self._paragraph("※ プロジェクト一覧をこちらに記載します"),
            
            self._heading_3("11月"),
            self._paragraph("※ プロジェクト一覧をこちらに記載します"),
            
            self._heading_3("12月"),
            self._paragraph("※ プロジェクト一覧をこちらに記載します"),
            
            self._divider(),
            
            self._heading_2("🔄 アップデート事項"),
            self._paragraph(f"**最終更新**: {today}"),
            
            self._heading_3("変更・追加されたプロジェクト"),
            self._numbered_list_item("**○○○キャンペーン（新規追加）** - 背景: ○○○、目的: ○○○"),
            self._numbered_list_item("**○○○施策（スケジュール変更）** - 変更内容: ○○○、理由: ○○○"),
            
            self._divider(),
            
            self._heading_2("🎯 Q2目標とマイルストーン"),
            self._heading_3("Q2全体目標（9月〜12月）"),
            self._paragraph("※ 目標値と実績をこちらに記載します"),
            
            self._heading_3("マイルストーン"),
            self._to_do("**9月**: ○○○キャンペーン実施、ROAS XX.X達成"),
            self._to_do("**10月**: ○○○施策開始、新規Buy UU XX,XXX人獲得"),
            self._to_do("**11月**: ○○○テスト完了、CVR X.X%達成"),
            self._to_do("**12月**: 年末キャンペーン実施、GMV XX百万円達成"),
            
            self._divider(),
            
            self._heading_2("📝 議事録・認識合わせ事項"),
            self._heading_3(f"{today} 週次MTG"),
            
            self._paragraph("**参加者**: ○○○、○○○、○○○"),
            
            self._paragraph("**決定事項:**"),
            self._numbered_list_item("○○○キャンペーンは予定通り10月X日にローンチ"),
            self._numbered_list_item("○○○施策の予算をXX百万円に増額"),
            
            self._paragraph("**TODO:**"),
            self._to_do("○○○（担当: ○○○、期限: 10月X日）"),
            self._to_do("○○○（担当: ○○○、期限: 10月X日）"),
            
            self._divider(),
            
            # 関連リソース
            self._heading_2("📎 関連リソース"),
            self._bulleted_list_item("FY25 Q2プロジェクトスケジュール: https://www.notion.so/FY25-Q2-25-9-12-262e20a361ab80fcb1c0ec65123335f3"),
            self._bulleted_list_item("マーケティング予算管理シート: （リンク）"),
            self._bulleted_list_item("広告運用ダッシュボード: （リンク）"),
            self._bulleted_list_item("クーポン管理台帳: （リンク）"),
            
            self._divider(),
            self._paragraph(f"**次回更新予定**: {today}"),
        ]
        
        return content
    
    # Notionブロック作成ヘルパーメソッド
    
    def _paragraph(self, text):
        """段落ブロック"""
        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            }
        }
    
    def _heading_1(self, text):
        """見出し1"""
        return {
            "object": "block",
            "type": "heading_1",
            "heading_1": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            }
        }
    
    def _heading_2(self, text):
        """見出し2"""
        return {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            }
        }
    
    def _heading_3(self, text):
        """見出し3"""
        return {
            "object": "block",
            "type": "heading_3",
            "heading_3": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            }
        }
    
    def _heading_4(self, text):
        """見出し4（Notionには存在しないのでboldの段落で代用）"""
        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{
                    "type": "text",
                    "text": {"content": text},
                    "annotations": {"bold": True}
                }]
            }
        }
    
    def _bulleted_list_item(self, text):
        """箇条書きリスト"""
        return {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            }
        }
    
    def _numbered_list_item(self, text):
        """番号付きリスト"""
        return {
            "object": "block",
            "type": "numbered_list_item",
            "numbered_list_item": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            }
        }
    
    def _to_do(self, text):
        """TODOリスト"""
        return {
            "object": "block",
            "type": "to_do",
            "to_do": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "checked": False
            }
        }
    
    def _divider(self):
        """区切り線"""
        return {
            "object": "block",
            "type": "divider",
            "divider": {}
        }


def main():
    """メイン実行関数"""
    
    print("="*80)
    print("Notionページ作成スクリプト")
    print("="*80)
    print()
    
    # 環境変数から取得を試みる
    token = os.environ.get('NOTION_TOKEN')
    parent_page_id = os.environ.get('NOTION_PARENT_PAGE_ID')
    
    # 環境変数が設定されていない場合は入力を促す
    if not token:
        print("⚠️ 環境変数 NOTION_TOKEN が設定されていません")
        print()
        token = input("Notion Integration Token を入力してください: ").strip()
    
    if not parent_page_id:
        print("⚠️ 環境変数 NOTION_PARENT_PAGE_ID が設定されていません")
        print()
        parent_page_id = input("親ページID（marketing配下のページID）を入力してください: ").strip()
    
    print()
    print("Notionページを作成しています...")
    print()
    
    try:
        creator = NotionPageCreator(token=token, parent_page_id=parent_page_id)
        result = creator.create_marketing_kpi_page()
        
        if result['success']:
            print()
            print("="*80)
            print("✅ 成功！以下のURLからアクセスできます：")
            print()
            print(f"🔗 {result['url']}")
            print("="*80)
        else:
            print()
            print("❌ ページの作成に失敗しました")
            print(f"エラー: {result.get('error')}")
    
    except Exception as e:
        print(f"❌ エラーが発生しました: {str(e)}")
        print()
        print("【トラブルシューティング】")
        print("1. Notion Integration Tokenが正しいか確認してください")
        print("2. 親ページIDが正しいか確認してください")
        print("3. IntegrationがページにアクセスできるようConnectされているか確認してください")


if __name__ == "__main__":
    main()

