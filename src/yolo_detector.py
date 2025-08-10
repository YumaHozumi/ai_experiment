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
        
        # 画像サイズ取得
        img_width, img_height = image.size
        img_area = img_width * img_height
        
        # 画像サイズに基づくスケール係数計算
        # 基準: 640x640 (約40万ピクセル) を1.0とする
        scale_factor = max(0.5, min(3.0, (img_area / 409600) ** 0.5))
        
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
                
                # バウンディングボックスの線の太さを画像サイズに応じて調整
                line_width = max(1, int(3 * scale_factor))
                
                # バウンディングボックス描画
                draw.rectangle([x1, y1, x2, y2], outline=color, width=line_width)
                
                # ラベル描画
                label = f"{class_name} {confidence:.2f}"
                
                # フォントサイズを画像サイズとボックスサイズの両方に応じて調整
                box_width = x2 - x1
                box_height = y2 - y1
                box_area = box_width * box_height
                
                # 基本フォントサイズを画像サイズに応じて調整
                base_font_size = max(10, int(16 * scale_factor))
                
                # ボックスサイズに応じてさらに調整（小さすぎるボックスではフォントを小さく）
                if box_area < (img_area * 0.01):  # ボックスが画像の1%以下の場合
                    font_size = max(8, int(base_font_size * 0.7))
                elif box_area > (img_area * 0.25):  # ボックスが画像の25%以上の場合
                    font_size = int(base_font_size * 1.3)
                else:
                    font_size = base_font_size
                
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", font_size)
                except:
                    try:
                        # macOS以外の場合の代替フォント
                        font = ImageFont.truetype("arial.ttf", font_size)
                    except:
                        font = ImageFont.load_default()
                
                # ラベル位置を調整（画像の端での描画対応）
                label_y_offset = max(5, int(25 * scale_factor))
                label_y = max(0, y1 - label_y_offset)
                
                # ラベル背景のサイズを取得
                bbox = draw.textbbox((x1, label_y), label, font=font)
                
                # ラベル背景を半透明にして視認性向上
                from PIL import ImageColor
                bg_color = ImageColor.getrgb(color)
                
                # ラベル背景描画（パディング追加）
                padding = max(2, int(3 * scale_factor))
                draw.rectangle([
                    bbox[0] - padding, 
                    bbox[1] - padding, 
                    bbox[2] + padding, 
                    bbox[3] + padding
                ], fill=color)
                
                # ラベルテキスト描画
                draw.text((x1, label_y), label, fill="white", font=font)
        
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