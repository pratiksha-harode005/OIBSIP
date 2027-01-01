"""Speech input (microphone) and output (TTS + audible alert) helpers."""

import queue
import threading
import speech_recognition as sr
import pyttsx3

try:
    import pythoncom
except ImportError:
    pythoncom = None

try:
    import winsound
except ImportError:
    winsound = None


class SpeechIO:
    """Thread-safe wrapper around speech_recognition and a dedicated pyttsx3 TTS thread."""

    def __init__(self) -> None:
        self.recognizer = sr.Recognizer()
        # Allow natural pauses while speaking so sentences aren't cut off mid-thought
        self.recognizer.pause_threshold = 2.0
        self.recognizer.non_speaking_duration = 0.8
        self.recognizer.dynamic_energy_threshold = True

        # Dedicated single thread for pyttsx3 so SAPI5 COM never runs cross-thread
        self._tts_queue: queue.Queue = queue.Queue()
        self._tts_thread = threading.Thread(target=self._tts_loop, daemon=True)
        self._tts_thread.start()

    def _tts_loop(self) -> None:
        """Persistent worker loop that owns the pyttsx3 engine on one thread."""
        if pythoncom is not None:
            try:
                pythoncom.CoInitialize()
            except Exception:
                pass

        engine = None
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 175)
        except Exception:
            engine = None

        while True:
            item = self._tts_queue.get()
            if item is None:
                break
            text, done_event = item
            try:
                if engine is None:
                    engine = pyttsx3.init()
                    engine.setProperty("rate", 175)
                engine.say(text)
                engine.runAndWait()
            except Exception:
                # Reset engine on error so future utterances can recover
                engine = None
            finally:
                done_event.set()

        if pythoncom is not None:
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass

    def listen(self, timeout: int = 10, phrase_time_limit: int = 20) -> tuple[bool, str]:
        """Listen from the default microphone and transcribe using Google Speech API.

        Returns (success, text_or_error_message).
        """
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_time_limit
                )
            text = self.recognizer.recognize_google(audio)
            return True, text
        except sr.WaitTimeoutError:
            return False, "I didn't hear anything. Please try again or type your message."
        except sr.UnknownValueError:
            return False, "Sorry, I didn't understand that. Could you please repeat?"
        except sr.RequestError as exc:
            return False, f"Speech recognition service error: {exc}"
        except OSError as exc:
            return False, f"Microphone not available ({exc}). You can type in the text box below."

    def speak(self, text: str, timeout: float = 15.0) -> None:
        """Speak text aloud using the dedicated TTS thread without ever hanging."""
        if not text:
            return
        done_event = threading.Event()
        self._tts_queue.put((text, done_event))
        done_event.wait(timeout=timeout)

    def play_alert_sound(self) -> None:
        """Play a short audible beep for reminders."""
        if winsound is not None:
            try:
                winsound.Beep(1000, 350)
                winsound.Beep(1200, 350)
                return
            except Exception:
                pass
        self.speak("Reminder alert!")
