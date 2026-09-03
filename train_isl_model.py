import os
import sys
import glob
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import cv2
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import mediapipe as mp

def print_log(msg):
    print(msg, flush=True)

# Configuration
DATASET_DIR = Path(r"D:\ISL\Dataset\archive")
OUTPUT_DIR = Path(r"d:\ISL\data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_SAVE_PATH = OUTPUT_DIR / "isl_model_cuda.pth"
LABELS_SAVE_PATH = OUTPUT_DIR / "isl_labels.json"
CACHE_FEATURE_PATH = OUTPUT_DIR / "isl_landmark_features.pt"

SEQ_LEN = 20
FEATURE_DIM = 126  # 2 hands * 21 landmarks * 3 coords (x, y, z)
BATCH_SIZE = 64
EPOCHS = 30
LEARNING_RATE = 1e-3

# Check CUDA GPU
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print_log("=" * 60)
print_log(f"Using PyTorch Device: {DEVICE}")
if torch.cuda.is_available():
    print_log(f"CUDA GPU Device Name: {torch.cuda.get_device_name(0)}")
    print_log(f"CUDA Version: {torch.version.cuda}")
print_log("=" * 60)

# MediaPipe Setup
mp_hands = getattr(getattr(mp, 'solutions', None), 'hands', None)

def process_single_video(item):
    video_path, label_idx, max_frames = item
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return None, None

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        cap.release()
        return None, None

    step = max(1, total_frames // max_frames)
    frame_indices = set(range(0, total_frames, step)[:max_frames])

    sequence = []
    hands_detector = None
    if mp_hands is not None:
        hands_detector = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )

    current_idx = 0
    while cap.isOpened() and len(sequence) < max_frames:
        ret, frame = cap.read()
        if not ret:
            break

        if current_idx in frame_indices:
            frame_vec = np.zeros(FEATURE_DIM, dtype=np.float32)
            if hands_detector is not None:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = hands_detector.process(rgb)
                if res.multi_hand_landmarks:
                    for h_idx, hand_lm in enumerate(res.multi_hand_landmarks[:2]):
                        pts = np.array([[p.x, p.y, p.z] for p in hand_lm.landmark], dtype=np.float32)
                        pts = pts - pts[0]
                        scale = np.max(np.linalg.norm(pts[:, :2], axis=1))
                        if scale > 1e-6:
                            pts = pts / scale
                        offset = h_idx * 63
                        frame_vec[offset:offset+63] = pts.flatten()

            sequence.append(frame_vec)

        current_idx += 1

    cap.release()
    if hands_detector is not None:
        hands_detector.close()

    if len(sequence) == 0:
        return None, None

    while len(sequence) < max_frames:
        sequence.append(sequence[-1])

    return np.array(sequence[:max_frames], dtype=np.float32), label_idx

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
    
    print_log(f"Discovered {len(samples)} video samples across {len(sorted_labels)} sign categories.")
    return samples, label_to_idx, sorted_labels

class ISLDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

class ISL_LSTM_Classifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, num_classes, num_layers=2, dropout=0.3):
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
        # x: [batch, seq_len, input_dim]
        out, _ = self.lstm(x)
        # Max pooling across sequence length dimension
        pooled = torch.max(out, dim=1)[0]
        logits = self.classifier(pooled)
        return logits

def prepare_data():
    if CACHE_FEATURE_PATH.exists():
        print_log(f"Loading pre-extracted feature dataset from cache: {CACHE_FEATURE_PATH}")
        cache = torch.load(CACHE_FEATURE_PATH)
        return cache['X'], cache['y'], cache['label_to_idx'], cache['sorted_labels']

    samples, label_to_idx, sorted_labels = discover_dataset()
    if len(samples) == 0:
        raise RuntimeError(f"No videos found in {DATASET_DIR}")

    items = [(s[0], label_to_idx[s[1]], SEQ_LEN) for s in samples]
    X_list, y_list = [], []

    print_log(f"Extracting MediaPipe landmark features (using multithreading)...")
    start_t = time.time()
    completed = 0
    total = len(items)

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(process_single_video, item) for item in items]
        for fut in as_completed(futures):
            feat, lbl = fut.result()
            if feat is not None and lbl is not None:
                X_list.append(feat)
                y_list.append(lbl)
            completed += 1
            if completed % 100 == 0 or completed == total:
                elapsed = time.time() - start_t
                print_log(f"Progress: [{completed}/{total}] samples processed ({elapsed:.1f}s)")

    X = np.array(X_list, dtype=np.float32)
    y = np.array(y_list, dtype=np.int64)

    print_log(f"Saving feature matrix of shape {X.shape} to cache: {CACHE_FEATURE_PATH}")
    torch.save({
        'X': X,
        'y': y,
        'label_to_idx': label_to_idx,
        'sorted_labels': sorted_labels
    }, CACHE_FEATURE_PATH)

    return X, y, label_to_idx, sorted_labels

def main():
    X, y, label_to_idx, sorted_labels = prepare_data()
    num_classes = len(sorted_labels)
    
    LABELS_SAVE_PATH.write_text(json.dumps(sorted_labels, indent=2), encoding="utf-8")
    print_log(f"Saved class labels mapping ({num_classes} categories) to {LABELS_SAVE_PATH}")

    # 80/20 train/val split
    indices = np.arange(len(y))
    np.random.seed(42)
    np.random.shuffle(indices)

    split_idx = int(0.8 * len(y))
    train_idx, val_idx = indices[:split_idx], indices[split_idx:]

    train_dataset = ISLDataset(X[train_idx], y[train_idx])
    val_dataset = ISLDataset(X[val_idx], y[val_idx])

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)

    print_log(f"Dataset split -> Training samples: {len(train_dataset)} | Validation samples: {len(val_dataset)}")

    # Instantiate PyTorch Model on CUDA GPU
    model = ISL_LSTM_Classifier(
        input_dim=FEATURE_DIM,
        hidden_dim=128,
        num_classes=num_classes,
        num_layers=2,
        dropout=0.3
    ).to(DEVICE)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3)

    best_val_acc = 0.0
    print_log("\n" + "=" * 60)
    print_log("STARTING CUDA GPU TRAINING LOOP")
    print_log("=" * 60)
    start_train_t = time.time()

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

        # Validation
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
            # Save PKL version
            import joblib
            joblib.dump({
                'model_state': model.state_dict(),
                'sorted_labels': sorted_labels,
                'label_to_idx': label_to_idx,
                'feature_dim': FEATURE_DIM,
                'seq_len': SEQ_LEN
            }, OUTPUT_DIR / "isl_model_cuda.pkl")

        if torch.cuda.is_available():
            gpu_mem = torch.cuda.memory_allocated(0) / (1024 ** 2)
            print_log(f"Epoch [{epoch:02d}/{EPOCHS:02d}] | Train Loss: {train_loss:.4f} | Train Acc: {train_acc*100:.2f}% | Val Loss: {val_loss:.4f} | Val Acc: {val_acc*100:.2f}% | GPU Mem: {gpu_mem:.1f}MB")
        else:
            print_log(f"Epoch [{epoch:02d}/{EPOCHS:02d}] | Train Loss: {train_loss:.4f} | Train Acc: {train_acc*100:.2f}% | Val Loss: {val_loss:.4f} | Val Acc: {val_acc*100:.2f}%")

    total_t = time.time() - start_train_t
    print_log("=" * 60)
    print_log(f"CUDA GPU Training Completed in {total_t:.2f} seconds!")
    print_log(f"Best Validation Accuracy: {best_val_acc * 100:.2f}%")
    print_log(f"Trained Model Saved To: {MODEL_SAVE_PATH}")
    print_log(f"PKL Model Saved To: {OUTPUT_DIR / 'isl_model_cuda.pkl'}")
    print_log("=" * 60)

if __name__ == "__main__":
    main()
