"""Core assistant coordinator with multi-turn email confirmation and reminders."""

import re
from dataclasses import dataclass
from typing import Callable, Optional

import intent_engine
import skills


@dataclass
class AssistantReply:
    """Structured response returned to the UI."""
    text: str
    reminder_seconds: Optional[int] = None
    reminder_message: Optional[str] = None
    should_exit: bool = False


class VoiceAssistant:
    """Routes user input through custom commands, NLTK intents, and email state."""

    def __init__(
        self,
        email_sender_fn: Callable[[str, str, str], str] = skills.send_email,
        llm_fn: Callable[[str, Optional[list]], Optional[str]] = skills.ask_gemini,
    ) -> None:
        self.recognizer = intent_engine.IntentRecognizer()
        self.custom_commands = skills.load_custom_commands()
        self.email_sender_fn = email_sender_fn
        self.llm_fn = llm_fn
        self._history: list = []
        # Tracks multi-turn email flow: None | recipient | subject | body | confirm
        self._email_stage: Optional[str] = None
        self._email_draft: dict = {}

    def reload_custom_commands(self) -> None:
        """Reload commands.json from disk."""
        self.custom_commands = skills.load_custom_commands()

    def handle_input(self, user_text: str) -> AssistantReply:
        """Process a user utterance and return an AssistantReply."""
        text = (user_text or "").strip()
        if not text:
            return AssistantReply("Sorry, I didn't catch that. Could you please repeat?")

        # 1. Handle active email drafting / confirmation flow first
        if self._email_stage is not None:
            return self._handle_email_flow(text)

        # 2. Check custom commands from commands.json
        custom_resp = skills.execute_custom_command(text, self.custom_commands)
        if custom_resp is not None:
            return AssistantReply(custom_resp)

        # 3. Predict intent using NLTK
        intent, _score = self.recognizer.predict(text)

        if intent == "greeting":
            return AssistantReply(skills.get_greeting())

        if intent == "exit":
            return AssistantReply("Goodbye! Have a great day.", should_exit=True)

        # 4. For open-ended questions / conversation, use Gemini AI if configured
        if intent not in {"greeting", "time", "date", "weather", "wikipedia", "search_web", "reminder", "send_email", "exit"}:
            ai_answer = self.llm_fn(text, self._history)
            if ai_answer:
                self._history.append({"role": "user", "parts": [{"text": text}]})
                self._history.append({"role": "model", "parts": [{"text": ai_answer}]})
                self._history = self._history[-12:]
                return AssistantReply(ai_answer)

        if intent == "smalltalk_how_are_you":
            return AssistantReply("I'm doing great, thanks for asking! How can I help you today?")

        if intent == "smalltalk_doing":
            return AssistantReply(
                "I'm here and ready to help! You can ask me about the time, weather, Wikipedia, or reminders."
            )

        if intent == "smalltalk_identity":
            return AssistantReply(
                "I'm your Desktop Voice Assistant, built with Python, Flask, and NLTK."
            )

        if intent == "smalltalk_origin":
            return AssistantReply("I live right here on your computer!")

        if intent == "smalltalk_thanks":
            return AssistantReply("You're welcome! Let me know if you need anything else.")

        if intent == "help":
            return AssistantReply(
                "I'm here to help! You can ask me to: check the time or date, get live weather "
                "(e.g. 'Weather in Mumbai'), search Wikipedia ('Who is ...'), search Google "
                "('Search for ...'), set a reminder ('Remind me in 5 minutes to ...'), or send an email."
            )

        if intent == "interview_questions":
            lower_q = text.lower()
            if "python" in lower_q:
                return AssistantReply(
                    "Here are 5 key Python developer interview questions to practice:\n"
                    "1. What is the difference between a list and a tuple, and when do you use each?\n"
                    "2. How do decorators and generators work in Python?\n"
                    "3. Explain the GIL (Global Interpreter Lock) and its impact on multithreading.\n"
                    "4. How does Python manage memory (reference counting and garbage collection)?\n"
                    "5. What is the difference between *args and **kwargs?"
                )
            return AssistantReply(
                "Here are 5 common interview questions to prepare:\n"
                "1. Tell me about yourself and your recent projects.\n"
                "2. What was the toughest bug or technical challenge you solved?\n"
                "3. How do you test and debug your code?\n"
                "4. Explain OOP concepts (encapsulation, inheritance, polymorphism) with an example.\n"
                "5. Why do you want to join this company?"
            )

        if intent == "schedule_help":
            return AssistantReply(
                "I can help you stay on track! To set a timed reminder, say 'Remind me in 10 minutes to "
                "review interview questions', or say 'Search the web for interview preparation tips' to open resources."
            )

        if intent == "time":
            return AssistantReply(skills.get_current_time())

        if intent == "date":
            return AssistantReply(skills.get_current_date())

        if intent == "weather":
            city = intent_engine.extract_city(text) or "Delhi"
            return AssistantReply(skills.get_weather(city))

        if intent == "wikipedia":
            topic = intent_engine.extract_wiki_topic(text)
            return AssistantReply(skills.search_wikipedia(topic))

        if intent == "search_web":
            query = intent_engine.extract_search_query(text)
            return AssistantReply(skills.search_web(query))

        if intent == "reminder":
            parsed = intent_engine.extract_reminder(text)
            if not parsed:
                return AssistantReply(
                    "Please specify the time and message, for example: "
                    "'Remind me in 2 minutes to drink water'."
                )
            seconds, msg = parsed
            return AssistantReply(
                text=f"Okay, I'll remind you to {msg} in {seconds} seconds.",
                reminder_seconds=seconds,
                reminder_message=msg,
            )

        if intent == "send_email":
            return self._start_email_flow(text)

        return AssistantReply(
            "Sorry, I didn't understand that. Could you please repeat or rephrase?"
        )

    def _start_email_flow(self, text: str) -> AssistantReply:
        """Start collecting email details and ask for confirmation before sending."""
        self._email_draft = {}
        email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
        if email_match:
            self._email_draft["recipient"] = email_match.group(0)
            self._email_stage = "subject"
            return AssistantReply(
                f"Got it, recipient is {self._email_draft['recipient']}. "
                "What should the subject be?"
            )
        self._email_stage = "recipient"
        return AssistantReply("Sure! Who should I send the email to? (Please provide an email address.)")

    def _handle_email_flow(self, text: str) -> AssistantReply:
        """Collect recipient, subject, body, and explicit confirmation."""
        lower = text.lower().strip()
        if lower in {"cancel", "stop", "never mind", "abort"}:
            self._reset_email_flow()
            return AssistantReply("Email cancelled.")

        if self._email_stage == "recipient":
            email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
            if not email_match:
                return AssistantReply("That doesn't look like a valid email address. Please try again or say 'cancel'.")
            self._email_draft["recipient"] = email_match.group(0)
            self._email_stage = "subject"
            return AssistantReply("What is the subject of the email?")

        if self._email_stage == "subject":
            self._email_draft["subject"] = text
            self._email_stage = "body"
            return AssistantReply("What message should I put in the email body?")

        if self._email_stage == "body":
            self._email_draft["body"] = text
            self._email_stage = "confirm"
            return AssistantReply(
                f"Please confirm sending this email:\n"
                f"To: {self._email_draft['recipient']}\n"
                f"Subject: {self._email_draft['subject']}\n"
                f"Body: {self._email_draft['body']}\n"
                "Reply 'yes' to send or 'no' to cancel."
            )

        if self._email_stage == "confirm":
            if lower in {"yes", "y", "confirm", "send", "send it", "ok", "sure"}:
                result = self.email_sender_fn(
                    self._email_draft["recipient"],
                    self._email_draft["subject"],
                    self._email_draft["body"],
                )
                self._reset_email_flow()
                return AssistantReply(result)
            if lower in {"no", "n", "cancel", "don't send"}:
                self._reset_email_flow()
                return AssistantReply("Okay, I cancelled the email.")
            return AssistantReply("Please reply 'yes' to send the email or 'no' to cancel.")

        self._reset_email_flow()
        return AssistantReply("Email flow reset. How can I help you?")

    def _reset_email_flow(self) -> None:
        self._email_stage = None
        self._email_draft = {}
