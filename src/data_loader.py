import os
import sys
import random
from collections import Counter

import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

# 添加项目根目录到路径（使 translate.py 可被导入）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from translate import translate
from src.visualize import plot_class_distribution

# 数据集路径
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw-img")

# 英文类别列表（按首字母排序）
CLASSES = sorted(set(translate.values()))

def get_english_name(italian_name):
    """将意大利语文件夹名转为英文类别名"""
    return translate.get(italian_name, italian_name)

def check_dataset():
    """检查数据集基本情况并返回统计信息"""
    categories = [d for d in os.listdir(DATA_PATH)
                  if os.path.isdir(os.path.join(DATA_PATH, d))]
    print(f"类别数量: {len(categories)}")
    print(f"类别列表(意大利语): {categories}")

    sample_counts = {}
    for cat in categories:
        cat_path = os.path.join(DATA_PATH, cat)
        count = len([f for f in os.listdir(cat_path) if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif"))])
        en_name = get_english_name(cat)
        sample_counts[cat] = count
        print(f"  {cat} ({en_name}): {count} 张图片")

    total = sum(sample_counts.values())
    print(f"\n总样本数: {total}")
    print(f"类别数: {len(categories)}")
    print(f"每类平均样本数: {total / len(categories):.1f}")

    return sample_counts, categories

def show_sample_images(categories, num_per_class=3):
    """展示每个类别的样本图片"""
    n_classes = len(categories)
    fig, axes = plt.subplots(n_classes, num_per_class,
                             figsize=(num_per_class * 2.5, n_classes * 2.5))

    for i, cat in enumerate(categories):
        cat_path = os.path.join(DATA_PATH, cat)
        images = [f for f in os.listdir(cat_path)
                  if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif"))]
        selected = random.sample(images, min(num_per_class, len(images)))

        for j, img_name in enumerate(selected):
            img_path = os.path.join(cat_path, img_name)
            img = Image.open(img_path).convert("RGB")
            ax = axes[i, j] if n_classes > 1 else axes[j]
            ax.imshow(img)
            ax.axis("off")
            if j == 0:
                en_name = get_english_name(cat)
                ax.set_ylabel(f"{cat}\n({en_name})", fontsize=10)

    plt.suptitle("Animals-10 Dataset Samples", fontsize=14)
    plt.tight_layout()
    figures_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(figures_dir, exist_ok=True)
    plt.savefig(os.path.join(figures_dir, "dataset_samples.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\n样本图片已保存至 figures/dataset_samples.png")

def analyze_image_sizes(categories, max_samples=50):
    """分析图片尺寸分布"""
    widths, heights = [], []
    for cat in categories:
        cat_path = os.path.join(DATA_PATH, cat)
        images = [f for f in os.listdir(cat_path)
                  if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif"))]
        for img_name in random.sample(images, min(max_samples, len(images))):
            img_path = os.path.join(cat_path, img_name)
            with Image.open(img_path) as img:
                w, h = img.size
                widths.append(w)
                heights.append(h)

    print(f"\n图片尺寸分析 (采样 {len(widths)} 张):")
    print(f"  宽度: min={min(widths)}, max={max(widths)}, mean={np.mean(widths):.0f}")
    print(f"  高度: min={min(heights)}, max={max(heights)}, mean={np.mean(heights):.0f}")

if __name__ == "__main__":
    sample_counts, categories = check_dataset()
    show_sample_images(categories)
    analyze_image_sizes(categories)

    # 绘制类别分布图
    figures_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    os.makedirs(figures_dir, exist_ok=True)
    en_counts = [sample_counts[cat] for cat in categories]
    en_names = [get_english_name(cat) for cat in categories]
    plot_class_distribution(en_counts, en_names,
                            os.path.join(figures_dir, "class_distribution.png"))
