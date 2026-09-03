import os
import json
import time
from pathlib import Path
import cv2
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import torchvision.models as models
import torchvision.transforms as transforms
import joblib

def print_log(msg):
    print(msg, flush=True)

DATASET_DIR = Path(r"D:\ISL\Dataset\archive")
OUTPUT_DIR = Path(r"d:\ISL\data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PTH_SAVE_PATH = OUTPUT_DIR / "isl_model_cuda.pth"
PKL_SAVE_PATH = OUTPUT_DIR / "isl_model_cuda.pkl"
LABELS_SAVE_PATH = OUTPUT_DIR / "isl_labels.json"
CACHE_PATH = OUTPUT_DIR / "isl_resnet_features.pt"

SEQ_LEN = 10
BATCH_SIZE = 64
EPOCHS = 20
LEARNING_RATE = 1e-3

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print_log("=" * 60)
print_log(f"Using Device: {DEVICE}")
if torch.cuda.is_available():
    print_log(f"GPU Name: {torch.cuda.get_device_name(0)}")
print_log("=" * 60)

# ResNet Feature Extractor
class ResNetFeatureExtractor(nn.Module):
    def __init__(self):
        super(ResNetFeatureExtractor, self).__init__()
        resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        # Remove final classification layer
        self.backbone = nn.Sequential(*list(resnet.children())[:-1])
        
    def forward(self, x):
        # x shape: [N, 3, 112, 112]
        feat = self.backbone(x) # [N, 512, 1, 1]
        return feat.view(feat.size(0), -1) # [N, 512]

transform = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((112, 112)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def extract_video_tensor(video_path, feature_extractor):
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return None

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        cap.release()
        return None

    step = max(1, total_frames // SEQ_LEN)
    indices = set(range(0, total_frames, step)[:SEQ_LEN])

    frames = []
    curr = 0
    while cap.isOpened() and len(frames) < SEQ_LEN:
        ret, frame = cap.read()
        if not ret:
            break
        if curr in indices:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            tensor_img = transform(frame_rgb)
            frames.append(tensor_img)
        curr += 1

    cap.release()
    if len(frames) == 0:
        return None

    while len(frames) < SEQ_LEN:
        frames.append(frames[-1])

    # Batch process through ResNet on GPU
    video_tensor = torch.stack(frames[:SEQ_LEN]).to(DEVICE) # [10, 3, 112, 112]
    with torch.no_grad():
        feats = feature_extractor(video_tensor) # [10, 512]

    return feats.cpu().numpy()

def discover_dataset():
    print_log(f"Scanning dataset at {DATASET_DIR}...")
    samples = []
    labels_set = set()

    for ext in ["*.MOV", "*.mp4", "*.avi"]:
        for path in DATASET_DIR.rglob(ext):
            sign_folder = path.parent.name
            clean_label = sign_folder.split(".", 1)[-1].strip().upper() if "." in sign_folder else sign_folder.strip().upper()
            samples.append((str(path), clean_label))
            labels_set.add(clean_label)

    sorted_labels = sorted(list(labels_set))
    label_to_idx = {lbl: i for i, lbl in enumerate(sorted_labels)}
    
    print_log(f"Found {len(samples)} video samples across {len(sorted_labels)} categories.")
    return samples, label_to_idx, sorted_labels

class ISLDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

class ISL_Classifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, num_classes):
        super(ISL_Classifier, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.BatchNorm1d(hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim, num_classes)
        )

    def forward(self, x):
        # x shape: [batch, seq_len, 512] -> mean pool over seq_len
        pooled = torch.mean(x, dim=1)
        return self.fc(pooled)

def prepare_features():
    if CACHE_PATH.exists():
        print_log(f"Loading cached ResNet features from: {CACHE_PATH}")
        cache = torch.load(CACHE_PATH, weights_only=False)
        return cache['X'], cache['y'], cache['label_to_idx'], cache['sorted_labels']

    extractor = ResNetFeatureExtractor().to(DEVICE)
    extractor.eval()

    samples, label_to_idx, sorted_labels = discover_dataset()
    X_list, y_list = [], []

    print_log("Extracting PyTorch ResNet18 GPU features...")
    start_t = time.time()

    for idx, (path, label) in enumerate(samples):
        feats = extract_video_tensor(path, extractor)
        if feats is not None:
            X_list.append(feats)
            y_list.append(label_to_idx[label])

        if (idx + 1) % 200 == 0 or (idx + 1) == len(samples):
            elapsed = time.time() - start_t
            print_log(f"Processed [{idx+1}/{len(samples)}] videos ({elapsed:.1f}s)")

    X = np.array(X_list, dtype=np.float32)
    y = np.array(y_list, dtype=np.int64)

    print_log(f"Saving ResNet feature matrix {X.shape} to cache...")
    torch.save({
        'X': X,
        'y': y,
        'label_to_idx': label_to_idx,
        'sorted_labels': sorted_labels
    }, CACHE_PATH)

    return X, y, label_to_idx, sorted_labels

def main():
    X, y, label_to_idx, sorted_labels = prepare_features()
    num_classes = len(sorted_labels)

    LABELS_SAVE_PATH.write_text(json.dumps(sorted_labels, indent=2), encoding="utf-8")

    indices = np.arange(len(y))
    np.random.seed(42)
    np.random.shuffle(indices)

    split_idx = int(0.8 * len(y))
    train_idx, val_idx = indices[:split_idx], indices[split_idx:]

    train_dataset = ISLDataset(X[train_idx], y[train_idx])
    val_dataset = ISLDataset(X[val_idx], y[val_idx])

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

    print_log(f"Training on {len(train_dataset)} samples | Validation on {len(val_dataset)} samples")

    model = ISL_Classifier(input_dim=512, hidden_dim=256, num_classes=num_classes).to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=1e-4)

    best_val_acc = 0.0
    print_log("\nSTARTING CUDA GPU TRAINING LOOP...")

    for epoch in range(1, EPOCHS + 1):
        model.train()
        running_loss, correct_train, total_train = 0.0, 0, 0

        for inputs, targets in train_loader:
            inputs, targets = inputs.to(DEVICE), targets.to(DEVICE)
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * inputs.size(0)
            preds = outputs.argmax(dim=1)
            correct_train += (preds == targets).sum().item()
            total_train += targets.size(0)

        train_acc = correct_train / total_train

        model.eval()
        val_loss, correct_val, total_val = 0.0, 0, 0
        with torch.no_grad():
            for inputs, targets in val_loader:
                inputs, targets = inputs.to(DEVICE), targets.to(DEVICE)
                outputs = model(inputs)
                loss = criterion(outputs, targets)
                val_loss += loss.item() * inputs.size(0)
                preds = outputs.argmax(dim=1)
                correct_val += (preds == targets).sum().item()
                total_val += targets.size(0)

        val_acc = correct_val / total_val

        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            torch.save(model.state_dict(), PTH_SAVE_PATH)
            joblib.dump({
                'model_state': model.state_dict(),
                'sorted_labels': sorted_labels,
                'label_to_idx': label_to_idx,
                'val_accuracy': val_acc
            }, PKL_SAVE_PATH)

        print_log(f"Epoch [{epoch:02d}/{EPOCHS:02d}] | Train Acc: {train_acc*100:.2f}% | Val Acc: {val_acc*100:.2f}% | Best Val Acc: {best_val_acc*100:.2f}%")

    print_log("=" * 60)
    print_log(f"🎉 FINAL BEST VALIDATION ACCURACY: {best_val_acc*100:.2f}%")
    print_log(f"💾 PKL Model Saved To: {PKL_SAVE_PATH}")
    print_log(f"💾 PTH Model Saved To: {PTH_SAVE_PATH}")
    print_log("=" * 60)

if __name__ == "__main__":
    main()
