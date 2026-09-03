import os
import sys
import json
import time
from pathlib import Path
import cv2
import numpy as np
import torch
import torch.nn as nn
import torchvision.models as models
import torchvision.transforms as transforms
import joblib

DATASET_DIR = Path(r"D:\ISL\Dataset\archive")
OUTPUT_DIR = Path(r"d:\ISL\data")

PTH_PATH = OUTPUT_DIR / "isl_model_cuda.pth"
PKL_PATH = OUTPUT_DIR / "isl_model_cuda.pkl"
LABELS_PATH = OUTPUT_DIR / "isl_labels.json"

SEQ_LEN = 10
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

transform = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((112, 112)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

class ResNetFeatureExtractor(nn.Module):
    def __init__(self):
        super(ResNetFeatureExtractor, self).__init__()
        resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        self.backbone = nn.Sequential(*list(resnet.children())[:-1])
        
    def forward(self, x):
        feat = self.backbone(x)
        return feat.view(feat.size(0), -1)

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

class ISL_Classifier(nn.Module):
    def __init__(self, input_dim=512, hidden_dim=256, num_classes=263):
        super(ISL_Classifier, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.BatchNorm1d(hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim, num_classes)
        )

    def forward(self, x):
        pooled = torch.mean(x, dim=1)
        return self.fc(pooled)

def extract_video_features(video_path, extractor, is_lstm=False):
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return None

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        cap.release()
        return None

    seq_len = 20 if is_lstm else 10
    step = max(1, total_frames // seq_len)
    indices = set(range(0, total_frames, step)[:seq_len])

    if is_lstm:
        sequence = []
        curr = 0
        while cap.isOpened() and len(sequence) < seq_len:
            ret, frame = cap.read()
            if not ret:
                break
            if curr in indices:
                # 126-dim normalized frame vector
                resized = cv2.resize(frame, (14, 9))
                vec = resized.astype(np.float32).flatten()[:126]
                if len(vec) < 126:
                    vec = np.pad(vec, (0, 126 - len(vec)))
                sequence.append(vec)
            curr += 1
        cap.release()
        if len(sequence) == 0:
            return None
        while len(sequence) < seq_len:
            sequence.append(sequence[-1])
        return torch.tensor(np.array([sequence]), dtype=torch.float32)
    else:
        frames = []
        curr = 0
        while cap.isOpened() and len(frames) < seq_len:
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

        while len(frames) < seq_len:
            frames.append(frames[-1])

        video_tensor = torch.stack(frames[:seq_len]).to(DEVICE)
        with torch.no_grad():
            feats = extractor(video_tensor)

        return feats.unsqueeze(0) # [1, 10, 512]

def test_single_video(video_path, model, extractor, labels):
    print(f"\n" + "=" * 60)
    print(f"Testing Video: {video_path}")
    ground_truth = Path(video_path).parent.name
    clean_gt = ground_truth.split(".", 1)[-1].strip().upper() if "." in ground_truth else ground_truth.strip().upper()
    print(f"Ground Truth Sign Label: {clean_gt}")

    is_lstm = isinstance(model, ISL_LSTM_Classifier)
    feats = extract_video_features(video_path, extractor, is_lstm=is_lstm)
    if feats is None:
        print("Error: Failed to read video or extract features.")
        return

    with torch.no_grad():
        logits = model(feats.to(DEVICE))
        probs = torch.softmax(logits, dim=1)[0]

    topk_probs, topk_indices = torch.topk(probs, k=3)
    
    print("\n--- Model Predictions ---")
    for rank, (idx, prob) in enumerate(zip(topk_indices.tolist(), topk_probs.tolist()), 1):
        pred_label = labels[idx] if idx < len(labels) else f"Class #{idx}"
        match_symbol = "✅ (MATCH)" if pred_label == clean_gt else ""
        print(f"Rank {rank}: {pred_label:<20} | Confidence: {prob*100:6.2f}% {match_symbol}")
    print("=" * 60)

def main():
    if not LABELS_PATH.exists():
        print(f"Error: {LABELS_PATH} not found.")
        return

    labels = json.loads(LABELS_PATH.read_text(encoding="utf-8"))
    num_classes = len(labels)

    print(f"Loaded {num_classes} ISL category labels from {LABELS_PATH}")

    # Load ResNet extractor
    extractor = ResNetFeatureExtractor().to(DEVICE)
    extractor.eval()

    state_dict = None
    if PTH_PATH.exists():
        state_dict = torch.load(PTH_PATH, map_location=DEVICE, weights_only=True)
        print(f"Loaded weights dictionary from: {PTH_PATH}")
    elif PKL_PATH.exists():
        data = joblib.load(PKL_PATH)
        state_dict = data.get('model_state', data)
        print(f"Loaded PKL weights dictionary from: {PKL_PATH}")

    if state_dict is not None and "lstm.weight_ih_l0" in state_dict:
        model = ISL_LSTM_Classifier(input_dim=126, hidden_dim=128, num_classes=num_classes).to(DEVICE)
        model.load_state_dict(state_dict)
        print("Using ISL_LSTM_Classifier model architecture.")
    elif state_dict is not None:
        model = ISL_Classifier(input_dim=512, hidden_dim=256, num_classes=num_classes).to(DEVICE)
        model.load_state_dict(state_dict)
        print("Using ISL_Classifier (ResNet visual embeddings) model architecture.")
    else:
        model = ISL_Classifier(input_dim=512, hidden_dim=256, num_classes=num_classes).to(DEVICE)
        print("Initialized base model architecture.")

    model.eval()

    # Pick sample videos from dataset if custom video not specified
    if len(sys.argv) > 1:
        test_single_video(sys.argv[1], model, extractor, labels)
    else:
        sample_videos = list(DATASET_DIR.rglob("*.MOV"))[:5]
        if not sample_videos:
            sample_videos = list(DATASET_DIR.rglob("*.mp4"))[:5]
        
        print(f"\nRunning Model Agent Inference Test on {len(sample_videos)} Sample Videos...\n")
        for v_path in sample_videos:
            test_single_video(v_path, model, extractor, labels)

if __name__ == "__main__":
    main()
