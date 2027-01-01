
from pathlib import Path
from collections import Counter

import numpy as np
import librosa
import joblib

from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Dataset location
DATASET_PATH = Path(__file__).parent / "dataset"

# Emotion labels from RAVDESS filenames
EMOTIONS = {
    "01": "neutral",
    "02": "calm",
    "03": "happy",
    "04": "sad",
    "05": "angry",
    "06": "fearful",
    "07": "disgust",
    "08": "surprised"
}


# Extract MFCC features from one audio recording
def extract_features(audio_path):

    audio, sample_rate = librosa.load(
        audio_path,
        sr=16000,
        mono=True
    )

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sample_rate,
        n_mfcc=40
    )

    # Calculate mean and standard deviation
    mean = np.mean(mfcc, axis=1)
    std = np.std(mfcc, axis=1)

    # Combine into one feature vector
    return np.concatenate([mean, std])


# Prepare dataset
X = []
y = []
groups = []

audio_files = list(DATASET_PATH.rglob("*.wav"))

print("Total WAV files found:", len(audio_files))
print("\nExtracting MFCC features...")

for index, file in enumerate(audio_files):

    parts = file.stem.split("-")

    if len(parts) != 7:
        continue

    modality = parts[0]
    vocal_channel = parts[1]
    emotion_code = parts[2]
    actor_id = parts[6]

    # Select audio-only speech recordings
    if modality != "03" or vocal_channel != "01":
        continue

    if emotion_code not in EMOTIONS:
        continue

    try:
        features = extract_features(file)

        X.append(features)
        y.append(EMOTIONS[emotion_code])
        groups.append(actor_id)

    except Exception as error:
        print(f"Could not process {file.name}: {error}")

    if (index + 1) % 100 == 0:
        print(f"Processed {index + 1} files...")


X = np.array(X)
y = np.array(y)
groups = np.array(groups)

print("\nFeature extraction complete!")
print("Total recordings processed:", len(X))
print("Feature vector shape:", X.shape)

if len(X) == 0:
    raise ValueError("No recordings were processed. Check the dataset path.")

print("\nEmotion distribution:")
for emotion, count in sorted(Counter(y).items()):
    print(f"{emotion}: {count}")


# Split by actor to avoid speaker leakage
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.25,
    random_state=42
)

train_indices, test_indices = next(
    splitter.split(X, y, groups)
)

X_train = X[train_indices]
X_test = X[test_indices]

y_train = y[train_indices]
y_test = y[test_indices]

print("\nTraining recordings:", len(X_train))
print("Testing recordings:", len(X_test))


# Build SVM classifier
model = make_pipeline(
    StandardScaler(),
    SVC(
        kernel="rbf",
        C=10,
        gamma="scale",
        class_weight="balanced"
    )
)

print("\nTraining emotion classifier...")

model.fit(X_train, y_train)

print("\nTraining complete!")


# Evaluate model
predictions = model.predict(X_test)

print("\nACCURACY:")
print(accuracy_score(y_test, predictions))

print("\nCLASSIFICATION REPORT:")
print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)

print("\nCONFUSION MATRIX:")
labels = sorted(EMOTIONS.values())

print(labels)
print(confusion_matrix(y_test, predictions, labels=labels))


# Save trained model
model_path = Path(__file__).parent / "emotion_model.pkl"

joblib.dump(
    {
        "model": model,
        "emotions": EMOTIONS,
        "sample_rate": 16000,
        "n_mfcc": 40
    },
    model_path
)

print("\nModel saved successfully!")
print("Location:", model_path)
