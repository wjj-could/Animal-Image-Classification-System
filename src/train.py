import os
import sys
import argparse
import copy
import time

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim import lr_scheduler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.dataset import AnimalsDataset, CLASSES
from src.models import get_model, count_parameters
from src.utils import (
    get_device, train_one_epoch, validate,
    get_confusion_matrix_data, print_classification_report,
    get_timestamp, format_time
)
from src.visualize import plot_training_curves, plot_confusion_matrix

# 项目根目录
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse_args():
    parser = argparse.ArgumentParser(description="动物图像分类模型训练")
    parser.add_argument("--model", type=str, default="resnet18",
                        choices=["alexnet", "vgg16", "resnet18"],
                        help="模型名称")
    parser.add_argument("--epochs", type=int, default=30,
                        help="训练轮数")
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
    parser.add_argument("--pretrained", action="store_true", default=True,
                        help="是否使用预训练权重")
    parser.add_argument("--no_pretrained", dest="pretrained", action="store_false",
                        help="不使用预训练权重")
    parser.add_argument("--weight_decay", type=float, default=1e-4,
                        help="权重衰减")
    parser.add_argument("--step_size", type=int, default=10,
                        help="学习率衰减步长")
    parser.add_argument("--lr_gamma", type=float, default=0.1,
                        help="学习率衰减因子")
    parser.add_argument("--patience", type=int, default=7,
                        help="早停耐心值")
    return parser.parse_args()

def main():
    args = parse_args()
    timestamp = get_timestamp()
    model_save_name = f"{args.model}_{timestamp}"

    print("=" * 60)
    print(f"动物图像分类训练 - {args.model}")
    print("=" * 60)
    print(f"参数配置: {vars(args)}")

    # 设备
    device = get_device()

    # 数据加载
    print("\n加载数据集...")
    train_loader, val_loader = AnimalsDataset.create_dataloaders(
        batch_size=args.batch_size,
        input_size=args.input_size,
        val_split=args.val_split,
        num_workers=args.num_workers
    )
    print(f"训练集: {len(train_loader.dataset)} 张")
    print(f"验证集: {len(val_loader.dataset)} 张")
    print(f"类别: {CLASSES}")

    # 模型
    print(f"\n创建模型: {args.model}")
    model = get_model(args.model, num_classes=len(CLASSES), pretrained=args.pretrained)
    model = model.to(device)
    total_params, trainable_params = count_parameters(model)
    print(f"总参数: {total_params:,}")
    print(f"可训练参数: {trainable_params:,}")

    # 损失函数与优化器
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    scheduler = lr_scheduler.StepLR(optimizer, step_size=args.step_size, gamma=args.lr_gamma)

    # 训练记录
    history = {
        "train_loss": [], "train_acc": [],
        "val_loss": [], "val_acc": [],
        "lr": []
    }
    best_val_acc = 0.0
    best_model_wts = copy.deepcopy(model.state_dict())
    patience_counter = 0
    start_time = time.time()

    print(f"\n{'='*60}")
    print(f"开始训练 ({args.epochs} epochs)")
    print(f"{'='*60}")

    for epoch in range(args.epochs):
        epoch_start = time.time()

        # 训练
        train_loss, train_acc = train_one_epoch(
            model, train_loader, criterion, optimizer, device)
        # 验证
        val_loss, val_acc = validate(
            model, val_loader, criterion, device)

        # 学习率调度
        current_lr = optimizer.param_groups[0]["lr"]
        scheduler.step()

        # 记录
        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)
        history["lr"].append(current_lr)

        epoch_time = time.time() - epoch_start

        print(f"Epoch {epoch+1:3d}/{args.epochs} | "
              f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f} | "
              f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.4f} | "
              f"LR: {current_lr:.6f} | Time: {epoch_time:.1f}s")

        # 保存最佳模型（早停判断）
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_model_wts = copy.deepcopy(model.state_dict())
            patience_counter = 0
            print(f"  >>> 新的最佳验证准确率: {best_val_acc:.4f}，已保存模型")
        else:
            patience_counter += 1
            if patience_counter >= args.patience:
                print(f"\n早停触发! 验证准确率连续 {args.patience} 轮未提升")
                break

    total_time = time.time() - start_time
    print(f"\n训练完成! 总耗时: {format_time(total_time)}")
    print(f"最佳验证准确率: {best_val_acc:.4f}")

    # 加载最佳权重
    model.load_state_dict(best_model_wts)

    # 保存模型
    weights_dir = os.path.join(ROOT_DIR, "weights")
    os.makedirs(weights_dir, exist_ok=True)
    weights_path = os.path.join(weights_dir, f"{model_save_name}_best.pth")
    torch.save({
        "model_name": args.model,
        "model_state_dict": best_model_wts,
        "classes": CLASSES,
        "best_val_acc": best_val_acc,
        "history": history,
        "args": vars(args),
    }, weights_path)
    print(f"模型已保存至: {weights_path}")

    # 绘制训练曲线
    figures_dir = os.path.join(ROOT_DIR, "figures")
    os.makedirs(figures_dir, exist_ok=True)
    plot_training_curves(history, args.model,
                         os.path.join(figures_dir, f"{args.model}_loss_curve.png"),
                         os.path.join(figures_dir, f"{args.model}_accuracy_curve.png"))

    # 绘制混淆矩阵 + 分类报告
    cm, all_labels, all_preds = get_confusion_matrix_data(model, val_loader, device)
    print_classification_report(all_labels, all_preds)
    plot_confusion_matrix(cm, CLASSES,
                          os.path.join(figures_dir, f"{args.model}_confusion_matrix.png"))

    return model, history, best_val_acc

if __name__ == "__main__":
    main()
