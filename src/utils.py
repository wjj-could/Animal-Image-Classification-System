import os
import sys
import time
import copy
from datetime import datetime

from tqdm import tqdm
import torch
import numpy as np
from sklearn.metrics import confusion_matrix, classification_report

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import CLASSES, IDX_TO_CLASS

def get_device():
    """获取可用设备"""
    if torch.cuda.is_available():
        device = torch.device("cuda")
        print(f"使用 GPU: {torch.cuda.get_device_name(0)}")
    else:
        device = torch.device("cpu")
        print("使用 CPU")
    return device

def train_one_epoch(model, dataloader, criterion, optimizer, device):
    """训练一个epoch"""
    model.train()
    running_loss = 0.0
    running_corrects = 0
    total_samples = 0

    pbar = tqdm(dataloader, desc="Training", leave=False)
    for inputs, labels in pbar:
        inputs, labels = inputs.to(device), labels.to(device)

        optimizer.zero_grad()
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        _, preds = torch.max(outputs, 1)
        running_loss += loss.item() * inputs.size(0)
        running_corrects += torch.sum(preds == labels.data)
        total_samples += inputs.size(0)
        pbar.set_postfix({"Loss": f"{running_loss/total_samples:.4f}", "Acc": f"{running_corrects.double()/total_samples:.4f}"})

    epoch_loss = running_loss / total_samples
    epoch_acc = running_corrects.double() / total_samples
    return epoch_loss, epoch_acc.item()

def validate(model, dataloader, criterion, device):
    """验证模型"""
    model.eval()
    running_loss = 0.0
    running_corrects = 0
    total_samples = 0

    pbar = tqdm(dataloader, desc="Validating", leave=False)
    with torch.no_grad():
        for inputs, labels in pbar:
            inputs, labels = inputs.to(device), labels.to(device)
            outputs = model(inputs)
            loss = criterion(outputs, labels)

            _, preds = torch.max(outputs, 1)
            running_loss += loss.item() * inputs.size(0)
            running_corrects += torch.sum(preds == labels.data)
            total_samples += inputs.size(0)
            pbar.set_postfix({"Loss": f"{running_loss/total_samples:.4f}", "Acc": f"{running_corrects.double()/total_samples:.4f}"})

    epoch_loss = running_loss / total_samples
    epoch_acc = running_corrects.double() / total_samples
    return epoch_loss, epoch_acc.item()

def get_confusion_matrix_data(model, dataloader, device):
    """获取混淆矩阵所需的预测与标签"""
    model.eval()
    all_preds = []
    all_labels = []

    pbar = tqdm(dataloader, desc="Computing CM", leave=False)
    with torch.no_grad():
        for inputs, labels in pbar:
            inputs, labels = inputs.to(device), labels.to(device)
            outputs = model(inputs)
            _, preds = torch.max(outputs, 1)
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())

    cm = confusion_matrix(all_labels, all_preds)
    return cm, all_labels, all_preds

def print_classification_report(all_labels, all_preds):
    """打印分类报告"""
    target_names = CLASSES
    cm = confusion_matrix(all_labels, all_preds)
    report = classification_report(all_labels, all_preds, target_names=target_names, digits=4)
    print("\n" + "=" * 60)
    print("分类报告 (Classification Report)")
    print("=" * 60)
    print(report)

    # 输出每类准确率
    class_acc = cm.diagonal() / cm.sum(axis=1)
    print("\n各类别准确率:")
    for i, (name, acc) in enumerate(zip(target_names, class_acc)):
        print(f"  {name:>12s}: {acc:.4f}")
    return cm, report

def get_timestamp():
    """获取时间戳字符串"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def format_time(seconds):
    """将秒数格式化为可读字符串"""
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}h {m}m {s}s"
    elif m > 0:
        return f"{m}m {s}s"
    else:
        return f"{s}s"
