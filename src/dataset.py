import os
import sys
from PIL import Image

import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import CLASSES, CLASS_TO_IDX, IDX_TO_CLASS, DATA_PATH, _CLASS_TRANSLATIONS

# Try to scan raw-img folder; fall back to hardcoded config
_HAS_DATASET = os.path.isdir(DATA_PATH)
if _HAS_DATASET:
    try:
        ITALIAN_CATEGORIES = sorted([d for d in os.listdir(DATA_PATH)
                                     if os.path.isdir(os.path.join(DATA_PATH, d))])
    except Exception:
        _HAS_DATASET = False
        ITALIAN_CATEGORIES = []
else:
    ITALIAN_CATEGORIES = []

def get_train_transform(input_size=224):
    """Training data augmentation"""
    return transforms.Compose([
        transforms.Resize((input_size, input_size)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])

def get_val_transform(input_size=224):
    """Validation / inference preprocessing"""
    return transforms.Compose([
        transforms.Resize((input_size, input_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])

class AnimalsDataset(Dataset):
    """Animals-10 dataset loader (requires raw-img/ folder)"""

    def __init__(self, data_dir=DATA_PATH, transform=None):
        if not _HAS_DATASET:
            raise RuntimeError(
                "Dataset not found! Please download Animals-10 and place 'raw-img/' "
                "in the project root folder.\n"
                "Download: https://www.kaggle.com/datasets/alessiocorrado99/animals10"
            )
        self.data_dir = data_dir
        self.transform = transform
        self.samples = []
        self.classes = CLASSES

        for italian_name in ITALIAN_CATEGORIES:
            cat_path = os.path.join(data_dir, italian_name)
            if not os.path.isdir(cat_path):
                continue
            english_name = _CLASS_TRANSLATIONS.get(italian_name, italian_name)
            label = CLASS_TO_IDX.get(english_name, -1)
            if label == -1:
                continue

            for fname in os.listdir(cat_path):
                if fname.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif")):
                    self.samples.append((os.path.join(cat_path, fname), label))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        img_path, label = self.samples[idx]
        image = Image.open(img_path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image, label

    @staticmethod
    def create_dataloaders(batch_size=64, input_size=224, val_split=0.2, num_workers=0):
        """Create train/val DataLoaders (requires dataset)"""
        full_dataset = AnimalsDataset(transform=None)
        val_size = int(len(full_dataset) * val_split)
        train_size = len(full_dataset) - val_size

        train_dataset, val_dataset = torch.utils.data.random_split(
            full_dataset, [train_size, val_size]
        )

        train_dataset.dataset.transform = get_train_transform(input_size)
        val_dataset.dataset.transform = get_val_transform(input_size)

        train_loader = DataLoader(train_dataset, batch_size=batch_size,
                                  shuffle=True, num_workers=num_workers)
        val_loader = DataLoader(val_dataset, batch_size=batch_size,
                                shuffle=False, num_workers=num_workers)

        return train_loader, val_loader
