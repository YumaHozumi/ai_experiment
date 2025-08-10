"""
UI共通コンポーネント
"""

def create_emotion_feedback(confidence=0.5, num_objects=0, context="general"):
    """感情フィードバックを生成"""
    
    if context == "yolo":
        if num_objects == 0:
            return "🤔 あれ？物体が見つかりませんでした...もう少し明確な物体がある画像を試してみてください！"
        elif confidence > 0.8:
            return f"😊 すごい！{num_objects}個の物体をとても自信を持って検出できました！"
        elif confidence > 0.6:
            return f"🙂 なかなか良い感じ！{num_objects}個の物体を検出しました。"
        else:
            return f"😐 {num_objects}個の物体を検出しましたが、ちょっと自信がありません..."
    
    elif context == "clip":
        if confidence > 0.7:
            return "😍 これは素晴らしい！とても強い関連性を感じます！"
        elif confidence > 0.5:
            return "😊 なるほど！しっかりとした関連性がありますね！"
        else:
            return "🤔 うーん、判断が難しいです...もう少し対照的な言葉で試してみてください！"
    
    return "🤖 AIが一生懸命考えています..."

def create_demo_explanation(demo_type):
    """デモ説明文を生成"""
    
    explanations = {
        "yolo": """
        ### 🎯 物体検出（YOLO）について
        
        **YOLOとは？**
        - "You Only Look Once"の略
        - 画像を一度見るだけで複数の物体を同時に検出
        - リアルタイム処理が可能な高速AI
        
        **できること：**
        - 人、車、動物、家具など80種類以上の物体を検出
        - 物体の位置を正確な四角い枠で表示
        - 検出の信頼度も同時に表示
        """,
        
        "clip": """
        ### 🔗 画像・テキスト関連性分析（CLIP）について
        
        **CLIPとは？**
        - 画像と言葉を同じ空間で理解するAI
        - 事前に学習していない組み合わせも理解可能
        - 人間のような柔軟な理解力
        
        **できること：**
        - 画像と複数のテキストの関連性を数値化
        - 最も関連性の高いテキストを特定
        - 直感的な円グラフで結果を可視化
        """
    }
    
    return explanations.get(demo_type, "説明を準備中...")

def format_results_display(results, result_type):
    """結果表示のフォーマット"""
    
    if result_type == "yolo" and results:
        # YOLO結果のフォーマット
        formatted = "## 🎯 検出結果\n\n"
        # 実際の結果を基に詳細フォーマットを実装
        
    elif result_type == "clip" and results:
        # CLIP結果のフォーマット
        formatted = "## 🔗 関連性分析結果\n\n"
        # 実際の結果を基に詳細フォーマットを実装
        
    return formatted