import os
import sys

import torch
import gradio as gr
from PIL import Image
from torchvision import transforms

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.models import get_model
from src.dataset import CLASSES, CLASS_TO_IDX, get_val_transform

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS_DIR = os.path.join(ROOT_DIR, 'weights')

# 自动检测可用权重文件
def find_weight_files():
    """在weights目录中查找可用的模型权重"""
    if not os.path.exists(WEIGHTS_DIR):
        return {}
    weights = {}
    for f in os.listdir(WEIGHTS_DIR):
        if f.endswith('.pth'):
            # 从文件名提取模型名
            for model_name in ['resnet18', 'vgg16', 'alexnet']:
                if model_name in f:
                    weights[model_name] = f
                    break
    return weights

WEIGHT_FILES = find_weight_files()

# 加载模型
def load_model(model_name):
    """加载指定模型"""
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = get_model(model_name, num_classes=len(CLASSES), pretrained=False)
    model = model.to(device)

    if model_name in WEIGHT_FILES:
        weight_path = os.path.join(WEIGHTS_DIR, WEIGHT_FILES[model_name])
        checkpoint = torch.load(weight_path, map_location=device, weights_only=False)
        model.load_state_dict(checkpoint['model_state_dict'])
        info = f"已加载训练权重: {WEIGHT_FILES[model_name]} (最佳验证准确率: {checkpoint.get('best_val_acc', 'N/A'):.4f})"
    else:
        model = get_model(model_name, num_classes=len(CLASSES), pretrained=True)
        model = model.to(device)
        info = f"未找到训练权重，使用预训练模型 (ImageNet)"

    model.eval()
    return model, device, info

# 默认加载 ResNet18
current_model, device, model_info = load_model('resnet18')
print(f"模型加载完成: {model_info}")

def predict(image):
    """预测图片类别"""
    if image is None:
        return {}

    transform = get_val_transform(224)
    img_tensor = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        outputs = current_model(img_tensor)
        probs = torch.nn.functional.softmax(outputs[0], dim=0)

    results = {CLASSES[i]: float(probs[i]) for i in range(len(CLASSES))}
    sorted_results = dict(sorted(results.items(), key=lambda x: x[1], reverse=True))
    return sorted_results

def switch_model(model_name):
    """切换模型"""
    global current_model, device, model_info
    current_model, device, model_info = load_model(model_name)
    return f"已切换至 {model_name.upper()}: {model_info}"

# ========== Gradio 界面 ==========
with gr.Blocks(title="动物图像分类系统") as demo:
    gr.Markdown("""
    # 🐾 动物图像分类系统

    基于 PyTorch 实现的动物图像分类系统，支持 AlexNet、VGG16、ResNet18 三种模型。
    可识别 10 种动物：狗、猫、马、蜘蛛、蝴蝶、鸡、羊、牛、松鼠、大象。
    """)

    with gr.Row():
        with gr.Column(scale=1):
            model_selector = gr.Dropdown(
                choices=['resnet18', 'vgg16', 'alexnet'],
                value='resnet18',
                label='选择模型'
            )
            model_status = gr.Textbox(value=model_info, label="模型状态", interactive=False)
            model_selector.change(fn=switch_model, inputs=model_selector, outputs=model_status)

            input_image = gr.Image(type='pil', label="上传动物图片", image_mode='RGB')
            predict_btn = gr.Button("🔍 开始识别", variant="primary", size="lg")

        with gr.Column(scale=1):
            label_output = gr.Label(label="预测结果（置信度）", num_top_classes=5)

    predict_btn.click(fn=predict, inputs=input_image, outputs=label_output)

    gr.Markdown("""
    ---
    ### 📋 使用说明
    1. 从下拉菜单选择模型（ResNet18 / VGG16 / AlexNet）
    2. 上传一张动物图片（支持 JPG、PNG 格式）
    3. 点击"开始识别"按钮查看预测结果
    4. 结果按置信度从高到低排列，显示 Top-5 类别
    """)

if __name__ == '__main__':
    demo.launch(server_name='0.0.0.0', server_port=7860, share=False)
