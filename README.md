# 🚀 Autonomous Hiring System: AI-Powered Talent Filtering Pipeline

An end-to-end, locally-executable Applicant Tracking System (ATS) that evaluates technical responses, dynamically generates PDF reports, detects massive multi-candidate cheating rings, and empowers recruiters to semantically chat with their applicant database using a Retrieval-Augmented Generation (RAG) vector engine.

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-00a393.svg?logo=fastapi)
![Machine Learning](https://img.shields.io/badge/HuggingFace-Transformers-yellow)
![Database](https://img.shields.io/badge/ChromaDB-Vector-orange)

## ✨ Core Features & Components

This architecture comprehensively completes all 6 core modules of an Autonomous Recruitment Lifecycle:

1. **Access (Playwright CDP):** Securely bypasses reCAPTCHA logic by bridging to actively authenticated headless browser sessions (`remote-debugging-port=9222`) to programmatically scrape applicant cards dynamically.
2. **Intelligence (Scoring Matrix):** Scores candidates by cross-referencing technical answers heavily against live GitHub REST APIs, securely checking the validity of public repositories while falling back to mock layers during API Rate Limit thresholds.
3. **Engagement (Conversational State-Machine):** Contextually drafts personalized HTML/email threads based on exact developer traits, holding active dialogue states for thousands of applicants in parallel.
4. **Anti-Cheat (Similarity Matrix):** Constructs high-dimensional TF-IDF vectors across the entire candidate pool to identify hidden **Copy-Rings** (e.g. 50+ candidates plagiarizing the exact same text) and flags LLM/ChatGPT heuristic markers.
5. **Self-Learning (Knowledge Base):** Records interactions natively to a persistent SQLite database to log and dynamically cluster analytical trends over recruitment lifecycles.
6. **Integration (RAG & Web App):** Fuses the logic into a breathtaking, dark-mode Glassmorphic **FastAPI Web Application**. Recruiters can upload batched CSV/PDFs, view live analytical processing, and ask a **Semantic RAG AI Chatbot** direct queries against candidate backgrounds offline.

---

## 🛠 Technology Stack

*   **Backend:** Python 3, FastAPI, Uvicorn, Pandas
*   **Vector Database (RAG):** ChromaDB, Langchain, HuggingFace (`sentence-transformers/all-MiniLM-L6-v2`)
*   **Machine Learning / NLP:** Scikit-Learn (TF-IDF & Cosine Similarity)
*   **Rendering:** ReportLab (PDF Synthesis), Vanilla HTML/CSS/JS (Glassmorphism)
*   **Browser Control:** Playwright Sync API

---

## 💻 Installation

To run the full suite offline globally on your machine:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/autonomous-hiring-system.git
   cd autonomous-hiring-system
   ```

2. **Install the dependencies:**
   *(Note: This includes heavy mathematical libraries like PyTorch and HuggingFace bindings to power the offline Vector Engine).*
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright Browsers (Optional Component 1):**
   ```bash
   playwright install chromium
   ```

4. **Synthesize Mass Test Data:**
   ```bash
   # Generates 5,000+ candidates including seeded cheat-rings natively into data/
   python generate_mock_data.py
   ```

---

## 🧪 Usage

### Method A: Interactive Web Console (Recommended)
Boot the primary Async Web Engine to interface with the Graphical Interface and the RAG Chatbot:
```bash
python -m uvicorn app:app --port 8000
```
Open up Chrome/Edge and navigate to `http://127.0.0.1:8000`. Drag and drop any of the `mock_applicants_batch.csv` files generated into the bounding box, and begin interacting with the AI or exporting heavily formatted PDF results!

### Method B: Headless Terminal Pipeline
Run the structural test execution that proves components 1-6 seamlessly passing data structures purely offline:
```bash
python main.py
```

---

## 🔑 Addendum: AI Generative Integration
The current architecture scales the massive **[Retrieval]** component of RAG mathematical logic 100% locally on your machine. To connect the secondary phase (**[Generation]**) so the chat-box physically speaks to you natively, simply drop an OpenAI Key to substitute the final payload! 
Create a `.env` file in root: `OPENAI_API_KEY=sk-...`
