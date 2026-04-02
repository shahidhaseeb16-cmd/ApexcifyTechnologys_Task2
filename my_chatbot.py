import random
from datetime import datetime
from src.matcher import FAQMatcher
import os
import sys

def resource_path(relative_path):
    """ Get absolute path to resource (works for exe) """
    try:
        base_path = sys._MEIPASS   # PyInstaller temp folder
    except Exception:
        base_path = os.path.abspath(".")  # Normal run

    return os.path.join(base_path, relative_path)


class ChatBot:

    # ── INTENTS ─────────────────────────────
    GREETINGS = ['hi', 'hello', 'hey', 'assalam', 'good morning', 'good evening']
    THANKS = ['thanks', 'thank you', 'thx']
    BYE = ['bye', 'goodbye', 'see you', 'exit']
    HELP = ['help', 'what can you do', 'menu']

    # ── RESPONSES ─────────────────────────────
    GREETING_RESP = [
        "Hello! 👋 How can I help you today?",
        "Hi there! 😊 Ask me anything.",
        "Hey! What would you like to know?"
    ]

    THANKS_RESP = [
        "You're welcome! 😊",
        "Glad I could help!",
        "Anytime 👍"
    ]

    BYE_RESP = [
        "Goodbye! 👋",
        "See you later!",
        "Take care 😊"
    ]

    HELP_RESP = (
        "I can help with:\n"
        "• Account (password, profile)\n"
        "• Payment (refund, methods)\n"
        "• Shipping (track order)\n"
        "• Support\n\n"
        "Try asking: 'reset password' or 'track order'"
    )

    def __init__(self, data_path="data/faqs.json"):
        print("🤖 Loading Chatbot...")

        try:
            data_path = resource_path("data/faqs.json")
            self.matcher = FAQMatcher(data_path)
        except Exception as e:
            print("Error:", e)
            self.matcher = None

        self.message_count = 0
        print("✅ Chatbot Ready!")

    # ── INTENT DETECTION ─────────────────────────────
    def _detect_intent(self, text):
        text = text.lower()

        if any(word in text for word in self.GREETINGS):
            return "greeting"

        if any(word in text for word in self.THANKS):
            return "thanks"

        if any(word in text for word in self.BYE):
            return "bye"

        if any(word in text for word in self.HELP):
            return "help"

        return "faq"

    # ── MAIN FUNCTION ─────────────────────────────
    def get_response(self, user_message):

        if not user_message.strip():
            return self._res("Please type something 😊")

        intent = self._detect_intent(user_message)

        # ── CONVERSATION ─────────────────────────

        if intent == "greeting":
            return self._res(random.choice(self.GREETING_RESP))

        if intent == "thanks":
            return self._res(random.choice(self.THANKS_RESP))

        if intent == "bye":
            return self._res(random.choice(self.BYE_RESP))

        if intent == "help":
            return self._res(self.HELP_RESP)

        # ── FAQ MATCHING ─────────────────────────

        if not self.matcher:
            return self._res("⏳ Chatbot still loading...")

        try:
            match = self.matcher.find_best_match(user_message)
        except Exception as e:
            return self._res(f"⚠️ Error: {str(e)}")

        if match["status"] == "success":
            faq = match["matched_faq"]

            return self._res(
                faq["answer"],
                confidence=match["confidence"],
                category=faq.get("category", "")
            )

        # ── SMART FALLBACK ─────────────────────────

        return self._res(
            "🤔 I couldn't understand your question.\n\n"
            "💡 Try asking:\n"
            "• How do I reset password?\n"
            "• How to track my order?\n"
            "• Payment methods\n"
            "• Contact support"
        )

    # ── RESPONSE FORMAT ─────────────────────────
    def _res(self, msg, confidence=0, category=""):
        return {
            "message": msg,
            "confidence": confidence,
            "category": category,
            "suggestions": [],
            "timestamp": datetime.now().strftime("%H:%M")
        }