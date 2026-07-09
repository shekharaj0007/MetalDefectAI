# 🔩 MetalDefectAI
### AI-Powered Metal Surface Defect Detection using Deep Learning
LIVE DEPLOYMENT AT https://metaldefectai.onrender.com/
MetalDefectAI is a Computer Vision application that automatically identifies defects on metal surfaces using Deep Learning. The platform provides an intuitive web interface where users can upload an image, classify the defect, explore defect categories, and browse real industrial dataset samples.

Unlike traditional defect detection systems that require manual inspection, MetalDefectAI provides fast, accurate, and scalable AI-based defect classification.

---

# ✨ Features

- 🔍 AI-powered metal defect classification
- 🖼 Upload any metal surface image for prediction
- 📚 Interactive defect library
- 🗂 Browse dataset gallery by defect category
- 📊 Dashboard showing project information
- ⚡ Fast PyTorch inference
- 🌐 Flask Web Application
- 🎯 Six industrial defect categories

---

# 🧠 Supported Defect Types

- Crazing
- Inclusion
- Patches
- Pitted Surface
- Rolled Scale
- Scratches

---

# 🛠 Tech Stack

| Category | Technologies |
|----------|--------------|
| Language | Python |
| Backend | Flask |
| Deep Learning | PyTorch |
| Computer Vision | TorchVision, Pillow |
| Frontend | HTML, CSS, JavaScript |
| Dataset | Metal Surface Defects Dataset |

---

# 📸 Application Screenshots

## 🏠 Dashboard

![Dashboard](assets/Dashboard%20MetalDefectAI.png)

---

## 🤖 AI Defect Classifier

![Classifier](assets/AI%20Defect%20Classifier.png)

---

## 📚 Defect Library

![Library](assets/Defect%20Library.png)

---

## Gallery — Crazing

![Crazing](assets/Gallery-Crazing.png)

---

## Gallery — Inclusion

![Inclusion](assets/Gallery-Inclusion.png)

---

## Gallery — Patches

![Patches](assets/Gallery-Patches.png)

---

## Gallery — Pitted

![Pitted](assets/Gallery-Pitted.png)

---

## Gallery — Rollled

![Rolled](assets/Gallery-Rollled.png)
---

## Gallery — Scratches

![Scratches](assets/Gallery-Scratches.png)

---

# 🏗 Project Architecture

```text
                User
                  │
                  ▼
          Flask Web Application
                  │
      ┌───────────┼────────────┐
      ▼           ▼            ▼
 Upload API   Dataset API   Gallery API
      │           │            │
      └───────────┼────────────┘
                  ▼
          PyTorch Classifier
                  │
                  ▼
      Metal Defect Prediction
                  │
                  ▼
        Prediction + Confidence
```

---

# 📂 Project Structure

```text
MetalDefectAI
│
├── assets/
├── backend/
├── data/
├── docs/
├── frontend/
├── model/
├── templates/
├── app.py
├── config.py
├── requirements.txt
└── README.md
```

---

# 🚀 Installation

Clone the repository

```bash
git clone https://github.com/shekharaj0007/MetalDefectAI.git
```

Go into the project

```bash
cd MetalDefectAI
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
python app.py
```

Open your browser

```
http://localhost:8080
```

---

# ⚙️ How It Works

1. Upload a metal surface image.
2. The image is preprocessed.
3. The trained PyTorch model performs inference.
4. The predicted defect class is returned.
5. The web interface displays the prediction along with confidence information.

---

# 📊 Project Highlights

- Industrial computer vision application
- AI-powered defect classification
- Interactive defect gallery
- REST APIs for prediction and dataset exploration
- Flask + PyTorch deployment
- Clean and responsive user interface

---

# 🔮 Future Improvements

- Object detection with defect localization
- Explainable AI (Grad-CAM)
- Real-time camera inspection
- Multi-defect detection
- Cloud deployment
- Production line integration

---

# 👨‍💻 Author

**Raj Shekhar**

B.Tech, IIT Patna

Interested in Artificial Intelligence, Machine Learning, Computer Vision, Data Science, and Software Engineering.

GitHub:
https://github.com/shekharaj0007

⭐ If you found this project useful, consider giving it a star!
