# CodeBuddy 🤖✨

**CodeBuddy** is an interactive, draggable desktop AI companion ("Iggy") built with Python, PySide6 (Qt), and multi-provider LLMs (Google Gemini & Anthropic Claude).

---

## 🌟 Features

- **Floating Desktop Companion:** Transparent, frameless desktop mascot you can drag anywhere on your screen.
- **Interactive Chat Interface:** Right-click Iggy to open the conversation window.
- **Multi-Model Selector:** Switch between Gemini Flash, Flash Lite, or Claude on the fly.
- **Asynchronous & Non-Blocking:** UI stays responsive with background worker threads while the AI generates responses.
- **Built-in Resilience:** Automatic retry logic and custom timeouts to handle transient server hiccups.

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+ installed.

### 2. Clone the Repository
```bash
git clone https://github.com/<your-username>/CodeBuddy.git
cd CodeBuddy
```

### 3. Create & Activate Virtual Environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```powershell
python -m pip install -r requirements.txt
```

### 5. Configure API Keys
Copy the example environment file and add your key:
```powershell
copy assets\.env.example assets\.env
```
Open `assets/.env` and paste your free key from [Google AI Studio](https://aistudio.google.com/app/apikey):
```env
GEMINI_API_KEY=your_actual_key_here
```

### 6. Run the App
```powershell
python main.py
```

---

## 🎮 Controls

| Action | Control |
|---|---|
| **Move Mascot** | Left-click & drag Iggy |
| **Open Chat** | Right-click on Iggy |
| **Send Message** | Type in chat box & press `Enter` or click `Send` |
| **Switch AI Model** | Use the dropdown at the top of the chat dialog |

---

## 📄 License
MIT License
