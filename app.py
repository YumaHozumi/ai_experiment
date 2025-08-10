"""
AI体験パーク - メインアプリケーション
YOLO物体検出とCLIP画像・テキスト関連性分析を体験できるWebアプリ
"""

import gradio as gr
import torch
from src.yolo_detector import YOLODetector
from src.clip_analyzer import CLIPAnalyzer
from src.ui_components import create_ai_doctor_message, create_emotion_feedback
from utils.demo_data import get_demo_images, get_demo_texts

def main():
    """メインアプリケーションの起動"""
    
    # デバイス設定
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"使用デバイス: {device}")
    
    # モデル初期化
    print("🤖 モデル初期化中...")
    yolo_detector = YOLODetector(device=device)
    clip_analyzer = CLIPAnalyzer(device=device)
    
    # デモデータ取得
    demo_images = get_demo_images()
    demo_texts = get_demo_texts()
    
    # 物体検出処理関数
    def process_yolo_detection(image):
        if image is None:
            return None, "画像をアップロードしてください！"
        
        result_img, feedback = yolo_detector.detect_objects(image)
        return result_img, feedback
    
    # CLIP分析処理関数
    def process_clip_analysis(image, text1, text2, text3):
        if image is None:
            return None, "画像をアップロードしてください！"
        
        if not all([text1.strip(), text2.strip(), text3.strip()]):
            return None, "3つのテキストをすべて入力してください！"
        
        result_chart, feedback = clip_analyzer.analyze_similarity(image, text1, text2, text3)
        return result_chart, feedback
    
    # Gradioインターフェース構築
    with gr.Blocks(
        title="AI体験パーク", 
        css="""
        .ai-doctor { 
            background: linear-gradient(45deg, #e3f2fd, #f3e5f5); 
            border-radius: 10px; 
            padding: 15px; 
            margin: 10px 0;
            color: #1a1a1a !important;
            text-shadow: 0 0 2px rgba(255, 255, 255, 0.8);
            font-weight: 500 !important;
        }
        .ai-doctor strong {
            color: #0d47a1 !important;
            font-weight: 700 !important;
        }
        .demo-section { 
            background: #f8f9fa; 
            border-radius: 8px; 
            padding: 20px; 
        }
        """
    ) as app:
        
        gr.Markdown("# 🤖 AI体験パーク")
        gr.Markdown("### AIの面白さと可能性を、誰もが手軽に体験できる！")
        
        # AI博士の紹介メッセージ
        gr.Markdown(
            """
            <div class="ai-doctor">
            🧑‍🔬 <strong>AI博士</strong>: こんにちは！私がAI博士です。
            今日は一緒にAIの不思議な世界を探検しましょう！
            </div>
            """,
            elem_classes=["ai-doctor"]
        )
        
        # メインタブ
        with gr.Tab("🎯 物体検出 (YOLO)"):
            with gr.Tab("📚 お手本デモ"):
                gr.Markdown("### 🎯 YOLOによる物体検出デモ")
                gr.Markdown(create_ai_doctor_message("yolo_demo"))
                
                with gr.Row():
                    with gr.Column():
                        demo_img = gr.Image(value="assets/demo_images/zoo_scene.jpg", label="デモ画像")
                    with gr.Column():
                        gr.Markdown("**YOLOとは？**")
                        gr.Markdown("- 'You Only Look Once'の略")
                        gr.Markdown("- 画像を一度見るだけで複数の物体を同時に検出")
                        gr.Markdown("- リアルタイム処理が可能な高速AI")
                
            with gr.Tab("🚀 じぶんで挑戦"):
                gr.Markdown("### あなたの画像で物体検出に挑戦！")
                gr.Markdown(create_ai_doctor_message("encouragement"))
                
                with gr.Row():
                    with gr.Column():
                        yolo_input = gr.Image(label="画像をアップロード", type="pil")
                        yolo_btn = gr.Button("🎯 物体検出を実行！")
                    
                    with gr.Column():
                        yolo_output = gr.Image(label="検出結果")
                        yolo_feedback = gr.Textbox(
                            label="🤖 AI博士からのフィードバック", 
                            lines=6, 
                            interactive=False
                        )
                
                # イベント接続
                yolo_btn.click(
                    fn=process_yolo_detection,
                    inputs=yolo_input,
                    outputs=[yolo_output, yolo_feedback]
                )
        
        with gr.Tab("🔗 ことばと画像のAI (CLIP)"):
            with gr.Tab("📚 お手本デモ"):
                gr.Markdown("### 🔗 CLIPによる画像・テキスト関連性デモ")
                gr.Markdown(create_ai_doctor_message("clip_demo"))
                
                with gr.Row():
                    with gr.Column():
                        demo_clip_img = gr.Image(value="assets/demo_images/dog.jpg", label="デモ画像")
                    with gr.Column():
                        gr.Markdown("**CLIPとは？**")
                        gr.Markdown("- 画像と言葉を同じ空間で理解するAI")
                        gr.Markdown("- 事前に学習していない組み合わせも理解可能")
                        gr.Markdown("- 人間のような柔軟な理解力")
                
            with gr.Tab("🚀 じぶんで挑戦"):
                gr.Markdown("### あなたの画像と言葉で関連性を調べよう！")
                gr.Markdown(create_ai_doctor_message("encouragement"))
                
                with gr.Row():
                    with gr.Column():
                        clip_input = gr.Image(label="画像をアップロード", type="pil")
                        
                        with gr.Row():
                            text1 = gr.Textbox(label="テキスト1", placeholder="例: いぬ")
                            text2 = gr.Textbox(label="テキスト2", placeholder="例: ねこ")
                            text3 = gr.Textbox(label="テキスト3", placeholder="例: くるま")
                        
                        clip_btn = gr.Button("🔗 関連性を分析！")
                    
                    with gr.Column():
                        clip_output = gr.Image(label="分析結果（円グラフ）")
                        clip_feedback = gr.Textbox(
                            label="🤖 AI博士からのフィードバック", 
                            lines=8, 
                            interactive=False
                        )
                
                # イベント接続
                clip_btn.click(
                    fn=process_clip_analysis,
                    inputs=[clip_input, text1, text2, text3],
                    outputs=[clip_output, clip_feedback]
                )
    
    return app

if __name__ == "__main__":
    # 基本テスト実行
    print("🚀 AI体験パーク を起動中...")
    app = main()
    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        debug=False,
        show_error=True
    )