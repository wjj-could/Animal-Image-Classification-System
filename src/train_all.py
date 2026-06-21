import os
import sys
import argparse
import copy
import time

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim import lr_scheduler
from tqdm import tqdm

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.dataset import AnimalsDataset, CLASSES
from src.models import get_model, count_parameters
from src.utils import (
    get_device, train_one_epoch, validate,
    get_confusion_matrix_data, print_classification_report,
    get_timestamp, format_time
)
from src.visualize import plot_training_curves, plot_confusion_matrix

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse_args():
    parser = argparse.ArgumentParser(description="训练所有模型并对比")
    parser.add_argument("--epochs", type=int, default=30,
                        help="每个模型的训练轮数")
    parser.add_argument("--batch_size", type=int, default=64,
                        help="批次大小")
    parser.add_argument("--lr", type=float, default=0.001,
                        help="初始学习率")
    parser.add_argument("--input_size", type=int, default=224,
                        help="输入图像尺寸")
    parser.add_argument("--val_split", type=float, default=0.2,
                        help="验证集比例")
    parser.add_argument("--num_workers", type=int, default=0,
                        help="DataLoader工作线程数")
    parser.add_argument("--patience", type=int, default=7,
                        help="早停耐心值")
    parser.add_argument("--models", type=str, nargs="+",
                        default=["alexnet", "vgg16", "resnet18"],
                        help="要训练的模型列表")
    return parser.parse_args()

def train_single_model(model_name, train_loader, val_loader, device, args):
    """训练单个模型"""
    print("\n" + "=" * 60)
    print(f"训练模型: {model_name}")
    print("=" * 60)

    model = get_model(model_name, num_classes=len(CLASSES), pretrained=True)
    model = model.to(device)
    total_params, trainable_params = count_parameters(model)
    print(f"总参数: {total_params:,}, 可训练参数: {trainable_params:,}")

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.1)

    history = {
        "train_loss": [], "train_acc": [],
        "val_loss": [], "val_acc": [],
        "lr": []
    }
    best_val_acc = 0.0
    best_model_wts = copy.deepcopy(model.state_dict())
    patience_counter = 0

    for epoch in range(args.epochs):
        train_loss, train_acc = train_one_epoch(
            model, train_loader, criterion, optimizer, device)
        val_loss, val_acc = validate(
            model, val_loader, criterion, device)

        current_lr = optimizer.param_groups[0]["lr"]
        scheduler.step()

        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)
        history["lr"].append(current_lr)

        print(f"  [{model_name}] Epoch {epoch+1:3d}/{args.epochs} | "
              f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f} | "
              f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.4f} | "
              f"LR: {current_lr:.6f}")

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_model_wts = copy.deepcopy(model.state_dict())
            patience_counter = 0
        else:
            patience_counter += 1
            if patience_counter >= args.patience:
                print(f"  [{model_name}] 早停触发! 验证准确率连续 {args.patience} 轮未提升")
                break

    model.load_state_dict(best_model_wts)

    # 保存权重
    timestamp = get_timestamp()
    weights_dir = os.path.join(ROOT_DIR, "weights")
    os.makedirs(weights_dir, exist_ok=True)
    weights_path = os.path.join(weights_dir, f"{model_name}_{timestamp}_best.pth")
    torch.save({
        "model_name": model_name,
        "model_state_dict": best_model_wts,
        "classes": CLASSES,
        "best_val_acc": best_val_acc,
        "history": history,
    }, weights_path)
    print(f"  模型已保存: {weights_path}")

    # 绘制图表
    figures_dir = os.path.join(ROOT_DIR, "figures")
    os.makedirs(figures_dir, exist_ok=True)
    plot_training_curves(history, model_name,
                         os.path.join(figures_dir, f"{model_name}_loss_curve.png"),
                         os.path.join(figures_dir, f"{model_name}_accuracy_curve.png"))
    cm, all_labels, all_preds = get_confusion_matrix_data(model, val_loader, device)
    plot_confusion_matrix(cm, CLASSES,
                          os.path.join(figures_dir, f"{model_name}_confusion_matrix.png"))

    return model_name, best_val_acc, history

def plot_comparison(all_results):
    """绘制模型对比图"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figures_dir = os.path.join(ROOT_DIR, "figures")
    os.makedirs(figures_dir, exist_ok=True)

    # 验证准确率对比
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = {"alexnet": "blue", "vgg16": "orange", "resnet18": "green"}
    for name, best_acc, history in all_results:
        epochs = range(1, len(history["val_acc"]) + 1)
        ax.plot(epochs, history["val_acc"],
                color=colors.get(name, "gray"), linewidth=2, label=f"{name} (Best: {best_acc:.4f})")
    ax.set_xlabel("Epoch", fontsize=12)
    ax.set_ylabel("Validation Accuracy", fontsize=12)
    ax.set_title("Model Comparison - Validation Accuracy", fontsize=14)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "model_comparison.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"模型对比图已保存至: figures/model_comparison.png")

def main():
    args = parse_args()

    print("=" * 60)
    print("动物图像分类 - 多模型对比训练")
    print("=" * 60)
    print(f"待训练模型: {args.models}")
    print(f"每模型训练轮数: {args.epochs}")
    print(f"批次大小: {args.batch_size}")

    device = get_device()

    print("\n加载数据集...")
    train_loader, val_loader = AnimalsDataset.create_dataloaders(
        batch_size=args.batch_size,
        input_size=args.input_size,
        val_split=args.val_split,
        num_workers=args.num_workers
    )
    print(f"训练集: {len(train_loader.dataset)} 张, 验证集: {len(val_loader.dataset)} 张")

    all_results = []
    total_start = time.time()

    for model_name in args.models:
        result = train_single_model(model_name, train_loader, val_loader, device, args)
        all_results.append(result)

    total_time = time.time() - total_start
    print("\n" + "=" * 60)
    print("训练完成! 模型对比结果")
    print("=" * 60)
    print(f"{'模型':<12} {'最佳验证准确率':<20}")
    print("-" * 32)
    for name, best_acc, _ in all_results:
        print(f"{name:<12} {best_acc:.4f}")

    best_model = max(all_results, key=lambda x: x[1])
    print(f"\n最佳模型: {best_model[0]} (准确率: {best_model[1]:.4f})")
    print(f"总耗时: {format_time(total_time)}")

    # 绘制对比图
    plot_comparison(all_results)

if __name__ == "__main__":
    main()
