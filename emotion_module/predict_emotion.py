
from pathlib import Path

import numpy as np
import librosa
import joblib


# Locate the saved ML model
MODEL_PATH = Path(__file__).parent / "emotion_model.pkl"

# Load the trained model
saved_data = joblib.load(MODEL_PATH)

model = saved_data["model"]
EMOTIONS = saved_data["emotions"]


def predict_emotion(audio_path):

    # Load audio using the same settings as training
    audio, sample_rate = librosa.load(
        audio_path,
        sr=16000,
        mono=True
    )

    # Extract MFCC features
    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sample_rate,
        n_mfcc=40
    )

    # Calculate mean and standard deviation
    mean = np.mean(mfcc, axis=1)
    std = np.std(mfcc, axis=1)

    features = np.concatenate([mean, std])

    # Predict emotion
    prediction = model.predict([features])[0]

    return prediction
