import os
import tkinter as tk
from tkinter import ttk, messagebox
import pickle
import numpy as np

VALID_COLOR = "#1a1f3d"
ERROR_COLOR = "#3b1f2b"
OK_COLOR = "#1f3b2b"
btn_predict = None

# -----------------------------
# TOOLTIP SINIFI
# -----------------------------
class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None

        widget.bind("<Enter>", self.show_tooltip)
        widget.bind("<Leave>", self.hide_tooltip)

    def show_tooltip(self, event=None):
        if self.tip_window:
            return

        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 20

        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")

        label = tk.Label(
            tw,
            text=self.text,
            justify="left",
            background="#1a1f3d",
            foreground="white",
            relief="solid",
            borderwidth=1,
            font=("Segoe UI", 9),
            padx=8,
            pady=4
        )
        label.pack()

    def hide_tooltip(self, event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


# -----------------------------
# MODELLERİ YÜKLE (GÜVENLİ)
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(BASE_DIR, "diabetes_model.pkl")
scaler_path = os.path.join(BASE_DIR, "scaler.pkl")

with open(model_path, "rb") as f:
    model = pickle.load(f)

with open(scaler_path, "rb") as f:
    scaler = pickle.load(f)


# -----------------------------
# MODERN TEMA
# -----------------------------
def set_modern_theme(root):
    try:
        root.tk.call("source", "sun-valley.tcl")
        ttk.Style().theme_use("dark")
    except:
        pass


# -----------------------------
# GİRİŞ ARALIKLARI
# -----------------------------
RANGES = {
    "Gebelik Sayısı": (0, 20),
    "Glukoz": (50, 300),
    "Tansiyon": (30, 200),
    "Deri Kalınlığı": (0, 100),
    "İnsulin": (0, 900),
    "BMI": (10, 70),
    "Diabetes Pedigree": (0.0, 3.0),
    "Yaş": (0, 120)
}

# -----------------------------
# TOOLTIP AÇIKLAMALARI
# -----------------------------
TOOLTIPS = {
    "Gebelik Sayısı": "Geçmişteki toplam gebelik sayısı",
    "Glukoz": "Açlık kan şekeri seviyesi (mg/dL)",
    "Tansiyon": "Dinlenme halindeki kan basıncı (mm Hg)",
    "Deri Kalınlığı": "Triseps bölgesinden ölçülen deri kalınlığı (mm)",
    "İnsulin": "2 saatlik serum insülin seviyesi (mu U/ml)",
    "BMI": "Vücut Kitle İndeksi (kg / m²)",
    "Diabetes Pedigree": "Aile geçmişine bağlı genetik diyabet risk katsayısı",
    "Yaş": "Hastanın yaşı"
}


# -----------------------------
# RİSK BAR ANİMASYONU (YAZI KALDIRILDI)
# -----------------------------
def animate_risk(target):
    current = risk_var.get()
    if current < target:
        risk_var.set(current + 1)
        root.after(15, lambda: animate_risk(target))


def validate_entry(event=None):
    all_valid = True

    for entry, label in zip(entries, labels):
        value = entry.get().strip()
        min_val, max_val = RANGES[label]

        if value == "":
            entry.config(bg=VALID_COLOR)
            all_valid = False
            continue

        try:
            value = float(value)
            if min_val <= value <= max_val:
                entry.config(bg=OK_COLOR)
            else:
                entry.config(bg=ERROR_COLOR)
                all_valid = False
        except ValueError:
            entry.config(bg=ERROR_COLOR)
            all_valid = False

    btn_predict.config(state=tk.NORMAL if all_valid else tk.DISABLED)


# -----------------------------
# TAHMİN FONKSİYONU (Risk Skorlu)
# -----------------------------
def predict():
    try:
        values = []
        for entry, label in zip(entries, labels):
            value = float(entry.get())
            min_val, max_val = RANGES[label]

            if not (min_val <= value <= max_val):
                messagebox.showerror(
                    "Geçersiz Değer",
                    f"{label} için değer {min_val} ile {max_val} arasında olmalıdır!"
                )
                return

            values.append(value)

        # Ölçekleme
        scaled = scaler.transform([values])

        # Tahmin
        result = model.predict(scaled)[0]

        # Olasılık → Risk Skoru (%)
        prob = model.predict_proba(scaled)[0][1]
        risk_score = int(prob * 100)

        # Riske göre bar rengi
        if risk_score < 30:
            style.configure("Risk.Horizontal.TProgressbar", background="#4dff88")
            color = "#4dff88"
            text = "Düşük Risk"
        elif risk_score < 60:
            style.configure("Risk.Horizontal.TProgressbar", background="#ffbb33")
            color = "#ffbb33"
            text = "Orta Risk"
        else:
            style.configure("Risk.Horizontal.TProgressbar", background="#ff4d4d")
            color = "#ff4d4d"
            text = "Yüksek Risk"

        # Animasyonlu doldur
        risk_var.set(0)
        animate_risk(risk_score)

        lbl_result.config(
            text=f"Sonuç: {'Diyabet VAR' if result == 1 else 'Diyabet YOK'}\n"
                 f"Risk Skoru: %{risk_score} - {text}",
            fg=color
        )

    except ValueError:
        messagebox.showerror("Hata", "Lütfen tüm alanlara sayısal değer giriniz!")


# -----------------------------
# ARAYÜZ
# -----------------------------
root = tk.Tk()
root.title("Diyabet Tahmin Sistemi - Modern UI")
root.geometry("520x700")
root.configure(bg="#0d0f26")

set_modern_theme(root)

# Başlık
tk.Label(
    root,
    text="🩺 Diyabet Tahmin Sistemi",
    font=("Segoe UI", 20, "bold"),
    bg="#0d0f26",
    fg="#a88fff"
).pack(pady=15)

# Frame
frame = tk.Frame(root, bg="#131736", padx=25, pady=25)
frame.pack(pady=10)

labels = [
    "Gebelik Sayısı",
    "Glukoz",
    "Tansiyon",
    "Deri Kalınlığı",
    "İnsulin",
    "BMI",
    "Diabetes Pedigree",
    "Yaş"
]

entries = []

for i, text in enumerate(labels):
    min_val, max_val = RANGES[text]

    tk.Label(
        frame,
        text=text,
        font=("Segoe UI", 11),
        bg="#131736",
        fg="#dcdcff"
    ).grid(row=i, column=0, pady=8, sticky="w")

    ent = tk.Entry(
        frame,
        font=("Segoe UI", 11),
        width=12,
        bg="#1a1f3d",
        fg="white",
        relief="flat",
        insertbackground="white"
    )
    ent.grid(row=i, column=1, pady=8, padx=5)
    ent.bind("<KeyRelease>", validate_entry)
    ent.bind("<FocusOut>", validate_entry)

    # Aralık
    tk.Label(
        frame,
        text=f"({min_val} - {max_val})",
        font=("Segoe UI", 9),
        bg="#131736",
        fg="#9fa4ff"
    ).grid(row=i, column=2, padx=5, sticky="w")

    # Tooltip ikonu
    info = tk.Label(
        frame,
        text="ℹ️",
        font=("Segoe UI", 11),
        bg="#131736",
        fg="#a88fff",
        cursor="hand2"
    )
    info.grid(row=i, column=3, padx=5)

    ToolTip(info, TOOLTIPS[text])

    entries.append(ent)

# Tahmin butonu
btn_predict = tk.Button(
    root,
    text="Tahmin Yap",
    command=predict,
    font=("Segoe UI", 14, "bold"),
    bg="#8f5eff",
    fg="white",
    activebackground="#a77bff",
    activeforeground="white",
    relief="flat",
    padx=20,
    pady=10,
    state=tk.DISABLED
)
btn_predict.pack(pady=20)

# -----------------------------
# RİSK PROGRESS BAR
# -----------------------------
style = ttk.Style()
style.theme_use("default")

style.configure(
    "Risk.Horizontal.TProgressbar",
    troughcolor="#1a1f3d",
    background="#4dff88",
    thickness=22
)

risk_var = tk.IntVar()

risk_bar = ttk.Progressbar(
    root,
    orient="horizontal",
    length=360,
    mode="determinate",
    maximum=100,
    variable=risk_var,
    style="Risk.Horizontal.TProgressbar"
)
risk_bar.pack(pady=10)

# Sonuç etiketi
lbl_result = tk.Label(
    root,
    text="",
    font=("Segoe UI", 16, "bold"),
    bg="#0d0f26"
)
lbl_result.pack(pady=10)

validate_entry()
root.mainloop()