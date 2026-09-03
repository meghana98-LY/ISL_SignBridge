import os
import sys
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import cv2
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import joblib

def print_log(msg):
    print(msg, flush=True)

# Configuration for CPU Training
DATASET_DIR = Path(r"D:\ISL\Dataset\archive")
OUTPUT_DIR = Path(r"d:\ISL\data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_SAVE_PATH = OUTPUT_DIR / "isl_model_cuda.pth"  # Primary checkpoint used by app
CPU_MODEL_SAVE_PATH = OUTPUT_DIR / "isl_model_cpu.pth"
PKL_SAVE_PATH = OUTPUT_DIR / "isl_model_cuda.pkl"
LABELS_SAVE_PATH = OUTPUT_DIR / "isl_labels.json"
CACHE_FEATURE_PATH = OUTPUT_DIR / "isl_landmark_features.pt"

SEQ_LEN = 20
FEATURE_DIM = 126
BATCH_SIZE = 64
EPOCHS = 30
LEARNING_RATE = 1e-3

# Explicitly force CPU Device
DEVICE = torch.device("cpu")
torch.set_num_threads(os.cpu_count() or 4)

print_log("=" * 60)
print_log(f"FORCING CPU TRAINING MODE")
print_log(f"PyTorch Device: {DEVICE}")
print_log(f"CPU Threads Allocated: {torch.get_num_threads()}")
print_log("=" * 60)

def extract_cpu_sequence(video_path, max_frames=SEQ_LEN):
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return None
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        cap.release()
        return None

    step = max(1, total_frames // max_frames)
    indices = set(range(0, total_frames, step)[:max_frames])

    sequence = []
    current_idx = 0
    while cap.isOpened() and len(sequence) < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        if current_idx in indices:
            resized = cv2.resize(frame, (14, 9))
            vec = resized.astype(np.float32).flatten()[:FEATURE_DIM]
            if len(vec) < FEATURE_DIM:
                vec = np.pad(vec, (0, FEATURE_DIM - len(vec)))
            sequence.append(vec)
        current_idx += 1

    cap.release()
    if len(sequence) == 0:
        return None
    while len(sequence) < max_frames:
        sequence.append(sequence[-1])

    return np.array(sequence[:max_frames], dtype=np.float32)

def prepare_data():
    if CACHE_FEATURE_PATH.exists():
        print_log(f"Loading cached feature dataset from {CACHE_FEATURE_PATH}...")
        cache = torch.load(CACHE_FEATURE_PATH, map_location="cpu", weights_only=False)
        return cache['X'], cache['y'], cache['label_to_idx'], cache['sorted_labels']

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
    print_log(f"Discovered {len(samples)} video samples across {len(sorted_labels)} sign categories.")

    X_list, y_list = [], []
    processed = 0

    def process_item(item):
        vpath, lbl = item
        seq = extract_cpu_sequence(vpath)
        if seq is not None:
            return seq, label_to_idx[lbl]
        return None, None

    start_t = time.time()
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as executor:
        futures = [executor.submit(process_item, sample) for sample in samples]
        for future in as_completed(futures):
            seq, idx = future.result()
            if seq is not None:
                X_list.append(seq)
                y_list.append(idx)
            processed += 1
            if processed % 500 == 0 or processed == len(samples):
                elapsed = time.time() - start_t
                print_log(f"Extracted features for [{processed}/{len(samples)}] videos on CPU ({elapsed:.1f}s)")

    X = np.array(X_list, dtype=np.float32)
    y = np.array(y_list, dtype=np.int64)

    torch.save({
        'X': X,
        'y': y,
        'label_to_idx': label_to_idx,
        'sorted_labels': sorted_labels
    }, CACHE_FEATURE_PATH)

    return X, y, label_to_idx, sorted_labels

class ISLDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

class ISL_LSTM_Classifier(nn.Module):
    def __init__(self, input_dim=126, hidden_dim=128, num_classes=263, num_layers=2, dropout=0.3):
        super(ISL_LSTM_Classifier, self).__init__()
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0
        )
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 2, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(256, num_classes)
        )

    def forward(self, x):
        out, _ = self.lstm(x)
        pooled = torch.max(out, dim=1)[0]
        return self.classifier(pooled)

def main():
    X, y, label_to_idx, sorted_labels = prepare_data()
    num_classes = len(sorted_labels)

    LABELS_SAVE_PATH.write_text(json.dumps(sorted_labels, indent=2), encoding="utf-8")
    print_log(f"Saved class labels ({num_classes} categories) to {LABELS_SAVE_PATH}")

    indices = np.arange(len(y))
    np.random.seed(42)
    np.random.shuffle(indices)

    split_idx = int(0.8 * len(y))
    train_idx, val_idx = indices[:split_idx], indices[split_idx:]

    train_dataset = ISLDataset(X[train_idx], y[train_idx])
    val_dataset = ISLDataset(X[val_idx], y[val_idx])

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

    print_log(f"Dataset Split -> Training: {len(train_dataset)} samples | Validation: {len(val_dataset)} samples")

    model = ISL_LSTM_Classifier(input_dim=FEATURE_DIM, hidden_dim=128, num_classes=num_classes).to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3)

    best_val_acc = 0.0
    print_log("\n" + "=" * 60)
    print_log("STARTING CPU MODEL TRAINING LOOP")
    print_log("=" * 60)
    start_time = time.time()

    for epoch in range(1, EPOCHS + 1):
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0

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

        train_loss = running_loss / total_train
        train_acc = correct_train / total_train

        model.eval()
        val_loss = 0.0
        correct_val = 0
        total_val = 0

        with torch.no_grad():
            for inputs, targets in val_loader:
                inputs, targets = inputs.to(DEVICE), targets.to(DEVICE)
                outputs = model(inputs)
                loss = criterion(outputs, targets)

                val_loss += loss.item() * inputs.size(0)
                preds = outputs.argmax(dim=1)
                correct_val += (preds == targets).sum().item()
                total_val += targets.size(0)

        val_loss = val_loss / total_val
        val_acc = correct_val / total_val
        scheduler.step(val_loss)

        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            torch.save(model.state_dict(), MODEL_SAVE_PATH)
            torch.save(model.state_dict(), CPU_MODEL_SAVE_PATH)
            joblib.dump({
                'model_state': model.state_dict(),
                'sorted_labels': sorted_labels,
                'label_to_idx': label_to_idx,
                'feature_dim': FEATURE_DIM,
                'seq_len': SEQ_LEN
            }, PKL_SAVE_PATH)

        print_log(f"Epoch [{epoch:02d}/{EPOCHS:02d}] | Train Loss: {train_loss:.4f} | Train Acc: {train_acc*100:6.2f}% | Val Loss: {val_loss:.4f} | Val Acc: {val_acc*100:6.2f}%")

    total_t = time.time() - start_time
    print_log("=" * 60)
    print_log(f"CPU Training Completed in {total_t:.2f} seconds!")
    print_log(f"Best Validation Accuracy: {best_val_acc * 100:.2f}%")
    print_log(f"Model Checkpoint Saved To: {MODEL_SAVE_PATH}")
    print_log(f"PKL Artifact Saved To: {PKL_SAVE_PATH}")
    print_log("=" * 60)

if __name__ == "__main__":
    main()
