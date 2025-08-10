"""
デモ用データとサンプル画像の管理
"""

import os

def get_demo_images():
    """デモ用画像のパスリストを取得"""
    demo_images = {
        "yolo": [
            {
                "name": "動物園の風景",
                "path": "assets/demo_images/zoo_scene.jpg",
                "description": "様々な動物が写った動物園の写真"
            },
            {
                "name": "交差点の様子", 
                "path": "assets/demo_images/street_scene.jpg",
                "description": "車や人、信号などがある街の交差点"
            },
            {
                "name": "リビングルーム",
                "path": "assets/demo_images/living_room.jpg", 
                "description": "ソファ、テーブル、テレビなどがある部屋"
            }
        ],
        "clip": [
            {
                "name": "可愛い犬の写真",
                "path": "assets/demo_images/dog.jpg",
                "description": "ふわふわの犬が写った写真"
            },
            {
                "name": "美しい風景",
                "path": "assets/demo_images/landscape.jpg",
                "description": "山や海が見える自然の風景"
            },
            {
                "name": "美味しそうな料理",
                "path": "assets/demo_images/food.jpg",
                "description": "色とりどりの料理が並んだ写真"
            }
        ]
    }
    
    return demo_images

def get_demo_texts():
    """デモ用テキストセットを取得"""
    demo_texts = {
        "animals": {
            "texts": ["いぬ", "ねこ", "とり"],
            "description": "動物の名前で比較"
        },
        "transportation": {
            "texts": ["くるま", "でんしゃ", "ひこうき"], 
            "description": "乗り物の名前で比較"
        },
        "food": {
            "texts": ["おいしそう", "あまそう", "からそう"],
            "description": "食べ物の特徴で比較"
        },
        "emotions": {
            "texts": ["たのしい", "かなしい", "おこった"],
            "description": "感情表現で比較"
        },
        "colors": {
            "texts": ["あかい", "あおい", "きいろい"],
            "description": "色の名前で比較"
        }
    }
    
    return demo_texts

def get_sample_combinations():
    """推奨される画像とテキストの組み合わせ"""
    combinations = [
        {
            "image": "dog.jpg",
            "texts": ["いぬ", "ねこ", "うま"],
            "explanation": "犬の写真で動物の名前を比較します"
        },
        {
            "image": "landscape.jpg", 
            "texts": ["うつくしい", "さむそう", "あつそう"],
            "explanation": "風景写真で感想を比較します"
        },
        {
            "image": "food.jpg",
            "texts": ["おいしそう", "あまそう", "しょっぱそう"], 
            "explanation": "料理の写真で味の印象を比較します"
        }
    ]
    
    return combinations

def check_demo_files():
    """デモファイルの存在確認"""
    demo_images = get_demo_images()
    missing_files = []
    
    for category, images in demo_images.items():
        for image_info in images:
            if not os.path.exists(image_info["path"]):
                missing_files.append(image_info["path"])
    
    return missing_files

def create_placeholder_images():
    """プレースホルダー画像の作成（実際の画像がない場合）"""
    from PIL import Image, ImageDraw, ImageFont
    import os
    
    # ディレクトリ作成
    os.makedirs("assets/demo_images", exist_ok=True)
    
    placeholder_configs = [
        {"name": "zoo_scene.jpg", "text": "Zoo Scene\n(Demo)", "color": "#4ECDC4"},
        {"name": "street_scene.jpg", "text": "Street Scene\n(Demo)", "color": "#FF6B6B"},
        {"name": "living_room.jpg", "text": "Living Room\n(Demo)", "color": "#45B7D1"},
        {"name": "dog.jpg", "text": "Dog Photo\n(Demo)", "color": "#96CEB4"},
        {"name": "landscape.jpg", "text": "Landscape\n(Demo)", "color": "#FFEAA7"},
        {"name": "food.jpg", "text": "Food Photo\n(Demo)", "color": "#DDA0DD"}
    ]
    
    for config in placeholder_configs:
        file_path = f"assets/demo_images/{config['name']}"
        if not os.path.exists(file_path):
            # プレースホルダー画像作成
            img = Image.new('RGB', (400, 300), color=config['color'])
            draw = ImageDraw.Draw(img)
            
            # テキスト描画
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
            except:
                font = ImageFont.load_default()
            
            # テキストサイズ取得して中央配置
            bbox = draw.textbbox((0, 0), config['text'], font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (400 - text_width) // 2
            y = (300 - text_height) // 2
            
            draw.text((x, y), config['text'], fill='white', font=font)
            img.save(file_path)
            print(f"✅ プレースホルダー画像作成: {file_path}")

if __name__ == "__main__":
    # テスト実行
    print("📁 デモデータ確認中...")
    missing = check_demo_files()
    if missing:
        print(f"⚠️  不足ファイル: {missing}")
        print("🎨 プレースホルダー画像を作成します...")
        create_placeholder_images()
    else:
        print("✅ すべてのデモファイルが揃っています！")