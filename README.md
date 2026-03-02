# Diabetes Risk Predictor (Tkinter + Scikit-learn)

A simple desktop app that predicts diabetes risk from clinical measurements using a trained scikit-learn model.  
The UI is built with **Tkinter** and includes input validation, tooltips, and an animated risk progress bar.

> **Note (Security):** This project loads `.pkl` files with `pickle`. Only run the app with model files you trust.

---

## Project Structure

- `gui.py` — Tkinter application
- `diabetes_model.pkl` — trained model
- `scaler.pkl` — feature scaler used before prediction
- `diabetes.csv` — training dataset (Pima Indians Diabetes dataset format)
- `main.ipynb` — training / experimentation notebook

---

## Setup

Create and activate a virtual environment (recommended), then install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python gui.py
```

---

## Inputs

The app expects these features (same order as in `diabetes.csv`):

- Pregnancies
- Glucose
- BloodPressure
- SkinThickness
- Insulin
- BMI
- DiabetesPedigreeFunction
- Age

---

## Türkçe Kısa Not

Bu repo, Tkinter arayüzü ile diyabet tahmini yapan basit bir masaüstü uygulamasıdır.  
Çalıştırmak için:

```bash
pip install -r requirements.txt
python gui.py
```

