import os
import cv2
import numpy as np
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
import mediapipe as mp

def print_log(msg):
    print(msg, flush=True)

def extract_features(video_path, frame_skip=5, resize=(64, 64)):
    cap = cv2.VideoCapture(str(video_path))
    sequence, frame_count = [], 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        if frame_count % frame_skip != 0:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, resize)
        sequence.append(gray.flatten())
    cap.release()
    return np.mean(sequence, axis=0) if sequence else None

# Automatically detect local dataset directory or fallback
DATASET_DIR = Path(r"D:\ISL\Dataset\archive")
if not DATASET_DIR.exists():
    DATASET_DIR = Path(r"C:\Users\PALEM\Downloads\ISL_dataset")

OUTPUT_DIR = Path(r"d:\ISL\data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print_log(f"Using Dataset Directory: {DATASET_DIR}")

features, labels = [], []

for root, dirs, files in os.walk(DATASET_DIR):
    category = os.path.basename(root)
    for video_file in files:
        if video_file.lower().endswith((".mp4", ".avi", ".mov", ".mkv", ".webm")):
            video_path = os.path.join(root, video_file)
            print_log(f"Processing {category} -> {video_file}")
            feats = extract_features(video_path)
            if feats is not None:
                features.append(feats)
                labels.append(category)

X, y = np.array(features), np.array(labels)

if len(X) == 0:
    raise ValueError(f"No valid video samples found in {DATASET_DIR}!")

# Save partial features for reuse
np.save(OUTPUT_DIR / "X_features.npy", X)
np.save(OUTPUT_DIR / "y_labels.npy", y)
print_log(f"💾 Saved {len(X)} samples to {OUTPUT_DIR}")

# Encode + split
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)

X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

# Train XGBoost model
print_log("Training XGBoost Classifier...")
model = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="mlogloss")
model.fit(X_train, y_train)

acc = model.score(X_test, y_test)
print_log(f"✅ Validation Accuracy (partial data): {acc:.4f}")

# Save model
joblib.dump((model, encoder), OUTPUT_DIR / "isl_xgb_model.pkl")
print_log(f"💾 Model saved as {OUTPUT_DIR / 'isl_xgb_model.pkl'}")

# MediaPipe Solutions check
try:
    from mediapipe import solutions
    print_log(f"Available in solutions: {dir(solutions)}")
except Exception as e:
    print_log(f"MediaPipe solutions import note: {e}")
