---
title: Book Recomendation System
emoji: 🐨
colorFrom: indigo
colorTo: gray
sdk: docker
pinned: false
short_description: Book-recomendation-system
---

# 🏛️ GrandLibrary AI — Premium Discovery Engine

**Developed by Ashutosh**

GrandLibrary AI is a high-performance, dark-themed book discovery engine powered by Machine Learning and the Groq Llama-3 API. It transforms a traditional recommendation system into a "Grand Library" experience, featuring real-time library searches, academic research integration, and an AI-powered Librarian.

## ✨ Features

- **Gold-Themed Dashboard:** A sidebar-less, premium UI designed for focus and elegance.
- **Smart Recommendations:** Collaborative filtering using KNN, optimized for minimal data loss.
- **Libris AI Assistant:** Chat with an expert AI librarian about any book (Powered by Groq).
- **ArXiv Research Integration:** Integrated PDF viewer for scientific papers related to your search.
- **Live Discovery:** Dual-source discovery from local archives and Global Library APIs.

## 🚀 Quick Start

### 1. Setup Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Secrets
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_key_here
```

### 3. Run Pipeline (Optional)
If you want to retrain the discovery engine with the latest datasets:
```bash
python main.py
```

### 4. Launch Dashboard
```bash
streamlit run app.py
```

---

## 🛠️ Architecture

- **Frontend:** Streamlit with Custom Dark-Gold Design System
- **Intelligence:** Groq (Llama 3.1 8B), Scikit-Learn (NearestNeighbors)
- **Data Layers:** Google Books API, ArXiv API, Local Pickled Dataframes
- **Security:** Robust secret handling for production deployment

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
*Powered by GrandLibrary Intelligence Core · Data from Library Archives & Meta-Archives*
