"""NLTK-based natural language intent recognizer and entity extractor."""

import math
import re
from collections import Counter
from typing import Dict, List, Optional, Tuple

import nltk
from nltk.stem import PorterStemmer
from nltk.tokenize import RegexpTokenizer


def ensure_nltk_data() -> None:
    """Download lightweight NLTK resources only if missing."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
    ]
    for path, pkg in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            try:
                nltk.download(pkg, quiet=True)
            except Exception:
                # Fallback tokenizer and stopwords work even offline
                pass


ensure_nltk_data()

_STEMMER = PorterStemmer()
_REGEX_TOKENIZER = RegexpTokenizer(r"[a-zA-Z0-9]+")

# Fallback English stopwords in case NLTK corpus is unavailable offline
_DEFAULT_STOPWORDS = {
    "a", "an", "the", "is", "am", "was", "were", "be", "been",
    "to", "of", "in", "on", "at", "for", "with", "by", "from", "and",
    "or", "but", "it", "this", "that", "can", "could", "would", "please",
    "me", "my", "i", "ok", "okay", "right", "now", "so", "actually",
}

try:
    from nltk.corpus import stopwords as nltk_stopwords
    _STOPWORDS = (set(nltk_stopwords.words("english")) | {"ok", "okay", "right", "now", "actually"}) - {
        "time", "date", "how", "are", "you"
    }
except Exception:
    _STOPWORDS = _DEFAULT_STOPWORDS


# Training phrases for each supported intent
INTENT_EXAMPLES: Dict[str, List[str]] = {
    "greeting": [
        "hello",
        "hi",
        "hey there",
        "good morning",
        "good afternoon",
        "good evening",
        "hello assistant",
    ],
    "smalltalk_how_are_you": [
        "how are you",
        "how are you doing",
        "how r u",
        "how do you do",
        "how is it going",
    ],
    "smalltalk_doing": [
        "what are you doing",
        "what are u doing",
        "what are you up to",
    ],
    "smalltalk_identity": [
        "who are you",
        "what is your name",
        "introduce yourself",
    ],
    "smalltalk_origin": [
        "where are you from",
        "where do you live",
    ],
    "smalltalk_thanks": [
        "thank you",
        "thanks",
        "thank you very much",
        "many thanks",
    ],
    "help": [
        "help me",
        "i need help",
        "what can you do",
        "how can you assist me",
        "i have issues",
        "i have problems",
    ],
    "interview_questions": [
        "give me interview questions",
        "python developer interview questions",
        "hiring for python developer can you give me questions",
        "ask me practice interview questions",
        "sample questions for python developer",
    ],
    "schedule_help": [
        "arrange schedule",
        "arrangement schedule",
        "plan my schedule",
        "set up a schedule",
        "prepare for my interview",
        "tomorrow is my interview",
        "tomorrow is my",
        "interview preparation",
        "tomorrow is my interview please help me",
    ],
    "time": [
        "what time is it",
        "tell me the current time",
        "could you check the time",
        "current time please",
        "show me the clock",
    ],
    "date": [
        "what is today's date",
        "tell me the date",
        "which day is it today",
        "what day of the week is it",
        "current date please",
    ],
    "weather": [
        "what is the weather like",
        "tell me the weather forecast",
        "how is the weather in delhi",
        "is it raining outside in london",
        "check temperature in mumbai",
        "weather report",
    ],
    "wikipedia": [
        "who is albert einstein",
        "tell me about artificial intelligence",
        "what is photosynthesis",
        "explain quantum mechanics",
        "search wikipedia for python",
        "give me information about mars",
    ],
    "search_web": [
        "search the web for python tutorials",
        "google best laptops 2026",
        "look up restaurants near me online",
        "browse the internet for news",
        "open web search for machine learning",
    ],
    "send_email": [
        "send an email",
        "write a mail to someone",
        "compose an email",
        "email my colleague",
        "send mail using smtp",
    ],
    "reminder": [
        "remind me in 5 minutes to drink water",
        "set a reminder for 10 seconds",
        "alert me after 2 minutes to stretch",
        "create a timed reminder",
        "wake me up in 1 minute",
    ],
    "exit": [
        "goodbye",
        "bye",
        "exit",
        "quit",
        "close the assistant",
        "see you later",
    ],
}


def preprocess(text: str) -> List[str]:
    """Tokenize, lowercase, filter stopwords, and stem words using NLTK."""
    cleaned = text.lower().strip()
    try:
        raw_tokens = nltk.word_tokenize(cleaned)
        tokens = [t for t in raw_tokens if t.isalnum()]
    except Exception:
        tokens = _REGEX_TOKENIZER.tokenize(cleaned)

    filtered = [t for t in tokens if t not in _STOPWORDS]
    if not filtered:
        filtered = tokens
    return [_STEMMER.stem(t) for t in filtered]


def _cosine_similarity(vec_a: Counter, vec_b: Counter) -> float:
    """Compute cosine similarity between two token-frequency vectors."""
    if not vec_a or not vec_b:
        return 0.0
    common = set(vec_a.keys()) & set(vec_b.keys())
    dot = sum(vec_a[k] * vec_b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


class IntentRecognizer:
    """Matches natural-language utterances to intents via NLTK + TF-IDF cosine similarity."""

    def __init__(self, threshold: float = 0.28) -> None:
        self.threshold = threshold
        self._idf: Dict[str, float] = {}
        self._intent_vectors: Dict[str, List[Dict[str, float]]] = {}
        self._build_index()

    def _build_index(self) -> None:
        """Build IDF weights and TF-IDF vectors for all training phrases."""
        all_docs: List[List[str]] = []
        tokenized_intents: Dict[str, List[List[str]]] = {}

        for intent, phrases in INTENT_EXAMPLES.items():
            docs = [preprocess(p) for p in phrases]
            tokenized_intents[intent] = docs
            all_docs.extend(docs)

        total_docs = max(1, len(all_docs))
        doc_freq: Counter = Counter()
        for doc in all_docs:
            doc_freq.update(set(doc))

        self._idf = {
            term: math.log((total_docs + 1) / (freq + 1)) + 1.0
            for term, freq in doc_freq.items()
        }

        for intent, docs in tokenized_intents.items():
            self._intent_vectors[intent] = [self._to_tfidf(doc) for doc in docs]

    def _to_tfidf(self, tokens: List[str]) -> Dict[str, float]:
        counts = Counter(tokens)
        return {
            term: count * self._idf.get(term, 1.0)
            for term, count in counts.items()
        }

    def predict(self, text: str) -> Tuple[str, float]:
        """Return (best_intent, confidence_score). Returns ('unknown', score) if low."""
        if not text or not text.strip():
            return "unknown", 0.0

        query_vec = self._to_tfidf(preprocess(text))
        best_intent = "unknown"
        best_score = 0.0

        for intent, vectors in self._intent_vectors.items():
            for vec in vectors:
                score = _cosine_similarity(query_vec, vec)
                if score > best_score:
                    best_score = score
                    best_intent = intent

        if best_score < self.threshold:
            return "unknown", best_score
        return best_intent, best_score


def extract_city(text: str) -> Optional[str]:
    """Extract city name from a weather query, if present."""
    cleaned = text.strip(" ?!.,")
    match = re.search(
        r"\b(?:in|at|for|of)\s+([a-zA-Z\s]{2,30}?)(?:\s+(?:today|now|please|tomorrow|right now))?$",
        cleaned,
        re.IGNORECASE,
    )
    if match:
        return match.group(1).strip(" ?!.,")
    return None


def extract_search_query(text: str) -> str:
    """Extract web search query from a natural-language request."""
    cleaned = re.sub(
        r"^(?:please\s+)?(?:can you\s+)?(?:search(?:\s+the\s+web|\s+online|\s+google)?|google|look\s+up|browse(?:\s+for)?|find)\s*(?:for|about)?\s*",
        "",
        text.strip(),
        flags=re.IGNORECASE,
    )
    return cleaned.strip(" ?!.") or text.strip()


def extract_wiki_topic(text: str) -> str:
    """Extract Wikipedia topic from a natural-language question."""
    cleaned = re.sub(
        r"^(?:please\s+)?(?:can you\s+)?(?:tell\s+me\s+about|who\s+is|who\s+was|what\s+is|what\s+are|explain|search\s+wikipedia\s+for|wikipedia|give\s+me\s+information\s+about)\s+",
        "",
        text.strip(),
        flags=re.IGNORECASE,
    )
    return cleaned.strip(" ?!.") or text.strip()


def extract_reminder(text: str) -> Optional[Tuple[int, str]]:
    """Parse reminder delay in seconds and reminder message.

    Example: 'remind me in 5 minutes to drink water' -> (300, 'drink water')
    """
    time_match = re.search(
        r"\b(?:in|after|for)\s+(\d+)\s*(seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h)\b",
        text,
        re.IGNORECASE,
    )
    if not time_match:
        return None

    amount = int(time_match.group(1))
    unit = time_match.group(2).lower()
    if unit.startswith("h"):
        seconds = amount * 3600
    elif unit.startswith("m"):
        seconds = amount * 60
    else:
        seconds = amount

    # Extract reminder message after 'to' or 'about', or remaining text
    msg_match = re.search(r"\b(?:to|about|that)\s+(.+)$", text[time_match.end():], re.IGNORECASE)
    if msg_match:
        message = msg_match.group(1).strip(" .!?")
    else:
        before = text[:time_match.start()]
        before = re.sub(r"\b(?:remind\s+me|set\s+a\s+reminder|alert\s+me|create\s+a\s+reminder)\b", "", before, flags=re.IGNORECASE)
        message = before.strip(" .!?") or "your scheduled reminder"

    return seconds, message
