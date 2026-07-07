"""Train a defect classifier on the NEU metal surface dataset."""

from __future__ import annotations

import json
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, models, transforms

from config import DATASET_DIR, DEFECT_CLASSES, IMAGE_SIZE, MODEL_DIR, MODEL_PATH


def build_model(num_classes: int) -> nn.Module:
    weights = models.MobileNet_V3_Small_Weights.IMAGENET1K_V1
    model = models.mobilenet_v3_small(weights=weights)
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)
    return model


def get_transforms():
    train_tf = transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    eval_tf = transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    return train_tf, eval_tf


def train(epochs: int = 5, batch_size: int = 32, lr: float = 1e-3) -> dict:
    train_dir = DATASET_DIR / "train"
    valid_dir = DATASET_DIR / "valid"

    if not train_dir.exists():
        raise FileNotFoundError(f"Training data not found at {train_dir}")

    train_tf, eval_tf = get_transforms()
    full_train = datasets.ImageFolder(str(train_dir), transform=train_tf)
    valid_ds = datasets.ImageFolder(str(valid_dir), transform=eval_tf) if valid_dir.exists() else None

    train_loader = DataLoader(full_train, batch_size=batch_size, shuffle=True, num_workers=0)
    valid_loader = (
        DataLoader(valid_ds, batch_size=batch_size, shuffle=False, num_workers=0)
        if valid_ds
        else None
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = build_model(len(DEFECT_CLASSES)).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.5)

    history = {"epochs": [], "train_loss": [], "train_acc": [], "valid_acc": []}
    print(f"Training on {device} | {len(full_train)} images | {epochs} epochs", flush=True)

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        t0 = time.time()

        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, predicted = outputs.max(1)
            total += labels.size(0)
            correct += predicted.eq(labels).sum().item()

        scheduler.step()
        train_loss = running_loss / total
        train_acc = 100.0 * correct / total

        valid_acc = None
        if valid_loader:
            model.eval()
            v_correct = 0
            v_total = 0
            with torch.no_grad():
                for images, labels in valid_loader:
                    images, labels = images.to(device), labels.to(device)
                    outputs = model(images)
                    _, predicted = outputs.max(1)
                    v_total += labels.size(0)
                    v_correct += predicted.eq(labels).sum().item()
            valid_acc = 100.0 * v_correct / v_total

        elapsed = time.time() - t0
        msg = f"Epoch {epoch}/{epochs} | loss={train_loss:.4f} | train_acc={train_acc:.1f}%"
        if valid_acc is not None:
            msg += f" | valid_acc={valid_acc:.1f}%"
        msg += f" | {elapsed:.1f}s"
        print(msg, flush=True)

        history["epochs"].append(epoch)
        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)
        history["valid_acc"].append(valid_acc)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    checkpoint = {
        "model_state_dict": model.state_dict(),
        "class_names": full_train.classes,
        "image_size": IMAGE_SIZE,
        "history": history,
    }
    torch.save(checkpoint, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")

    history_path = MODEL_DIR / "training_history.json"
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

    return history


if __name__ == "__main__":
    train()
