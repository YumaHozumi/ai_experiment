"""
CLIP画像・テキスト関連性分析機能の実装
"""

import torch
from transformers import CLIPProcessor, CLIPModel
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import io

class CLIPAnalyzer:
    """CLIP画像・テキスト関連性分析クラス"""
    
    def __init__(self, model_name="openai/clip-vit-base-patch32", device="cpu"):
        """
        初期化
        Args:
            model_name: 使用するCLIPモデル名
            device: 実行デバイス
        """
        self.device = device
        print(f"CLIPAnalyzer初期化中... (device: {device})")
        
        try:
            self.model = CLIPModel.from_pretrained(model_name)
            self.processor = CLIPProcessor.from_pretrained(model_name)
            self.model.to(device)
            print("✅ CLIPモデル読み込み完了")
        except Exception as e:
            print(f"❌ CLIPモデル読み込み失敗: {e}")
            self.model = None
            self.processor = None
    
    def analyze_similarity(self, image, text1, text2, text3):
        """
        画像と3つのテキストの関連性分析
        Args:
            image: 画像（PIL Image、パス、またはnumpy array）
            text1, text2, text3: 比較するテキスト
        Returns:
            棒グラフ画像, 感情フィードバック文字列
        """
        if self.model is None or self.processor is None:
            return None, "😅 モデルが読み込まれていません..."
        
        try:
            # 入力処理
            if isinstance(image, str):
                image = Image.open(image)
            elif isinstance(image, np.ndarray):
                image = Image.fromarray(image)
            
            texts = [text1, text2, text3]
            
            # 空のテキストをチェック
            valid_texts = [text for text in texts if text.strip()]
            if len(valid_texts) < 3:
                return None, "😅 3つのテキストをすべて入力してください！"
            
            # CLIPで類似度計算
            inputs = self.processor(
                text=texts, 
                images=image, 
                return_tensors="pt", 
                padding=True
            ).to(self.device)
            
            with torch.no_grad():
                outputs = self.model(**inputs)
                # 画像とテキストの類似度を計算
                logits_per_image = outputs.logits_per_image  # shape: [1, 3]
                probs = logits_per_image.softmax(dim=-1).cpu().numpy()[0]
            
            # 棒グラフ生成
            bar_chart = self._create_bar_chart(texts, probs)
            
            # 感情フィードバック生成
            emotion_feedback = self._generate_emotion_feedback(texts, probs)
            
            return bar_chart, emotion_feedback
            
        except Exception as e:
            return None, f"😞 分析処理でエラーが発生しました: {str(e)}"
    
    def _create_pie_chart(self, texts, probabilities):
        """円グラフ作成"""
        # カラーパレット
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        
        # 日本語フォント設定
        plt.rcParams['font.family'] = ['Arial Unicode MS', 'Hiragino Sans', 'DejaVu Sans']
        
        # 円グラフ作成
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # パーセンテージ表示用のラベル
        labels = [f"{text}\n{prob:.1%}" for text, prob in zip(texts, probabilities)]
        
        wedges, texts_objects, autotexts = ax.pie(
            probabilities, 
            labels=labels,
            colors=colors,
            autopct='',  # パーセンテージは既にラベルに含めた
            startangle=90,
            textprops={'fontsize': 12, 'weight': 'bold'}
        )
        
        # タイトル（英語にしてフォント問題を回避）
        ax.set_title('Image-Text Similarity Analysis', fontsize=16, weight='bold', pad=20)
        
        # 図を綺麗に調整
        plt.tight_layout()
        
        # PIL Imageに変換
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        pie_image = Image.open(buf)
        plt.close()
        
        return pie_image
    
    def _create_bar_chart(self, texts, probabilities):
        """棒グラフ作成"""
        # カラーパレット
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        
        # 日本語フォント設定
        plt.rcParams['font.family'] = ['Arial Unicode MS', 'Hiragino Sans', 'DejaVu Sans']

        # 棒グラフ作成
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # 確率の降順でソート
        sorted_indices = np.argsort(probabilities)[::-1]
        sorted_texts = [texts[i] for i in sorted_indices]
        sorted_probs = [probabilities[i] for i in sorted_indices]
        sorted_colors = [colors[i] for i in sorted_indices]
        
        # パーセンテージ表示用のラベル
        labels = [f"{text}\n{prob:.1%}" for text, prob in zip(sorted_texts, sorted_probs)]

        # 棒グラフ作成
        ax.bar(labels, sorted_probs, color=sorted_colors)
        
        # タイトル（英語にしてフォント問題を回避）
        ax.set_title('Image-Text Similarity Analysis', fontsize=16, weight='bold', pad=20)
        
        # 図を綺麗に調整
        plt.tight_layout()
        
        # PIL Imageに変換
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        bar_image = Image.open(buf)
        plt.close()

        return bar_image
    
    def _generate_emotion_feedback(self, texts, probabilities):
        """感情フィードバック生成"""
        # 最も関連性の高いテキストとその確率
        max_idx = np.argmax(probabilities)
        max_text = texts[max_idx]
        max_prob = probabilities[max_idx]
        
        # 信頼度による感情表現
        if max_prob > 0.7:
            emotion = "😍 わあ，これはすごい！めちゃくちゃ関連してますね！"
        elif max_prob > 0.5:
            emotion = "😊 おお，なかなかいい感じですね！関連性ありそうです！"
        elif max_prob > 0.4:
            emotion = "🙂 んー，まあまあかな．そこそこ関連してるかも．"
        else:
            emotion = "🤔 うーん，どれも似たり寄ったりですね…ちょっと分からないかも！"
        
        feedback = f"{emotion}\n\n"
        feedback += f"🎯 最も関連性が高い: 「{max_text}」({max_prob:.1%})\n\n"
        feedback += "📊 詳細結果:\n"
        
        for i, (text, prob) in enumerate(zip(texts, probabilities)):
            feedback += f"  • {text}: {prob:.1%}\n"
        
        # 結果の解釈
        if max_prob - min(probabilities) < 0.2:
            feedback += "\n💡 どのテキストも似たような関連性ですね。もう少し対照的な言葉で試してみてください！"
        else:
            feedback += f"\n💡 画像は明らかに「{max_text}」により関連していると判断しました！"
        
        return feedback