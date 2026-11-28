
import os
import sys
import json
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QComboBox
)

from PySide6.QtCore import Qt, QPoint, QThread, Signal
from PySide6.QtGui import QPixmap


# --------------------------------
# CONFIGURATION
# --------------------------------

# Load API keys from assets/.env
load_dotenv(Path(__file__).parent / "assets" / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")


# Set up cloud API clients
gemini_client = None
anthropic_client = None

if GEMINI_API_KEY and GEMINI_API_KEY != "PASTE_YOUR_GEMINI_API_KEY_HERE":
    try:
        from google import genai
        from google.genai import types

        gemini_client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(timeout=10000)
        )
    except ImportError:
        print("Gemini package is not installed.")

if ANTHROPIC_API_KEY and ANTHROPIC_API_KEY != "PASTE_YOUR_ANTHROPIC_API_KEY_HERE":
    try:
        import anthropic

        anthropic_client = anthropic.Anthropic(
            api_key=ANTHROPIC_API_KEY
        )
    except ImportError:
        print("Anthropic package is not installed.")


# --------------------------------
# AVAILABLE AI MODELS
# --------------------------------

AVAILABLE_MODELS = {}

# Local Qwen model through Ollama
AVAILABLE_MODELS["Qwen 3 8B (Local)"] = ("ollama", "qwen3:8b")

# Gemini models
if gemini_client:
    AVAILABLE_MODELS["Gemini 3.5 Flash Lite (Fastest)"] = (
        "gemini", "gemini-3.5-flash-lite"
    )

    AVAILABLE_MODELS["Gemini 3.6 Flash"] = (
        "gemini", "gemini-3.6-flash"
    )

    AVAILABLE_MODELS["Gemini 3.5 Flash"] = (
        "gemini", "gemini-3.5-flash"
    )

    AVAILABLE_MODELS["Gemini 3.1 Flash Lite"] = (
        "gemini", "gemini-3.1-flash-lite"
    )

    AVAILABLE_MODELS["Gemini 3.7 Flash"] = (
        "gemini", "gemini-3.7-flash"
    )

    AVAILABLE_MODELS["Gemini 3.8 Flash"] = (
        "gemini", "gemini-3.8-flash"
    )


# Claude models
if anthropic_client:
    AVAILABLE_MODELS["Claude Sonnet 4"] = (
        "claude", "claude-sonnet-4-20250514"
    )

    AVAILABLE_MODELS["Claude Haiku 3.5"] = (
        "claude", "claude-haiku-4-20250514"
    )


# --------------------------------
# IGGY PERSONALITY
# --------------------------------

SYSTEM_PROMPT = (
    "You are Iggy, a witty and helpful desktop AI coding companion. "
    "You help users understand programming, debug code, build projects, "
    "and solve technical problems. "
    "Explain things clearly and keep responses concise unless more detail "
    "is requested."
)


# --------------------------------
# BACKGROUND AI WORKER
# --------------------------------

class AIWorker(QThread):
    """Runs AI requests in the background without freezing the UI."""

    finished = Signal(str)

    def __init__(self, message, provider, model_id):
        super().__init__()

        self.message = message
        self.provider = provider
        self.model_id = model_id

    def run(self):
        try:
            print(
                f"[AIWorker] Starting request to "
                f"{self.provider} ({self.model_id})..."
            )

            if self.provider == "gemini":
                reply = self._call_gemini()

            elif self.provider == "claude":
                reply = self._call_claude()

            elif self.provider == "ollama":
                reply = self._call_ollama()

            else:
                reply = "Unknown provider selected."

            print(f"[AIWorker] Response received.")

            self.finished.emit(reply)

        except Exception as e:
            print(f"[AIWorker] Exception: {e}")

            self.finished.emit(
                f"Oops, my brain glitched: {e}"
            )

    # --------------------------------
    # GEMINI
    # --------------------------------

    def _call_gemini(self):

        response = gemini_client.models.generate_content(
            model=self.model_id,
            contents=(
                f"{SYSTEM_PROMPT}\n\n"
                f"User says: {self.message}"
            ),
        )

        return response.text.strip()

    # --------------------------------
    # CLAUDE
    # --------------------------------

    def _call_claude(self):

        response = anthropic_client.messages.create(
            model=self.model_id,
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": self.message
                }
            ],
        )

        return response.content[0].text.strip()

    # --------------------------------
    # LOCAL QWEN THROUGH OLLAMA
    # --------------------------------

    def _call_ollama(self):

        url = "http://localhost:11434/api/chat"

        payload = {
            "model": self.model_id,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": self.message
                }
            ],
            "stream": False
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        with urllib.request.urlopen(
            request,
            timeout=300
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

        return result["message"]["content"].strip()


# --------------------------------
# CHAT WINDOW
# --------------------------------

class ChatWindow(QDialog):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("CodeBuddy - Chat with Iggy")
        self.resize(420, 520)

        # Keep track of the active worker thread
        self.worker = None

        # Create main layout
        layout = QVBoxLayout(self)

        # --------------------------------
        # MODEL SELECTOR
        # --------------------------------

        model_row = QHBoxLayout()

        model_label = QLabel("Model:")

        model_label.setStyleSheet(
            "color: #aaa; font-size: 12px; font-weight: bold;"
        )

        self.model_selector = QComboBox()

        for name in AVAILABLE_MODELS:
            self.model_selector.addItem(name)

        model_row.addWidget(model_label)
        model_row.addWidget(self.model_selector, stretch=1)

        layout.addLayout(model_row)

        # --------------------------------
        # CHAT DISPLAY
        # --------------------------------

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)

        self.chat_display.append(
            "Iggy: Yo. What do you want?"
        )

        # --------------------------------
        # MESSAGE INPUT
        # --------------------------------

        self.message_input = QLineEdit()

        self.message_input.setPlaceholderText(
            "Ask me something about coding..."
        )

        # --------------------------------
        # SEND BUTTON
        # --------------------------------

        self.send_button = QPushButton("Send")

        # Add components to layout
        layout.addWidget(self.chat_display)
        layout.addWidget(self.message_input)
        layout.addWidget(self.send_button)

        # Connect button and Enter key
        self.send_button.clicked.connect(
            self.send_message
        )

        self.message_input.returnPressed.connect(
            self.send_message
        )

        # --------------------------------
        # CHAT WINDOW STYLING
        # --------------------------------

        self.setStyleSheet("""
            QDialog {
                background-color: #20212b;
            }

            QTextEdit {
                background-color: #292b38;
                color: white;
                border: 1px solid #45475a;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }

            QLineEdit {
                background-color: #292b38;
                color: white;
                border: 1px solid #45475a;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }

            QComboBox {
                background-color: #292b38;
                color: white;
                border: 1px solid #45475a;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 12px;
            }

            QComboBox::drop-down {
                border: none;
            }

            QComboBox QAbstractItemView {
                background-color: #292b38;
                color: white;
                selection-background-color: #6c63ff;
            }

            QPushButton {
                background-color: #6c63ff;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #827aff;
            }

            QPushButton:disabled {
                background-color: #3d3d5c;
                color: #888;
            }
        """)

    # --------------------------------
    # SEND MESSAGE
    # --------------------------------

    def send_message(self):

        message = self.message_input.text().strip()

        if not message:
            return

        self.chat_display.append(
            f"You: {message}"
        )

        self.message_input.clear()

        # Get selected model
        selected_name = self.model_selector.currentText()

        if selected_name not in AVAILABLE_MODELS:
            self.chat_display.append(
                "Iggy: No AI model is available."
            )
            return

        provider, model_id = AVAILABLE_MODELS[selected_name]

        # Disable input while waiting
        self.send_button.setEnabled(False)
        self.send_button.setText("Thinking...")

        self.message_input.setEnabled(False)
        self.model_selector.setEnabled(False)

        # Start background worker
        self.worker = AIWorker(
            message,
            provider,
            model_id
        )

        self.worker.finished.connect(
            self.on_reply
        )

        self.worker.start()

    # --------------------------------
    # RECEIVE AI RESPONSE
    # --------------------------------

    def on_reply(self, reply):

        model_name = self.model_selector.currentText()

        self.chat_display.append(
            f"Iggy ({model_name}): {reply}"
        )

        # Re-enable input
        self.send_button.setEnabled(True)
        self.send_button.setText("Send")

        self.message_input.setEnabled(True)
        self.model_selector.setEnabled(True)

        self.message_input.setFocus()


# --------------------------------
# FLOATING CHARACTER
# --------------------------------

class CodeBuddy(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.character = QLabel(self)

        image_path = (
            Path(__file__).parent / "assets" / "iggy.png"
        )

        pixmap = QPixmap(str(image_path))

        if pixmap.isNull():

            self.character.setText(
                "Iggy image not found!"
            )

            self.resize(250, 100)
            self.character.resize(250, 100)

        else:

            pixmap = pixmap.scaled(
                250,
                250,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

            self.character.setPixmap(pixmap)

            self.character.resize(
                pixmap.size()
            )

            self.resize(
                pixmap.size()
            )

        self.drag_position = QPoint()

        # Create chat window
        self.chat_window = ChatWindow()

    # --------------------------------
    # HANDLE MOUSE CLICKS
    # --------------------------------

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.RightButton:

            self.chat_window.show()
            self.chat_window.raise_()
            self.chat_window.activateWindow()

        elif event.button() == Qt.MouseButton.LeftButton:

            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

    # --------------------------------
    # HANDLE DRAGGING
    # --------------------------------

    def mouseMoveEvent(self, event):

        if event.buttons() & Qt.MouseButton.LeftButton:

            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )


# --------------------------------
# START APPLICATION
# --------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    buddy = CodeBuddy()
    buddy.show()

    sys.exit(app.exec())
