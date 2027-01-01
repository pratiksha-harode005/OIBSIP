"""Automated tests for intent recognition, skills, email confirmation, and UI."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

import intent_engine
import skills
from assistant import VoiceAssistant


class TestIntentRecognition(unittest.TestCase):
    def setUp(self) -> None:
        self.recognizer = intent_engine.IntentRecognizer()

    def test_natural_sentences(self) -> None:
        cases = [
            ("Hey there, how are you doing?", "greeting"),
            ("how are you", "smalltalk_how_are_you"),
            ("hello how r u", "smalltalk_how_are_you"),
            ("what are you doing", "smalltalk_doing"),
            ("where are you from", "smalltalk_origin"),
            ("who are you", "smalltalk_identity"),
            ("ok I have a issues", "help"),
            ("ok I have a lots of problems", "help"),
            ("can you please arrangement schedule", "schedule_help"),
            ("actually tomorrow is my interview and I want to help you so could you please help me", "schedule_help"),
            ("ok tomorrow is my interview I need a", "schedule_help"),
            ("tomorrow is my interview and I need", "schedule_help"),
            ("OK so the company name is the test for mum and his hiring for Python developer so can you give me a questions", "interview_questions"),
            ("Could you please check the current time for me?", "time"),
            ("What day of the week is it today?", "date"),
            ("How is the weather in Mumbai right now?", "weather"),
            ("Can you tell me about Albert Einstein?", "wikipedia"),
            ("Search the web for Python PyQt5 tutorials", "search_web"),
            ("I want to compose an email", "send_email"),
            ("Remind me in 5 minutes to drink water", "reminder"),
        ]
        for sentence, expected in cases:
            intent, score = self.recognizer.predict(sentence)
            self.assertEqual(intent, expected, f"Failed for '{sentence}' (score={score:.2f})")

    def test_unknown_sentence(self) -> None:
        intent, _ = self.recognizer.predict("blorb zizzle quux")
        self.assertEqual(intent, "unknown")

    def test_entity_extractors(self) -> None:
        self.assertEqual(intent_engine.extract_city("What is the weather in Pune today?"), "Pune")
        self.assertEqual(intent_engine.extract_wiki_topic("Who is Nikola Tesla?"), "Nikola Tesla")
        self.assertEqual(intent_engine.extract_search_query("Google PyQt5 dark theme"), "PyQt5 dark theme")
        self.assertEqual(intent_engine.extract_reminder("Remind me in 2 minutes to stretch"), (120, "stretch"))


class TestAssistantAndSkills(unittest.TestCase):
    def test_greeting_time_date(self) -> None:
        bot = VoiceAssistant()
        self.assertIn("Hello!", bot.handle_input("Hello").text)
        self.assertIn("current time is", bot.handle_input("What time is it?").text)
        self.assertIn("Today's date is", bot.handle_input("What is today's date?").text)

    def test_unrecognized_asks_to_repeat(self) -> None:
        bot = VoiceAssistant(llm_fn=lambda _p, _h: None)
        reply = bot.handle_input("zxqvk plm")
        self.assertIn("repeat", reply.text.lower())

    def test_gemini_smart_fallback(self) -> None:
        mock_llm = MagicMock(return_value="Here are tailored Python questions for that company.")
        bot = VoiceAssistant(llm_fn=mock_llm)
        reply = bot.handle_input("Company X is hiring Python developers, give me tailored questions")
        mock_llm.assert_called_once()
        self.assertIn("tailored Python questions", reply.text)

    def test_custom_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cmd_file = Path(tmp) / "commands.json"
            cmd_file.write_text(
                json.dumps({
                    "say hi": {"action": "reply", "target": "", "response": "Custom hi!"}
                }),
                encoding="utf-8",
            )
            cmds = skills.load_custom_commands(cmd_file)
            self.assertEqual(skills.execute_custom_command("please say hi", cmds), "Custom hi!")

    def test_email_confirmation_flow(self) -> None:
        mock_send = MagicMock(return_value="Email sent successfully to test@example.com.")
        bot = VoiceAssistant(email_sender_fn=mock_send)

        r1 = bot.handle_input("send an email to test@example.com")
        self.assertIn("subject", r1.text.lower())

        r2 = bot.handle_input("Project Update")
        self.assertIn("body", r2.text.lower())

        r3 = bot.handle_input("All tasks are complete.")
        self.assertIn("confirm", r3.text.lower())
        mock_send.assert_not_called()

        r4 = bot.handle_input("yes")
        mock_send.assert_called_once_with("test@example.com", "Project Update", "All tasks are complete.")
        self.assertIn("successfully", r4.text.lower())

    def test_email_cancel_flow(self) -> None:
        mock_send = MagicMock()
        bot = VoiceAssistant(email_sender_fn=mock_send)
        bot.handle_input("send an email to test@example.com")
        bot.handle_input("Subject")
        bot.handle_input("Body")
        r = bot.handle_input("no")
        mock_send.assert_not_called()
        self.assertIn("cancelled", r.text.lower())

    def test_reminder_reply(self) -> None:
        bot = VoiceAssistant()
        reply = bot.handle_input("Remind me in 10 seconds to check tea")
        self.assertEqual(reply.reminder_seconds, 10)
        self.assertEqual(reply.reminder_message, "check tea")

    @patch("skills.requests.get")
    def test_weather_mocked(self, mock_get: MagicMock) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "name": "Mumbai",
            "main": {"temp": 30, "feels_like": 33, "humidity": 70},
            "weather": [{"description": "clear sky"}],
        }
        mock_get.return_value = mock_resp

        with patch("skills.config.OPENWEATHER_API_KEY", "dummy_key"):
            out = skills.get_weather("Mumbai")
        self.assertIn("Mumbai", out)
        self.assertIn("30°C", out)

    @patch("skills.wikipedia.summary", return_value="Python is a high-level programming language.")
    def test_wikipedia_mocked(self, _mock_wiki: MagicMock) -> None:
        out = skills.search_wikipedia("Python")
        self.assertIn("programming language", out)

    @patch("skills.webbrowser.open")
    def test_web_search(self, mock_open: MagicMock) -> None:
        out = skills.search_web("PyQt5")
        mock_open.assert_called_once()
        self.assertIn("PyQt5", out)


class TestFlaskApp(unittest.TestCase):
    def setUp(self) -> None:
        from app import create_app

        mock_io = MagicMock()
        mock_io.listen.return_value = (True, "Hello")
        self.mock_io = mock_io
        flask_app = create_app(assistant=VoiceAssistant(), speech_io=mock_io)
        flask_app.config["TESTING"] = True
        self.client = flask_app.test_client()

    def test_index_page_loads(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Desktop Voice Assistant", res.data)
        self.assertIn(b"Speak", res.data)
        self.assertIn(b"Send", res.data)

    def test_chat_endpoint(self) -> None:
        res = self.client.post("/api/chat", json={"message": "What time is it?"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("current time is", data["reply"])

    def test_listen_speak_alert_endpoints(self) -> None:
        r_listen = self.client.post("/api/listen")
        self.assertEqual(r_listen.status_code, 200)
        self.assertEqual(r_listen.get_json(), {"success": True, "text": "Hello"})

        r_speak = self.client.post("/api/speak", json={"text": "Hi there"})
        self.assertEqual(r_speak.status_code, 200)
        self.mock_io.speak.assert_called_with("Hi there")

        r_alert = self.client.post("/api/alert", json={"message": "Drink water"})
        self.assertEqual(r_alert.status_code, 200)
        self.mock_io.play_alert_sound.assert_called_once()


if __name__ == "__main__":
    unittest.main()
