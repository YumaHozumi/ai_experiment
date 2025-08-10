"""
YOLO物体検出機能の実装
"""

from ultralytics import YOLO
import numpy as np
from PIL import Image, ImageDraw, ImageFont

class YOLODetector:
    """YOLO物体検出クラス"""
    
    def __init__(self, model_name="yolov8n", device="cpu"):
        """
        初期化
        Args:
            model_name: 使用するYOLOモデル名
            device: 実行デバイス
        """
        self.device = device
        print(f"YOLODetector初期化中... (device: {device})")
        
        try:
            # モデルを自動ダウンロード（Hugging Face Spaces対応）
            self.model = YOLO(model_name)
            self.model.to(device)
            print("✅ YOLOモデル読み込み完了")
        except Exception as e:
            print(f"❌ YOLOモデル読み込み失敗: {e}")
            self.model = None
    
    def detect_objects(self, image_path_or_array):
        """
        物体検出実行
        Args:
            image_path_or_array: 画像パスまたは画像配列
        Returns:
            検出結果描画済み画像, 感情フィードバック文字列
        """
        if self.model is None:
            return None, "😅 モデルが読み込まれていません..."
        
        try:
            # 物体検出実行
            results = self.model(image_path_or_array)
            
            # 結果を画像に描画
            annotated_image = self._draw_detections(image_path_or_array, results[0])
            
            # 感情フィードバック生成
            emotion_feedback = self._generate_emotion_feedback(results[0])
            
            return annotated_image, emotion_feedback
            
        except Exception as e:
            return None, f"😞 検出処理でエラーが発生しました: {str(e)}"
    
    def _draw_detections(self, original_image, results):
        """検出結果を画像に描画"""
        # PIL Imageに変換
        if isinstance(original_image, str):
            image = Image.open(original_image)
        elif isinstance(original_image, np.ndarray):
            image = Image.fromarray(original_image)
        else:
            image = original_image.copy()
        
        draw = ImageDraw.Draw(image)
        
        # カラーパレット（物体種類ごとの色）
        colors = [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7",
            "#DDA0DD", "#98D8C8", "#FDCB6E", "#6C5CE7", "#A29BFE"
        ]
        
        if results.boxes is not None:
            boxes = results.boxes
            for i, box in enumerate(boxes):
                # バウンディングボックス座標
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                
                # クラス名と信頼度
                class_id = int(box.cls[0].cpu().numpy())
                confidence = float(box.conf[0].cpu().numpy())
                class_name = self.model.names[class_id]
                
                # 色選択
                color = colors[class_id % len(colors)]
                
                # バウンディングボックス描画
                draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
                
                # ラベル描画
                label = f"{class_name} {confidence:.2f}"
                # フォントサイズを画像サイズに応じて調整
                font_size = max(12, min(24, int((x2-x1) * 0.1)))
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", font_size)
                except:
                    font = ImageFont.load_default()
                
                # ラベル背景
                bbox = draw.textbbox((x1, y1-25), label, font=font)
                draw.rectangle(bbox, fill=color)
                draw.text((x1, y1-25), label, fill="white", font=font)
        
        return image
    
    def _generate_emotion_feedback(self, results):
        """感情フィードバック生成"""
        if results.boxes is None or len(results.boxes) == 0:
            return "🤔 あれ？物体が見つかりませんでした...もう少し明確な物体がある画像を試してみてください！"
        
        num_objects = len(results.boxes)
        confidence_avg = float(results.boxes.conf.mean().cpu().numpy())
        
        # 検出された物体の種類
        class_names = [self.model.names[int(box.cls[0].cpu().numpy())] for box in results.boxes]
        unique_classes = list(set(class_names))
        
        # 感情フィードバック生成
        if confidence_avg > 0.8:
            emotion = "😊 すごい！とても自信を持って検出できました！"
        elif confidence_avg > 0.6:
            emotion = "🙂 なかなか良い感じで検出できました！"
        else:
            emotion = "😐 検出はできましたが、ちょっと自信がありません..."
        
        feedback = f"{emotion}\n\n"
        feedback += f"🎯 検出した物体数: {num_objects}個\n"
        feedback += f"📊 平均信頼度: {confidence_avg:.1%}\n"
        feedback += f"🏷️ 見つかった種類: {', '.join(unique_classes)}"
        
        return feedback