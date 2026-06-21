import matplotlib
matplotlib.use('Agg')  # 非交互后端，避免无GUI环境报错
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def plot_training_curves(history, model_name, loss_path, acc_path):
    """绘制训练损失和准确率曲线"""
    epochs = range(1, len(history['train_loss']) + 1)

    # 损失曲线
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(epochs, history['train_loss'], 'b-', label='Training Loss', linewidth=2)
    ax.plot(epochs, history['val_loss'], 'r-', label='Validation Loss', linewidth=2)
    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('Loss', fontsize=12)
    ax.set_title(f'{model_name.upper()} - Training and Validation Loss', fontsize=14)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(loss_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"损失曲线已保存至: {loss_path}")

    # 准确率曲线
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(epochs, history['train_acc'], 'b-', label='Training Accuracy', linewidth=2)
    ax.plot(epochs, history['val_acc'], 'r-', label='Validation Accuracy', linewidth=2)
    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('Accuracy', fontsize=12)
    ax.set_title(f'{model_name.upper()} - Training and Validation Accuracy', fontsize=14)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    # 标注最佳准确率
    best_epoch = np.argmax(history['val_acc'])
    best_acc = history['val_acc'][best_epoch]
    ax.annotate(f'Best: {best_acc:.4f}',
                xy=(best_epoch + 1, best_acc),
                xytext=(best_epoch + 1, best_acc - 0.05),
                arrowprops=dict(arrowstyle='->', color='green'),
                fontsize=10, color='green')
    plt.tight_layout()
    plt.savefig(acc_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"准确率曲线已保存至: {acc_path}")

def plot_confusion_matrix(cm, classes, save_path):
    """绘制混淆矩阵"""
    fig, ax = plt.subplots(figsize=(12, 10))

    # 归一化
    cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]

    sns.heatmap(cm_normalized, annot=True, fmt='.2f', cmap='Blues',
                xticklabels=classes, yticklabels=classes,
                ax=ax, cbar_kws={'label': 'Proportion'})

    ax.set_xlabel('Predicted Label', fontsize=12)
    ax.set_ylabel('True Label', fontsize=12)
    ax.set_title('Confusion Matrix (Normalized)', fontsize=14)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"混淆矩阵已保存至: {save_path}")

def plot_class_distribution(sample_counts, class_names, save_path):
    """绘制类别分布柱状图"""
    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.bar(class_names, sample_counts, color='steelblue', edgecolor='navy')
    ax.set_xlabel('Class', fontsize=12)
    ax.set_ylabel('Number of Samples', fontsize=12)
    ax.set_title('Animals-10 Dataset Class Distribution', fontsize=14)
    plt.xticks(rotation=45, ha='right')

    # 在柱子上标注数值
    for bar, count in zip(bars, sample_counts):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 20,
                str(count), ha='center', va='bottom', fontsize=9)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"类别分布图已保存至: {save_path}")
