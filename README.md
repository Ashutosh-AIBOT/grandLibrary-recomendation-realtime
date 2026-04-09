<div align="center">

# 📚 Grand Library AI
### *Premium ML-based Book Discovery Engine*

[![Python](https://img.shields.io/badge/Python-3.10.12-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](https://streamlit.io/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://render.com/)

![Grand Library AI Banner](static/images/banner.png)

</div>

---

## 🔥 Overview
**Grand Library AI** is a state-of-the-art recommendation engine designed to connect readers with their next favorite books. Leveraging collaborative filtering and advanced machine learning models, it provides personalized, high-accuracy recommendations based on an extensive dataset of global literature.

## ✨ Key Features
- **🧠 Collaborative Filtering**: Intelligent recommendations based on user-item interaction patterns.
- **⚡ Real-time Discovery**: Instant search and discovery powered by optimized vector embeddings.
- **💎 Premium UI**: A sleek, golden-themed dashboard built with Streamlit for a cinematic user experience.
- **🚀 Scalable ML Pipeline**: Fully automated data ingestion, transformation, and model training workflow.
- **🌐 ArXiv Integration**: View and explore academic literature directly within the application.

## 🛠️ Technology Stack
- **Core**: Python 3.10.12
- **Frontend**: Streamlit (Premium Custom Theme)
- **Machine Learning**: Scikit-Learn, NumPy, Pandas, SciPy
- **Data Handling**: Dill, PyYAML, Git LFS
- **API**: Groq AI (for intelligent context)
- **Deployment**: Render / Docker

## ⚙️ Installation & Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/Ashutosh-AIBOT/grandLibrary-recomendation-realtime.git
   cd grandLibrary-recomendation-realtime
   ```

2. **Setup Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**
   Create a `.env` file and add your keys:
   ```env
   GROQ_API_KEY=your_api_key_here
   ```

5. **Run the Application**
   ```bash
   streamlit run app.py
   ```

## ☁️ Deployment (Render Blueprint)
This project is pre-configured for **Render**. Simply connect your GitHub repository, and the `render.yaml` blueprint will automatically:
- Set up the Python environment.
- Install all dependencies.
- Scale the service for the Large model weight handling.

## 📁 Project Structure
```text
├── artifacts/           # Trained models and processed datasets
├── books_recommender/   # Source code (Modular Logic)
├── static/              # UI Assets and Images
├── templates/           # HTML/CSS Templates
├── app.py               # Streamlit Dashboard (Main Entry)
└── render.yaml          # Infrastructure as Code
```

---

<div align="center">
Developed with ❤️ by Ashutosh | Grand Library AI © 2026
</div>
