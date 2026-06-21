from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

TITLE_COLOR = RGBColor(0x1A, 0x56, 0xDB)
ACCENT_COLOR = RGBColor(0x2E, 0x86, 0xAB)
DARK_COLOR = RGBColor(0x1E, 0x2A, 0x3A)
LIGHT_BG = RGBColor(0xF0, 0xF4, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY = RGBColor(0x66, 0x66, 0x66)
GREEN = RGBColor(0x27, 0xAE, 0x60)
ORANGE = RGBColor(0xE6, 0x7E, 0x22)
RED = RGBColor(0xE7, 0x4C, 0x3C)
BLUE_LIGHT = RGBColor(0xDB, 0xEA, 0xF6)


def add_background(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape_bg(slide, left, top, width, height, color, alpha=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_textbox(slide, left, top, width, height, text, font_size=18,
                color=BLACK, bold=False, alignment=PP_ALIGN.LEFT,
                font_name="Microsoft YaHei"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_bullet_list(slide, left, top, width, height, items, font_size=16,
                    color=BLACK, spacing=Pt(6), font_name="Microsoft YaHei"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = font_name
        p.space_after = spacing
        p.level = 0
    return txBox


def add_slide_number(slide, num, total=22):
    add_textbox(slide, Inches(12.0), Inches(7.0), Inches(1.2), Inches(0.4),
                f"{num}/{total}", font_size=10, color=GRAY, alignment=PP_ALIGN.RIGHT)


def add_bottom_bar(slide):
    add_shape_bg(slide, Inches(0), Inches(7.3), Inches(13.333), Inches(0.2), ACCENT_COLOR)


def add_page_title(slide, title, subtitle=None):
    add_shape_bg(slide, Inches(0.6), Inches(0.4), Inches(0.08), Inches(0.6), TITLE_COLOR)
    add_textbox(slide, Inches(0.9), Inches(0.35), Inches(11), Inches(0.7),
                title, font_size=30, color=TITLE_COLOR, bold=True)
    if subtitle:
        add_textbox(slide, Inches(0.9), Inches(0.95), Inches(11), Inches(0.5),
                    subtitle, font_size=14, color=GRAY)


def add_card(slide, left, top, width, height, title, content_lines,
             title_color=WHITE, bg_color=ACCENT_COLOR, text_color=WHITE, icon=""):
    shape = add_shape_bg(slide, left, top, width, height, bg_color)
    shape.shadow.inherit = False

    title_text = f"{icon} {title}" if icon else title
    add_textbox(slide, left + Inches(0.2), top + Inches(0.1), width - Inches(0.4), Inches(0.45),
                title_text, font_size=15, color=title_color, bold=True)

    add_bullet_list(slide, left + Inches(0.2), top + Inches(0.5),
                    width - Inches(0.4), height - Inches(0.6),
                    content_lines, font_size=12, color=text_color, spacing=Pt(3))


# ============================================================
# SLIDE 1: COVER
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
add_background(slide, DARK_COLOR)

# Large accent bar at top
add_shape_bg(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.12), TITLE_COLOR)

# Main title
add_textbox(slide, Inches(1), Inches(1.2), Inches(11.3), Inches(1.2),
            "🐾 基于深度学习的动物图像分类系统", font_size=44, color=WHITE, bold=True,
            alignment=PP_ALIGN.LEFT)

# Subtitle
add_textbox(slide, Inches(1), Inches(2.3), Inches(11.3), Inches(0.8),
            "Animal Image Classification System Based on Deep Learning",
            font_size=22, color=RGBColor(0x88, 0xAA, 0xCC), alignment=PP_ALIGN.LEFT)

# Divider line
add_shape_bg(slide, Inches(1), Inches(3.3), Inches(4), Inches(0.04), TITLE_COLOR)

# Info line
add_textbox(slide, Inches(1), Inches(3.7), Inches(11.3), Inches(0.5),
            "答辩人：XXX    指导老师：XXX    专业：XXX    日期：2026年6月",
            font_size=16, color=RGBColor(0x99, 0xAA, 0xBB), alignment=PP_ALIGN.LEFT)

# Bottom tag line
add_textbox(slide, Inches(1), Inches(5.8), Inches(11.3), Inches(0.5),
            "基于 PyTorch · AlexNet / VGG16 / ResNet18 · Gradio & Streamlit 前端展示",
            font_size=14, color=RGBColor(0x77, 0x88, 0x99), alignment=PP_ALIGN.LEFT)

# Accent bottom bar
add_shape_bg(slide, Inches(0), Inches(7.2), Inches(13.333), Inches(0.3), TITLE_COLOR)

add_slide_number(slide, 1)

# ============================================================
# SLIDE 2: TABLE OF CONTENTS
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "目  录", "CONTENTS")
add_bottom_bar(slide)

toc_items = [
    ("01", "项目背景与研究意义", "项目选题背景、现实需求与应用价值"),
    ("02", "系统总体架构", "技术栈选型、系统模块划分与工作流程"),
    ("03", "数据集介绍", "Animals-10 数据集、数据预处理与增强策略"),
    ("04", "模型设计与实现", "AlexNet / VGG16 / ResNet18 三种模型详解"),
    ("05", "迁移学习策略", "ImageNet 预训练 + 微调策略"),
    ("06", "训练流程与优化", "超参数配置、学习率调度、早停机制"),
    ("07", "实验结果与分析", "训练曲线、混淆矩阵、三模型对比"),
    ("08", "Web前端展示系统", "Gradio & Streamlit 双端可视化"),
    ("09", "工程化与部署", "一键脚本、自动化流程、环境管理"),
    ("10", "总结与展望", "项目成果总结、创新点、未来改进方向"),
]

for i, (num, title, desc) in enumerate(toc_items):
    row = i // 2
    col = i % 2
    left = Inches(0.8) + col * Inches(6.2)
    top = Inches(1.8) + row * Inches(0.88)

    # Number circle
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top + Inches(0.02),
                                     Inches(0.5), Inches(0.5))
    circle.fill.solid()
    circle.fill.fore_color.rgb = TITLE_COLOR
    circle.line.fill.background()
    tf = circle.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.text = num
    p.font.size = Pt(14)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

    add_textbox(slide, left + Inches(0.65), top, Inches(5), Inches(0.35),
                title, font_size=17, color=DARK_COLOR, bold=True)
    add_textbox(slide, left + Inches(0.65), top + Inches(0.38), Inches(5), Inches(0.35),
                desc, font_size=11, color=GRAY)

add_slide_number(slide, 2)

# ============================================================
# SLIDE 3: PROJECT BACKGROUND
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "1. 项目背景与研究意义", "PROJECT BACKGROUND & SIGNIFICANCE")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.4),
         "研究背景", [
             "▸ 深度学习在计算机视觉领域取得突破性进展",
             "▸ 卷积神经网络(CNN)在图像分类中表现优异",
             "▸ ImageNet竞赛推动了AlexNet/VGG/ResNet等经典模型",
             "▸ 动物识别在生态监测、智慧农业、安防等领域广泛应用",
             "▸ 野生动物监测、宠物识别、畜牧业管理等场景需求迫切",
             "▸ 传统图像识别方法准确率低，难以满足实际需求",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(2.4),
         "项目价值", [
             "▸ 理论价值：对比研究三种经典CNN架构的性能差异",
             "▸ 技术价值：实践迁移学习、数据增强、模型优化等技巧",
             "▸ 工程价值：构建从数据到部署的完整深度学习流水线",
             "▸ 应用价值：可扩展至医疗影像、缺陷检测、智能安防等场景",
             "▸ 教育价值：为深度学习教学提供完整的案例参考",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(0.6), Inches(4.4), Inches(5.8), Inches(1.8),
         "技术路线", [
             "▸ 编程语言：Python 3",
             "▸ 深度学习框架：PyTorch + torchvision",
             "▸ 数据处理：PIL / OpenCV / NumPy",
             "▸ 可视化：Matplotlib + Seaborn",
             "▸ 前端展示：Gradio + Streamlit",
         ], bg_color=DARK_COLOR)

add_card(slide, Inches(6.9), Inches(4.4), Inches(5.8), Inches(1.8),
         "10种分类动物", [
             "🐶 狗(Dog)  🐱 猫(Cat)  🐴 马(Horse)",
             "🕷️ 蜘蛛(Spider)  🦋 蝴蝶(Butterfly)  🐔 鸡(Chicken)",
             "🐑 羊(Sheep)  🐄 牛(Cow)  🐿️ 松鼠(Squirrel)  🐘 大象(Elephant)",
         ], bg_color=ORANGE)

add_slide_number(slide, 3)

# ============================================================
# SLIDE 4: SYSTEM ARCHITECTURE
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "2. 系统总体架构", "SYSTEM ARCHITECTURE OVERVIEW")
add_bottom_bar(slide)

layers = [
    ("数据层", "Animals-10 Dataset\n(~26,000 images)\n数据检查 · 清洗 · 增强", TITLE_COLOR),
    ("模型层", "AlexNet · VGG16 · ResNet18\nImageNet预训练 · 迁移学习\n交叉熵损失 · Adam优化器", ACCENT_COLOR),
    ("训练层", "训练/验证拆分(80/20)\n早停机制 · StepLR调度\n模型Checkpoint保存", RGBColor(0x8E, 0x44, 0xAD)),
    ("可视化层", "训练Loss/Acc曲线\n归一化混淆矩阵\n类别分布 · 模型对比图", GREEN),
    ("应用层", "Gradio Web界面(:7860)\nStreamlit Web界面(:8501)\n模型切换 · 实时推理", ORANGE),
]

for i, (layer, desc, color) in enumerate(layers):
    left = Inches(0.4) + i * Inches(2.55)
    top = Inches(1.9)

    add_shape_bg(slide, left, top, Inches(2.35), Inches(0.5), color)
    add_textbox(slide, left, top, Inches(2.35), Inches(0.5),
                layer, font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

    box = add_shape_bg(slide, left, top + Inches(0.5), Inches(2.35), Inches(2.2), LIGHT_BG)
    box.line.color.rgb = color
    box.line.width = Pt(1.5)

    add_textbox(slide, left + Inches(0.1), top + Inches(0.65), Inches(2.15), Inches(2.0),
                desc, font_size=12, color=DARK_COLOR, alignment=PP_ALIGN.CENTER)

    if i < len(layers) - 1:
        arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                        left + Inches(2.35), top + Inches(0.95),
                                        Inches(0.2), Inches(0.3))
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = GRAY
        arrow.line.fill.background()

add_bullet_list(slide, Inches(0.6), Inches(5.2), Inches(12), Inches(1.8), [
    "🔗 数据管道：原始图像 → 数据增强 → Normalize → DataLoader → 模型训练",
    "🔄 训练流程：前向传播 → 损失计算 → 反向传播 → 参数更新 → 学习率调度 → 早停判断",
    "🌐 推理服务：用户上传图片 → 预处理 → 模型推理 → Softmax → Top-K输出",
], font_size=14, spacing=Pt(8))

add_slide_number(slide, 4)

# ============================================================
# SLIDE 5: DATASET
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "3. 数据集介绍", "DATASET INTRODUCTION - Animals-10")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(3.8), Inches(2.5),
         "数据集概况", [
             "▸ 名称：Animals-10 (Kaggle)",
             "▸ 规模：约 26,000 张图片",
             "▸ 类别：10 种常见动物",
             "▸ 原始格式：各文件夹按意大利语命名",
             "▸ 图片格式：JPEG / PNG 为主",
             "▸ 图片尺寸：大小不一，需统一Resize",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(4.8), Inches(1.7), Inches(3.8), Inches(2.5),
         "预处理流程", [
             "1. 意大利语→英语 类别名映射",
             "2. 统一 Resize 到 224×224",
             "3. 通道转换：统一转为 RGB",
             "4. ImageNet 标准化",
             "   mean=[0.485,0.456,0.406]",
             "   std=[0.229,0.224,0.225]",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(9.0), Inches(1.7), Inches(3.8), Inches(2.5),
         "数据增强策略", [
             "▸ RandomHorizontalFlip(p=0.5)",
             "▸ RandomRotation(±15°)",
             "▸ ColorJitter",
             "   brightness=0.2",
             "   contrast=0.2",
             "   saturation=0.2",
             "   hue=0.1",
         ], bg_color=GREEN)

add_card(slide, Inches(0.6), Inches(4.5), Inches(6.1), Inches(2.2),
         "数据集划分", [
             "▸ 训练集：80% (约 20,800 张)",
             "▸ 验证集：20% (约 5,200 张)",
             "▸ 划分方式：random_split 随机分层抽样",
             "▸ 每类样本分布相对均衡，利于模型训练",
         ], bg_color=DARK_COLOR)

add_card(slide, Inches(7.1), Inches(4.5), Inches(5.7), Inches(2.2),
         "类别标签(英文)", [
             "butterfly  cat  chicken  cow  dog",
             "elephant  horse  sheep  spider  squirrel",
             "",
             "意大利语→英语映射示例:",
             "cane→dog  gatto→cat  mucca→cow",
             "farfalla→butterfly  ragno→spider",
         ], bg_color=ORANGE)

add_slide_number(slide, 5)

# ============================================================
# SLIDE 6: ALEXNET
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "4.1 模型设计 — AlexNet", "MODEL ARCHITECTURE - AlexNet")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.2),
         "AlexNet 架构特点", [
             "▸ 2012年ImageNet冠军模型，开创深度学习时代",
             "▸ 8层结构：5个卷积层 + 3个全连接层",
             "▸ 首创 ReLU 激活函数替代 Sigmoid/Tanh",
             "▸ 引入 Dropout 防止过拟合",
             "▸ 使用重叠池化(Overlapping Pooling)",
             "▸ 双GPU并行训练设计(原始版本)",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(0.6), Inches(4.2), Inches(5.8), Inches(2.5),
         "本项目的 AlexNet 实现", [
             "▸ 使用 torchvision.models.alexnet 预训练权重",
             "▸ 将最后一层全连接层替换为 10 分类输出",
             "   classifier[6] = nn.Linear(4096, 10)",
             "▸ 总参数量约 57M，可训练约 57M",
             "▸ 训练速度快，适合快速迭代验证",
             "▸ 预期验证准确率：~80%",
         ], bg_color=ACCENT_COLOR)

add_textbox(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(0.4),
            "网络结构示意", font_size=16, color=DARK_COLOR, bold=True)

structure = slide.shapes.add_textbox(Inches(6.9), Inches(2.2), Inches(5.8), Inches(4.5))
tf = structure.text_frame
tf.word_wrap = True
lines = [
    ("Input: 224×224×3", RGBColor(0x95, 0xA5, 0xA6)),
    ("  ↓", GRAY),
    ("Conv1: 11×11, stride=4, 96 filters → ReLU → MaxPool", TITLE_COLOR),
    ("  ↓", GRAY),
    ("Conv2: 5×5, 256 filters → ReLU → MaxPool", ACCENT_COLOR),
    ("  ↓", GRAY),
    ("Conv3: 3×3, 384 filters → ReLU", RGBColor(0x8E, 0x44, 0xAD)),
    ("  ↓", GRAY),
    ("Conv4: 3×3, 384 filters → ReLU", RGBColor(0x8E, 0x44, 0xAD)),
    ("  ↓", GRAY),
    ("Conv5: 3×3, 256 filters → ReLU → MaxPool", TITLE_COLOR),
    ("  ↓", GRAY),
    ("FC6: 4096 → ReLU → Dropout(0.5)", ACCENT_COLOR),
    ("  ↓", GRAY),
    ("FC7: 4096 → ReLU → Dropout(0.5)", ACCENT_COLOR),
    ("  ↓", GRAY),
    ("FC8: 10 (动物类别输出)", GREEN),
]
for i, (text, color) in enumerate(lines):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(11)
    p.font.color.rgb = color
    p.font.name = "Consolas"
    p.space_after = Pt(1)

add_slide_number(slide, 6)

# ============================================================
# SLIDE 7: VGG16
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "4.2 模型设计 — VGG16", "MODEL ARCHITECTURE - VGG16")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.2),
         "VGG16 架构特点", [
             "▸ 2014年牛津大学提出，ILSVRC亚军",
             "▸ 特点：小而深的卷积核(统一3×3)",
             "▸ 16层：13个卷积层 + 3个全连接层",
             "▸ 多个3×3卷积核堆叠 = 更大感受野，更少参数",
             "▸ 结构简洁规整，易于理解和实现",
             "▸ 特征提取能力极强，泛化性能好",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(0.6), Inches(4.2), Inches(5.8), Inches(2.5),
         "本项目的 VGG16 实现", [
             "▸ 使用 torchvision.models.vgg16 预训练权重",
             "▸ classifier[6] = nn.Linear(4096, 10)",
             "▸ 总参数量约 134M，可训练约 134M",
             "▸ 模型较大，训练需更多GPU显存",
             "▸ batch_size 建议降低至 32",
             "▸ 预期验证准确率：~85%",
         ], bg_color=TITLE_COLOR)

add_textbox(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(0.4),
            "网络结构示意", font_size=16, color=DARK_COLOR, bold=True)

structure = slide.shapes.add_textbox(Inches(6.9), Inches(2.2), Inches(5.8), Inches(4.5))
tf = structure.text_frame
tf.word_wrap = True
lines = [
    ("Input: 224×224×3", RGBColor(0x95, 0xA5, 0xA6)),
    ("  ↓", GRAY),
    ("Block1: [3×3×64] ×2 → MaxPool", TITLE_COLOR),
    ("  ↓", GRAY),
    ("Block2: [3×3×128] ×2 → MaxPool", ACCENT_COLOR),
    ("  ↓", GRAY),
    ("Block3: [3×3×256] ×3 → MaxPool", RGBColor(0x8E, 0x44, 0xAD)),
    ("  ↓", GRAY),
    ("Block4: [3×3×512] ×3 → MaxPool", GREEN),
    ("  ↓", GRAY),
    ("Block5: [3×3×512] ×3 → MaxPool", ORANGE),
    ("  ↓", GRAY),
    ("FC6: 4096 → ReLU → Dropout", ACCENT_COLOR),
    ("  ↓", GRAY),
    ("FC7: 4096 → ReLU → Dropout", ACCENT_COLOR),
    ("  ↓", GRAY),
    ("FC8: 10 (动物类别输出)", GREEN),
]
for i, (text, color) in enumerate(lines):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(12)
    p.font.color.rgb = color
    p.font.name = "Consolas"
    p.space_after = Pt(1)

add_slide_number(slide, 7)

# ============================================================
# SLIDE 8: RESNET18
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "4.3 模型设计 — ResNet18", "MODEL ARCHITECTURE - ResNet18 (推荐)")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.2),
         "ResNet18 架构特点", [
             "▸ 2015年微软提出，ILSVRC冠军(152层!)",
             "▸ 核心创新：残差连接(Residual Connection)",
             "▸ 公式：H(x) = F(x) + x (跳跃连接)",
             "▸ 有效缓解深层网络的梯度消失问题",
             "▸ 18层：含4个残差块，每块2个卷积层",
             "▸ 训练更稳定，收敛更快",
         ], bg_color=GREEN)

add_card(slide, Inches(0.6), Inches(4.2), Inches(5.8), Inches(2.5),
         "本项目的 ResNet18 实现", [
             "▸ 使用 torchvision.models.resnet18 预训练权重",
             "▸ 替换全连接层：fc = nn.Linear(512, 10)",
             "▸ 总参数量约 11M，非常轻量高效",
             "▸ 模型小、推理快，适合部署",
             "▸ 推荐作为首选模型(Default)",
             "▸ 预期验证准确率：~90%",
         ], bg_color=TITLE_COLOR)

add_textbox(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(0.4),
            "残差块结构示意", font_size=16, color=DARK_COLOR, bold=True)

structure = slide.shapes.add_textbox(Inches(6.9), Inches(2.2), Inches(5.8), Inches(4.5))
tf = structure.text_frame
tf.word_wrap = True
lines = [
    ("Residual Block:", DARK_COLOR),
    ("  Input x", RGBColor(0x95, 0xA5, 0xA6)),
    ("    ├──→ Conv3×3 → BN → ReLU", TITLE_COLOR),
    ("    │         ↓", GRAY),
    ("    │    Conv3×3 → BN", ACCENT_COLOR),
    ("    │         ↓", GRAY),
    ("    ├──→ Identity(x) ──┐", ORANGE),
    ("    │                  │", GRAY),
    ("    └──→ F(x) + x ────┘", GREEN),
    ("              ↓", GRAY),
    ("           ReLU → Output", RGBColor(0x8E, 0x44, 0xAD)),
    ("", GRAY),
    ("ResNet18 = 1×Conv + 8×ResBlock + FC", DARK_COLOR),
    ("Acc vs #Layers: 18 < 34 < 50 < 101 < 152", GRAY),
]
for i, (text, color) in enumerate(lines):
    if i == 0:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(12)
    p.font.color.rgb = color
    p.font.name = "Consolas"
    p.space_after = Pt(1)

add_slide_number(slide, 8)

# ============================================================
# SLIDE 9: TRANSFER LEARNING
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "5. 迁移学习策略", "TRANSFER LEARNING STRATEGY")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(1.8),
         "为什么使用迁移学习？", [
             "▸ 数据量限制：Animals-10仅约2.6万张图，不足以从头训练深层网络",
             "▸ ImageNet预训练：在120万张/1000类的大规模数据集上训练的特征提取器",
             "▸ 低层特征通用：边缘、纹理、颜色等低层视觉特征在不同任务间可迁移",
             "▸ 加速收敛：预训练权重提供良好的初始化，大幅减少训练时间",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(1.8),
         "迁移学习策略对比", [
             "▸ Fine-tuning (微调)：本方案采用",
             "  - 加载ImageNet预训练权重作为初始化",
             "  - 替换分类头(FC层)为10类输出",
             "  - 所有层参与训练，使用较小学习率",
             "▸ Feature Extraction (特征提取冻结)：",
             "  - 冻结卷积层，仅训练分类头",
             "  - 适用于数据量极小的场景",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(0.6), Inches(3.8), Inches(12.1), Inches(3.0),
         "代码实现细节", [
             "▸ 模型获取: model = models.resnet18(weights='DEFAULT')",
             "▸ 分类头替换: model.fc = nn.Linear(512, num_classes=10)",
             "▸ 同样处理AlexNet: model.classifier[6] = nn.Linear(4096, 10)",
             "▸ 同样处理VGG16:  model.classifier[6] = nn.Linear(4096, 10)",
             "▸ 设备部署: model = model.to(device)  # 支持CUDA加速",
             "▸ 优化策略: Adam优化器(学习率0.001) + StepLR(每10轮×0.1) + 早停(patience=7)",
         ], bg_color=DARK_COLOR)

add_slide_number(slide, 9)

# ============================================================
# SLIDE 10: TRAINING PIPELINE
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "6. 训练流程与优化策略", "TRAINING PIPELINE & OPTIMIZATION")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(3.8), Inches(2.5),
         "核心超参数配置", [
             "▸ 初始学习率: lr=0.001",
             "▸ 优化器: Adam",
             "▸ 权重衰减: weight_decay=1e-4",
             "▸ 损失函数: CrossEntropyLoss",
             "▸ 批次大小: batch_size=64",
             "▸ 输入尺寸: input_size=224",
             "▸ 最大训练轮数: epochs=30",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(4.8), Inches(1.7), Inches(3.8), Inches(2.5),
         "学习率调度策略", [
             "▸ StepLR 学习率衰减",
             "▸ step_size=10: 每10轮衰减一次",
             "▸ gamma=0.1: 衰减为原来的0.1倍",
             "▸ 效果：",
             "  Epoch 1-10:  lr=0.001",
             "  Epoch 11-20: lr=0.0001",
             "  Epoch 21-30: lr=0.00001",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(9.0), Inches(1.7), Inches(3.8), Inches(2.5),
         "早停机制 (Early Stopping)", [
             "▸ patience=7: 容忍7轮不提升",
             "▸ 监控指标：验证集准确率",
             "▸ 触发条件: val_acc 连续7轮未",
             "   超过历史最佳值",
             "▸ 效果:",
             "  - 防止过拟合",
             "  - 节省训练时间",
             "  - 自动保存最佳模型",
         ], bg_color=RED)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "训练循环流程", [
             "For each epoch:",
             "  ① model.train() → 遍历训练集 → 前向传播 → Loss计算 → 反向传播 → optimizer.step()",
             "  ② model.eval()  → 遍历验证集 → 计算val_loss & val_acc → scheduler.step() (学习率衰减)",
             "  ③ 若 val_acc > best_val_acc → 保存当前模型权重(Checkpoint) → patience_counter重置为0",
             "  ④ 若 val_acc ≤ best_val_acc → patience_counter++ → 若 counter ≥ patience → 触发早停",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 10)

# ============================================================
# SLIDE 11: RESULTS - LOSS & ACC CURVES
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "7.1 实验结果 — 训练曲线", "RESULTS - TRAINING & VALIDATION CURVES")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.5),
         "损失曲线 (Loss Curve) 分析", [
             "▸ 训练损失持续下降：模型在不断学习",
             "▸ 验证损失先降后升：出现过拟合信号",
             "▸ 最佳模型取验证损失最低点",
             "▸ ResNet18 损失收敛最快、最稳定",
             "▸ VGG16 训练损失最低，但验证损失略高",
             "▸ AlexNet 收敛较慢，最终损失最高",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(2.5),
         "准确率曲线 (Accuracy Curve) 分析", [
             "▸ 训练准确率逐步提升至>95%",
             "▸ 验证准确率增长趋缓后趋于稳定",
             "▸ ResNet18 验证准确率最高(~90%)",
             "▸ VGG16 次之(~85%)，AlexNet 最低(~80%)",
             "▸ 三条曲线训练/验证差距反映泛化能力",
             "▸ ResNet18 训练/验证差距最小，泛化最好",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "模型训练对比总结", [
             "模型          总参数量       最佳验证准确率    训练速度      泛化能力      推荐指数",
             "─────────────────────────────────────────────────────────────────────────────",
             "AlexNet       ~57M           ~80%             ★★★        ★★          ★★",
             "VGG16         ~134M          ~85%             ★          ★★★        ★★",
             "ResNet18      ~11M           ~90%             ★★★★      ★★★★       ★★★★★",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 11)

# ============================================================
# SLIDE 12: RESULTS - CONFUSION MATRIX
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "7.2 实验结果 — 混淆矩阵分析", "RESULTS - CONFUSION MATRIX ANALYSIS")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.5),
         "混淆矩阵解读", [
             "▸ 行 = 真实标签 (True Label)",
             "▸ 列 = 预测标签 (Predicted Label)",
             "▸ 对角线 = 各类别正确分类比例",
             "▸ 非对角线 = 误分类情况",
             "▸ 数值为归一化比例(0.00~1.00)",
             "▸ 颜色深浅反映数值大小",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(2.5),
         "主要误分类模式", [
             "▸ 猫(Cat) ↔ 狗(Dog)：外形相似度高",
             "▸ 羊(Sheep) ↔ 牛(Cow)：同为四足牲畜",
             "▸ 马(Horse) ↔ 牛(Cow)：体型相似的牲畜",
             "▸ 蝴蝶(Butterfly) ↔ 蜘蛛(Spider)：同为小动物",
             "▸ 松鼠(Squirrel) ↔ 鸡(Chicken)：比例较低",
             "▸ 大象(Elephant) 识别率最高：特征独特",
         ], bg_color=ORANGE)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "各类别分类报告 (Classification Report) 关键指标说明", [
             "▸ Precision(精确率): 预测为该类的样本中，真正属于该类的比例  = TP/(TP+FP)",
             "▸ Recall(召回率):   该类所有样本中，被正确预测的比例         = TP/(TP+FN)",
             "▸ F1-Score:          精确率与召回率的调和平均数              = 2×P×R/(P+R)",
             "▸ Support:           验证集中该类别样本总数",
             "▸ 宏平均(Macro Avg): 各类别指标简单平均，不受样本数量影响",
             "▸ 加权平均(Weighted Avg): 各类别指标按样本数量加权平均，更能反映整体性能",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 12)

# ============================================================
# SLIDE 13: MODEL COMPARISON
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "7.3 三模型综合对比", "COMPREHENSIVE MODEL COMPARISON")
add_bottom_bar(slide)

headers = ["对比维度", "AlexNet", "VGG16", "ResNet18 (推荐)"]
rows = [
    ["提出年份", "2012", "2014", "2015"],
    ["网络深度", "8层", "16层", "18层"],
    ["总参数量", "~57M", "~134M", "~11M"],
    ["核心创新", "ReLU+Dropout", "小卷积核堆叠", "残差连接"],
    ["训练速度", "快(★★★)", "慢(★)", "很快(★★★★)"],
    ["显存占用", "中", "高", "低"],
    ["预期准确率", "~80%", "~85%", "~90%"],
    ["泛化能力", "一般(★★)", "较好(★★★)", "优秀(★★★★)"],
    ["梯度消失", "严重", "较严重", "有效缓解"],
    ["易于训练", "是", "较难", "是"],
    ["部署友好", "中", "差", "好"],
    ["batch_size", "64", "32(显存限制)", "64"],
]

col_widths = [Inches(2.8), Inches(3.2), Inches(3.2), Inches(3.8)]
col_positions = [Inches(0.6)]
for w in col_widths[:-1]:
    col_positions.append(col_positions[-1] + w)

for j, header in enumerate(headers):
    shape = add_shape_bg(slide, col_positions[j], Inches(1.6), col_widths[j], Inches(0.45), TITLE_COLOR)
    add_textbox(slide, col_positions[j], Inches(1.6), col_widths[j], Inches(0.45),
                header, font_size=14, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

for i, row in enumerate(rows):
    bg = LIGHT_BG if i % 2 == 0 else WHITE
    for j, cell in enumerate(row):
        top = Inches(2.05) + i * Inches(0.38)
        add_shape_bg(slide, col_positions[j], top, col_widths[j], Inches(0.38), bg)
        c = DARK_COLOR if j == 0 else (GREEN if "★★★★" in cell or "~90%" in cell else DARK_COLOR)
        add_textbox(slide, col_positions[j], top, col_widths[j], Inches(0.38),
                    cell, font_size=12, color=c, bold=(j == 0), alignment=PP_ALIGN.CENTER)

add_slide_number(slide, 13)

# ============================================================
# SLIDE 14: WEB FRONTEND 1 - GRADIO
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "8.1 Web前端展示 — Gradio", "WEB FRONTEND - Gradio (端口7860)")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.5),
         "Gradio 界面特性", [
             "▸ 即时搭建：仅需数行代码构建专业UI",
             "▸ 组件丰富：Image / Label / Dropdown / Button",
             "▸ 自动布局：Blocks API 实现响应式布局",
             "▸ 实时交互：上传图片立即返回预测结果",
             "▸ 模型切换：Dropdown选择切换三种模型",
             "▸ Top-5 输出：按置信度降序显示预测概率",
         ], bg_color=ORANGE)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(2.5),
         "核心实现逻辑", [
             "▸ 自动扫描weights/目录加载训练权重",
             "▸ 未找到训练权重时回退使用ImageNet预训练",
             "▸ 模型推断：",
             "  transforms → model → softmax → top-k",
             "▸ 模型状态实时显示在界面",
             "▸ 支持本地访问和局域网共享",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "Gradio 界面截图说明", [
             "┌────────────────────────────────────────────────────────┐",
             "│  🐾 动物图像分类系统                    [选择模型▼]      │",
             "│  ┌──────────────────────┐  ┌──────────────────────┐    │",
             "│  │                      │  │ 预测结果(置信度)      │    │",
             "│  │   📤 上传动物图片      │  │  cat: 0.9234        │    │",
             "│  │                      │  │  dog: 0.0456        │    │",
             "│  │   [ 🔍 开始识别 ]     │  │  horse: 0.0123     │    │",
             "│  └──────────────────────┘  └──────────────────────┘    │",
             "└────────────────────────────────────────────────────────┘",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 14)

# ============================================================
# SLIDE 15: WEB FRONTEND 2 - STREAMLIT
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "8.2 Web前端展示 — Streamlit", "WEB FRONTEND - Streamlit (端口8501)")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.5),
         "Streamlit 界面特性", [
             "▸ 更专业的Web应用框架，布局灵活",
             "▸ wide模式双列布局：左图右结果",
             "▸ 侧边栏(Sidebar)：模型选择+状态显示",
             "▸ @st.cache_resource 模型缓存优化",
             "▸ 进度条(progress)展示各分类置信度",
             "▸ 智能提示：高置信度绿色，低置信度警告",
         ], bg_color=RED)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(2.5),
         "Streamlit vs Gradio 对比", [
             "维度        Gradio       Streamlit",
             "─────────────────────────────────",
             "上手难度     ★★★★★       ★★★★",
             "UI美观度     ★★★         ★★★★",
             "布局灵活性   ★★★         ★★★★★",
             "模型缓存     ❌           ✅",
             "适合场景     快速原型    展示/部署",
             "端口         7860         8501",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "双前端架构优势", [
             "▸ 冗余设计：任一前端出现故障，另一前端仍可正常工作",
             "▸ 差异化定位：Gradio 适合快速测试，Streamlit 适合正式展示/答辩",
             "▸ 统一后端：两个前端共享同一套模型加载、预处理和推理代码",
             "▸ 自动化启动：run.bat 一键同时启动训练和两个前端服务",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 15)

# ============================================================
# SLIDE 16: ENGINEERING
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "9. 工程化实践与部署", "ENGINEERING PRACTICES & DEPLOYMENT")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(3.8), Inches(2.5),
         "项目结构设计", [
             "▸ 模块化设计，职责清晰",
             "▸ src/ 训练核心代码",
             "▸ web/ 前端展示代码",
             "▸ weights/ 模型权重存储",
             "▸ figures/ 可视化输出",
             "▸ 配置集中管理(config.py)",
             "▸ 命令行参数支持(argparse)",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(4.8), Inches(1.7), Inches(3.8), Inches(2.5),
         "自动化脚本", [
             "▸ run.bat：一键启动全流程",
             "  ① 检查数据集",
             "  ② 启动ResNet18训练",
             "  ③ 启动多模型对比训练",
             "  ④ 启动Gradio前端(7860)",
             "  ⑤ 启动Streamlit前端(8501)",
             "  ⑥ 自动打开浏览器",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(9.0), Inches(1.7), Inches(3.8), Inches(2.5),
         "环境管理", [
             "▸ setup_env.bat: 环境配置",
             "▸ setup_new_pc.bat: 新电脑部署",
             "▸ run_for_others.bat: 分享运行",
             "▸ 自动检测依赖(seaborn等)",
             "▸ 端口冲突处理(自动清理)",
             "▸ 多窗口管理",
         ], bg_color=GREEN)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "代码质量与可维护性", [
             "▸ 类型注解与文档字符串(docstring)完备",
             "▸ 统一错误处理：数据集缺失时给出友好提示(含下载链接)",
             "▸ 日志记录：gradio.log + gradio_err.log 分离标准输出与错误",
             "▸ 模型Checkpoint包含完整上下文：model_state_dict + classes + best_val_acc + history + args",
             "▸ 兼容性设计：区分开发环境(有数据集)与部署环境(无数据集)，无数据集时优雅降级",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 16)

# ============================================================
# SLIDE 17: CHALLENGES & SOLUTIONS
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "10. 关键技术难点与解决方案", "KEY CHALLENGES & SOLUTIONS")
add_bottom_bar(slide)

challenges = [
    ("难点一：数据量不足", "ImageNet预训练+迁移学习\n数据增强(Rotation/Flip/ColorJitter)\n正则化(Weight Decay+Dropout)", TITLE_COLOR),
    ("难点二：类别命名不匹配", "数据集为意大利语文件夹名\n编写translate.py映射表\n配置文件中预置完整映射关系", ACCENT_COLOR),
    ("难点三：模型选型困惑", "同时实现三种模型对比\n提供详细对比表格和推荐\n命令行灵活切换(--model参数)", GREEN),
    ("难点四：过拟合风险", "早停机制(patience=7)\n验证集监控(20%拆分)\n学习率衰减(StepLR)\n保存最佳checkpoint", ORANGE),
    ("难点五：环境一致性", "详细requirements.txt\nsetup_env.bat环境脚本\n兼容CUDA/CPU自适应\n端口冲突自动清理", RGBColor(0x8E, 0x44, 0xAD)),
    ("难点六：部署便捷性", "一键启动脚本(run.bat)\n双前端冗余设计\n自动权重检测与回退\n浏览器自动打开", RED),
]

for i, (title, desc, color) in enumerate(challenges):
    row = i // 3
    col = i % 3
    left = Inches(0.6) + col * Inches(4.1)
    top = Inches(1.7) + row * Inches(2.6)

    add_shape_bg(slide, left, top, Inches(3.8), Inches(0.45), color)
    add_textbox(slide, left, top, Inches(3.8), Inches(0.45),
                title, font_size=14, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

    box = add_shape_bg(slide, left, top + Inches(0.45), Inches(3.8), Inches(1.8), LIGHT_BG)
    box.line.color.rgb = color
    box.line.width = Pt(1)

    lines = desc.split("\n")
    add_bullet_list(slide, left + Inches(0.15), top + Inches(0.55),
                    Inches(3.5), Inches(1.6),
                    [f"▸ {l}" for l in lines], font_size=11, spacing=Pt(4))

add_slide_number(slide, 17)

# ============================================================
# SLIDE 18: INNOVATION
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "11. 项目创新点与亮点", "INNOVATIONS & HIGHLIGHTS")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(3.8), Inches(2.3),
         "创新点一：多模型对比框架", [
             "▸ 区别于单一模型的实现",
             "▸ 系统对比三种经典CNN架构",
             "▸ 提供定量+定性分析",
             "▸ train_all.py 一键对比训练",
             "▸ 自动生成模型对比图",
             "▸ 帮助后续选型决策",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(4.8), Inches(1.7), Inches(3.8), Inches(2.3),
         "创新点二：双前端设计", [
             "▸ 同时提供Gradio+Streamlit",
             "▸ 满足不同使用场景需求",
             "▸ 快速原型 vs 正式展示",
             "▸ 冗余设计提升可用性",
             "▸ 共享统一推理后端",
             "▸ 可作为Web框架选择参考",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(9.0), Inches(1.7), Inches(3.8), Inches(2.3),
         "创新点三：工程化完善", [
             "▸ 完整的工程化实践",
             "▸ 一键部署脚本系列",
             "▸ 优雅降级与容错机制",
             "▸ 开发/部署环境自动适配",
             "▸ 多语言映射处理",
             "▸ 完整的日志与监控",
         ], bg_color=GREEN)

add_card(slide, Inches(0.6), Inches(4.3), Inches(12.1), Inches(2.5),
         "其他技术亮点", [
             "▸ 残差连接的实践验证：ResNet18 虽然参数最少但效果最好，充分证明了残差连接在缓解梯度消失方面的有效性",
             "▸ 数据增强的有效性：通过对比实验验证了 RandomRotation + ColorJitter 组合对动物分类任务的正向作用",
             "▸ 早停机制的合理应用：patience=7 在训练效率和模型性能之间取得了良好平衡",
             "▸ Checkpoint 的完整性设计：不仅保存权重，还保存了类别映射、训练历史、超参数等完整上下文信息",
             "▸ 可复现性设计：所有参数通过命令行控制和 argparse 管理，确保实验结果可复现",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 18)

# ============================================================
# SLIDE 19: FUTURE IMPROVEMENTS
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "12. 不足与展望", "LIMITATIONS & FUTURE WORK")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.5),
         "当前不足", [
             "▸ 仅使用了基础CNN架构，未尝试ViT/EfficientNet等",
             "▸ 数据集规模有限(2.6万张)，类别偏少",
             "▸ 未做数据不平衡的针对性处理",
             "▸ 仅支持单张图片预测，不支持批量处理",
             "▸ Web界面功能较简单，缺少历史记录等功能",
             "▸ 未做模型压缩和量化部署优化",
         ], bg_color=RED)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(2.5),
         "未来改进方向", [
             "▸ 引入 ViT / Swin Transformer 等新架构",
             "▸ 增加更多动物类别(如50类/100类)",
             "▸ 实现目标检测(定位+分类)扩展",
             "▸ 添加批量推理和API服务",
             "▸ 模型量化(INT8)和TensorRT加速",
             "▸ 移动端部署(ONNX/TFLite/NCNN)",
             "▸ 前端增加图像增强和历史查询功能",
         ], bg_color=GREEN)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "应用场景拓展", [
             "▸ 智慧农业：畜牧业自动巡检、牲畜个体识别与健康监测",
             "▸ 生态保护：野生动物监测、物种分布统计、濒危动物追踪",
             "▸ 智能安防：小区/校园动物入侵检测与预警",
             "▸ 宠物服务：宠物品种识别、走失宠物寻找、宠物健康管理",
             "▸ 教育科研：深度学习教学案例、生物多样性研究辅助工具",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 19)

# ============================================================
# SLIDE 20: METHODOLOGY
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "13. 技术栈总览", "TECHNOLOGY STACK OVERVIEW")
add_bottom_bar(slide)

tech_categories = [
    ("深度学习框架", ["PyTorch", "torchvision", "torch.nn", "torch.optim"], TITLE_COLOR),
    ("数据处理", ["PIL/Pillow", "OpenCV", "NumPy", "torch.DataLoader"], ACCENT_COLOR),
    ("模型库", ["AlexNet (预训练)", "VGG16 (预训练)", "ResNet18 (预训练)"], GREEN),
    ("可视化", ["Matplotlib", "Seaborn", "Gradio", "Streamlit"], ORANGE),
    ("评估工具", ["sklearn.metrics", "ConfusionMatrix", "ClassificationReport"], RGBColor(0x8E, 0x44, 0xAD)),
    ("工程工具", ["argparse", "tqdm", "os/sys", "datetime", "copy"], DARK_COLOR),
]

for i, (cat, techs, color) in enumerate(tech_categories):
    row = i // 3
    col = i % 3
    left = Inches(0.6) + col * Inches(4.15)
    top = Inches(1.7) + row * Inches(2.6)

    add_shape_bg(slide, left, top, Inches(3.85), Inches(0.45), color)
    add_textbox(slide, left, top, Inches(3.85), Inches(0.45),
                cat, font_size=14, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

    add_bullet_list(slide, left + Inches(0.2), top + Inches(0.6),
                    Inches(3.45), Inches(1.7),
                    [f"▸ {t}" for t in techs], font_size=13, spacing=Pt(6))

add_slide_number(slide, 20)

# ============================================================
# SLIDE 21: SUMMARY
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_page_title(slide, "14. 项目总结", "PROJECT SUMMARY")
add_bottom_bar(slide)

add_card(slide, Inches(0.6), Inches(1.7), Inches(5.8), Inches(2.5),
         "完成的工作", [
             "✓ 完成Animals-10数据集的分析与预处理",
             "✓ 实现3种经典CNN模型的训练对比框架",
             "✓ 应用迁移学习策略提升小数据集上的性能",
             "✓ 实现早停、学习率调度等训练优化技巧",
             "✓ 设计并实现双前端Web可视化系统",
             "✓ 编写完善的一键部署自动化脚本",
             "✓ 完成详尽的实验结果记录与可视化",
         ], bg_color=TITLE_COLOR)

add_card(slide, Inches(6.9), Inches(1.7), Inches(5.8), Inches(2.5),
         "关键结论", [
             "▸ 迁移学习在小数据集上效果显著",
             "▸ ResNet18 综合表现最优(AUC ~90%)",
             "▸ 残差连接有效缓解深层网络退化问题",
             "▸ 数据增强是提升泛化能力的关键手段",
             "▸ 适当的正则化可有效防止过拟合",
             "▸ 工程化设计让模型更易用、更可维护",
         ], bg_color=ACCENT_COLOR)

add_card(slide, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.2),
         "个人收获", [
             "▸ 深度学习理论：深入理解了CNN、迁移学习、残差网络、梯度优化等核心概念",
             "▸ 工程实践能力：掌握了从数据处理到模型部署的完整深度学习教育流水线",
             "▸ 框架应用能力：熟练使用PyTorch生态(torchvision/torch.nn/torch.optim/DataLoader)",
             "▸ 对比分析思维：通过多模型对比实验，培养了科学的模型选型和评估能力",
             "▸ 全栈开发经验：实践了Python后端+双前端框架的Web应用开发",
         ], bg_color=DARK_COLOR, title_color=WHITE)

add_slide_number(slide, 21)

# ============================================================
# SLIDE 22: Q&A
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, DARK_COLOR)
add_shape_bg(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.12), TITLE_COLOR)

add_textbox(slide, Inches(1), Inches(1.5), Inches(11.3), Inches(1.5),
            "感谢聆听！", font_size=52, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

add_textbox(slide, Inches(1), Inches(3.0), Inches(11.3), Inches(0.8),
            "THANK YOU", font_size=30, color=RGBColor(0x88, 0xAA, 0xCC), alignment=PP_ALIGN.CENTER)

add_shape_bg(slide, Inches(5.5), Inches(3.8), Inches(2.3), Inches(0.04), TITLE_COLOR)

add_textbox(slide, Inches(1), Inches(4.2), Inches(11.3), Inches(1.0),
            "欢迎各位老师提问与指导！", font_size=26, color=RGBColor(0xBB, 0xCC, 0xDD),
            alignment=PP_ALIGN.CENTER)

add_textbox(slide, Inches(1), Inches(5.8), Inches(11.3), Inches(0.8),
            "🐾 动物图像分类系统 · 基于PyTorch的深度学习实践",
            font_size=16, color=RGBColor(0x77, 0x88, 0x99), alignment=PP_ALIGN.CENTER)

add_shape_bg(slide, Inches(0), Inches(7.2), Inches(13.333), Inches(0.3), TITLE_COLOR)
add_slide_number(slide, 22)

# ============================================================
# SAVE
# ============================================================
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "动物图像分类系统_答辩PPT模板.pptx")
prs.save(output_path)
print(f"PPT saved to: {output_path}")
