import torch
import torch.nn as nn
from torchvision import models

def get_model(model_name, num_classes=10, pretrained=True):
    """获取指定模型

    Args:
        model_name: 'alexnet', 'vgg16', 或 'resnet18'
        num_classes: 分类类别数
        pretrained: 是否使用预训练权重
    """
    if model_name == 'alexnet':
        model = models.alexnet(weights='DEFAULT' if pretrained else None)
        # 替换分类器最后一层
        model.classifier[6] = nn.Linear(4096, num_classes)

    elif model_name == 'vgg16':
        model = models.vgg16(weights='DEFAULT' if pretrained else None)
        # 替换分类器最后一层
        model.classifier[6] = nn.Linear(4096, num_classes)

    elif model_name == 'resnet18':
        model = models.resnet18(weights='DEFAULT' if pretrained else None)
        # 替换全连接层
        model.fc = nn.Linear(512, num_classes)

    else:
        raise ValueError(f"不支持的模型名称: {model_name}，可选: alexnet, vgg16, resnet18")

    return model

def count_parameters(model):
    """统计模型参数数量"""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable
