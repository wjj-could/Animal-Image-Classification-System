import os
import sys

import torch
import streamlit as st
from PIL import Image
from torchvision import transforms

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.models import get_model
from src.dataset import CLASSES, CLASS_TO_IDX, get_val_transform

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS_DIR = os.path.join(ROOT_DIR, "weights")

# 页面配置
st.set_page_config(
    page_title="动物图像分类系统",
    page_icon="🐾",
    layout="wide"
)

st.title("🐾 动物图像分类系统")
st.markdown("基于 PyTorch 的深度学习动物分类系统，支持 **AlexNet / VGG16 / ResNet18** 三种模型，可识别 10 种常见动物。")

# 自动检测可用权重文件
def find_weight_files():
    if not os.path.exists(WEIGHTS_DIR):
        return {}
    weights = {}
    for f in os.listdir(WEIGHTS_DIR):
        if f.endswith(".pth"):
            for model_name in ["resnet18", "vgg16", "alexnet"]:
                if model_name in f:
                    weights[model_name] = f
                    break
    return weights

WEIGHT_FILES = find_weight_files()

@st.cache_resource
def load_model(model_name):
    """加载指定模型（缓存）"""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = get_model(model_name, num_classes=len(CLASSES), pretrained=False)
    model = model.to(device)

    if model_name in WEIGHT_FILES:
        weight_path = os.path.join(WEIGHTS_DIR, WEIGHT_FILES[model_name])
        checkpoint = torch.load(weight_path, map_location=device, weights_only=False)
        model.load_state_dict(checkpoint["model_state_dict"])
        info = f"已加载训练权重: {WEIGHT_FILES[model_name]} (最佳验证准确率: {checkpoint.get('best_val_acc', 0):.2%})"
    else:
        model = get_model(model_name, num_classes=len(CLASSES), pretrained=True)
        model = model.to(device)
        info = "未找到训练权重，使用 ImageNet 预训练模型"

    model.eval()
    return model, device, info

@st.cache_resource
def get_default_model():
    return load_model("resnet18")

# 侧边栏 - 模型选择
st.sidebar.header("⚙️ 模型配置")
model_name = st.sidebar.selectbox(
    "选择模型",
    ["resnet18", "vgg16", "alexnet"],
    index=0,
    format_func=lambda x: {"resnet18": "ResNet18 (推荐)", "vgg16": "VGG16", "alexnet": "AlexNet"}[x]
)

if "current_model_name" not in st.session_state or st.session_state.current_model_name != model_name:
    st.session_state.current_model_name = model_name
    st.cache_resource.clear()
    model, device, model_info = load_model(model_name)
else:
    model, device, model_info = load_model(model_name)

st.sidebar.info(model_info)

# 预处理
transform = get_val_transform(224)

def predict_image(image):
    """预测图片"""
    img_tensor = transform(image).unsqueeze(0).to(device)
    with torch.no_grad():
        outputs = model(img_tensor)
        probs = torch.nn.functional.softmax(outputs[0], dim=0)
    results = {CLASSES[i]: float(probs[i]) for i in range(len(CLASSES))}
    return dict(sorted(results.items(), key=lambda x: x[1], reverse=True))

# 主界面
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📤 上传图片")
    uploaded_file = st.file_uploader("选择一张动物图片", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        image = Image.open(uploaded_file).convert("RGB")
        st.image(image, caption="上传的图片", use_container_width=True)

        with col2:
            st.subheader("🔍 预测结果")
            with st.spinner("正在识别..."):
                results = predict_image(image)
                sorted_results = list(results.items())

            st.write("**Top-5 预测结果:**")
            for i, (cls, prob) in enumerate(sorted_results[:5]):
                st.progress(prob, text=f"{i+1}. {cls}: {prob*100:.1f}%")

            top_class, top_prob = sorted_results[0]
            if top_prob > 0.5:
                st.success(f"✅ 预测结果: **{top_class}** (置信度: {top_prob*100:.1f}%)")
            else:
                st.warning(f"⚠️ 预测结果: **{top_class}** (置信度较低: {top_prob*100:.1f}%)")

    else:
        with col2:
            st.subheader("🔍 预测结果")
            st.info("👈 请在左侧上传一张动物图片开始识别")

# 底部说明
st.markdown("---")
st.markdown("""
### 📋 使用说明
1. 从左侧侧边栏选择模型（ResNet18 / VGG16 / AlexNet）
2. 上传一张动物图片（支持 JPG、PNG 格式）
3. 系统会自动识别并显示 Top-5 预测结果

### 🐶 可识别动物
狗、猫、马、蜘蛛、蝴蝶、鸡、羊、牛、松鼠、大象
""")
