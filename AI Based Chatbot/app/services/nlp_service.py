"""
ConversaAI - NLP Service
========================
Provides text normalization, intent classification, topic extraction,
and context analysis for incoming user messages.
Designed with a modular architecture so advanced transformer models
can be easily plugged in.
"""

import re
from typing import Dict, List, Any


class NLPService:
    """
    Modular Natural Language Processing service for ConversaAI.
    """

    # Pre-compiled regex patterns for intent detection
    GREETING_PATTERNS = [
        r"^(hi|hello|hey|greetings|howdy|sup|good\s+(morning|afternoon|evening|day)|hola|yo)\b",
        r"^what'?s\s+up\b",
        r"^nice\s+to\s+meet\s+you\b",
    ]

    FAREWELL_PATTERNS = [
        r"^(bye|goodbye|see\s+ya|farewell|cya|talk\s+to\s+you\s+later|have\s+a\s+good\s+one|night)\b",
        r"^thanks?(,\s*bye|\s+and\s+goodbye)?\b",
    ]

    CODING_PATTERNS = [
        r"\b(write|create|code|implement|generate|debug|fix|refactor|optimize|build)\b.*\b(function|script|class|api|component|endpoint|algorithm|program|app|code|snippet|module|decorator|hook)\b",
        r"\b(python|javascript|typescript|html|css|sql|rust|go|c\+\+|java|bash|regex)\s+(code|script|example|syntax|implementation)\b",
        r"\b(syntax\s+error|typeerror|valueerror|indexerror|exception|stack\s*trace|traceback|debugging|bug|segfault)\b",
        r"```|\bdef\s+\w+\b|\bclass\s+\w+\b|\bfunction\s+\w+\b|\bconst\s+\w+\s*=|\bimport\s+\w+\b",
    ]

    TECHNICAL_PATTERNS = [
        r"\b(how\s+does|how\s+to|what\s+is|explain|difference\s+between|architecture|mechanism|under\s+the\s+hood|internal|performance|scaling|benchmark|concurrency|multithreading|async|latency)\b",
        r"\b(rag|llm|embeddings|vector\s*db|tokenization|transformer|neural\s+network|deep\s+learning|fine-tuning|spark|kafka|docker|kubernetes|aws|microservice|rest\s*api|graphql|indexing|sharding|partitioning)\b",
    ]

    QUESTION_PATTERNS = [
        r"^(what|why|how|when|where|who|which|can\s+you|could\s+you|is\s+it|does|do|will|should)\b",
        r"\?$",
    ]

    # Topic vocabulary with aliases and pattern matchers
    TOPIC_DICTIONARY: Dict[str, List[str]] = {
        "Python": [r"\bpython\b", r"\bpy\b", r"\bpip\b", r"\bpytest\b", r"\bvirtualenv\b", r"\bpydantic\b"],
        "Flask": [r"\bflask\b", r"\bflask-cors\b", r"\bwerkzeug\b", r"\bjinja\b", r"\bgunicorn\b"],
        "NLP": [r"\bnlp\b", r"\bnatural\s+language\s+processing\b", r"\btokenization\b", r"\blemmatization\b", r"\bpos\s+tagging\b", r"\bnamed\s+entity\b", r"\bspacy\b", r"\bnltk\b"],
        "Machine Learning": [r"\bmachine\s+learning\b", r"\bml\b", r"\bscikit-learn\b", r"\btensorflow\b", r"\bpytorch\b", r"\bdeep\s+learning\b", r"\bneural\s+network\b", r"\bmodel\s+training\b"],
        "Data Engineering": [r"\bdata\s+engineering\b", r"\bspark\b", r"\bpyspark\b", r"\bpartitioning\b", r"\bkafka\b", r"\betl\b", r"\bdata\s+pipeline\b", r"\bparquet\b", r"\bairflow\b", r"\bdatabricks\b"],
        "LLM": [r"\bllm\b", r"\blarge\s+language\s+model\b", r"\bprompt\s+engineering\b", r"\bcontext\s+window\b", r"\bhallucination\b", r"\bfine-tuning\b", r"\bparameters\b", r"\battention\s+mechanism\b"],
        "RAG": [r"\brag\b", r"\bretrieval\s+augmented\s+generation\b", r"\bvector\s+database\b", r"\bvector\s+store\b", r"\bchromadb\b", r"\bpinecone\b", r"\bfaiss\b", r"\bembedding(s)?\b"],
        "Gemini": [r"\bgemini\b", r"\bgoogle-genai\b", r"\bgoogle\s+ai\b", r"\bimagen\b", r"\bvertex\s+ai\b"],
        "SQL": [r"\bsql\b", r"\bpostgresql\b", r"\bmysql\b", r"\bsqlite\b", r"\bdatabase\s+query\b", r"\bjoin\b", r"\bindexing\b", r"\bforeign\s+key\b", r"\borm\b", r"\bsqlalchemy\b"],
        "AWS": [r"\baws\b", r"\bs3\b", r"\bec2\b", r"\blambda\b", r"\bdynamodb\b", r"\bcloudformation\b", r"\biam\b", r"\bamazon\s+web\s+services\b"],
        "Docker": [r"\bdocker\b", r"\bdockerfile\b", r"\bdocker-compose\b", r"\bcontainer(s)?\b", r"\bkubernetes\b", r"\bk8s\b"],
        "JavaScript": [r"\bjavascript\b", r"\bjs\b", r"\btypescript\b", r"\bts\b", r"\bnode(\.js)?\b", r"\bvanilla\s+js\b", r"\bes6\b", r"\bdom\b"],
        "API": [r"\bapi\b", r"\brest(ful)?\b", r"\bendpoint(s)?\b", r"\bgraphql\b", r"\bhttp(s)?\b", r"\bjson\b", r"\bwebhooks?\b"],
        "Security": [r"\bsecurity\b", r"\bauth\b", r"\boauth\b", r"\bjwt\b", r"\bencryption\b", r"\bhashing\b", r"\bxss\b", r"\bcsrf\b", r"\bsanitization\b"],
        "Algorithms": [r"\balgorithm(s)?\b", r"\bdata\s+structure(s)?\b", r"\bbig\s*o\b", r"\bbinary\s+tree\b", r"\bdynamic\s+programming\b", r"\brecursion\b", r"\bsorting\b"],
        "Git": [r"\bgit\b", r"\bgithub\b", r"\bcommit\b", r"\bbranch\b", r"\bmerge\b", r"\bpull\s+request\b"],
    }

    def __init__(self):
        # Precompile topic patterns for high throughput
        self._compiled_topics = {
            topic: [re.compile(pat, re.IGNORECASE) for pat in patterns]
            for topic, patterns in self.TOPIC_DICTIONARY.items()
        }

    def normalize_text(self, text: str) -> str:
        """
        Cleans and normalizes incoming user text:
        - Strips leading/trailing whitespace
        - Collapses repeated space characters
        - Removes non-printable control characters (except tabs and newlines)
        """
        if not text:
            return ""
        
        # Remove ASCII control characters except \t and \n
        cleaned = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", text)
        # Collapse excessive blank lines
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        # Trim whitespace
        return cleaned.strip()

    def detect_intent(self, text: str) -> Dict[str, Any]:
        """
        Classifies user text into one of the core intent categories:
        - greeting
        - farewell
        - coding_question
        - technical_question
        - question
        - general_information
        - unknown
        """
        clean = text.strip()
        lower = clean.lower()

        if not clean:
            return {"intent": "unknown", "confidence": 0.0}

        # 1. Check Greetings
        for pattern in self.GREETING_PATTERNS:
            if re.search(pattern, lower):
                return {"intent": "greeting", "confidence": 0.95}

        # 2. Check Farewell
        for pattern in self.FAREWELL_PATTERNS:
            if re.search(pattern, lower):
                return {"intent": "farewell", "confidence": 0.95}

        # 3. Check Coding Question (code snippets, write function, fix bug)
        for pattern in self.CODING_PATTERNS:
            if re.search(pattern, lower):
                return {"intent": "coding_question", "confidence": 0.92}

        # 4. Check Technical Question (deep concepts, architecture, performance)
        for pattern in self.TECHNICAL_PATTERNS:
            if re.search(pattern, lower):
                return {"intent": "technical_question", "confidence": 0.88}

        # 5. Check General Question (starts with what/why/how/is, or ends with ?)
        for pattern in self.QUESTION_PATTERNS:
            if re.search(pattern, lower):
                return {"intent": "question", "confidence": 0.80}

        # 6. Fallbacks
        if len(clean.split()) > 3:
            return {"intent": "general_information", "confidence": 0.65}

        return {"intent": "unknown", "confidence": 0.50}

    def extract_topics(self, text: str, max_topics: int = 5) -> List[str]:
        """
        Extracts relevant technical and architectural topics mentioned in the text.
        """
        matched_topics = []
        lower = text.lower()

        for topic, regex_list in self._compiled_topics.items():
            for regex in regex_list:
                if regex.search(lower):
                    matched_topics.append(topic)
                    break  # Matched this topic, move to next
        
        # If no specific topics matched, assign a general topic based on length and query
        if not matched_topics:
            if any(w in lower for w in ["code", "script", "program", "syntax", "error"]):
                matched_topics.append("Programming")
            elif any(w in lower for w in ["ai", "assistant", "model", "intelligence"]):
                matched_topics.append("AI")
            else:
                matched_topics.append("General")

        return matched_topics[:max_topics]

    def process(self, text: str) -> Dict[str, Any]:
        """
        Unified NLP processing pipeline executing:
        1. Text Normalization
        2. Intent Detection
        3. Topic Extraction
        4. Statistical Analysis
        """
        normalized = self.normalize_text(text)
        intent_info = self.detect_intent(normalized)
        topics = self.extract_topics(normalized)

        words = normalized.split()
        word_count = len(words)
        char_count = len(normalized)

        return {
            "normalized_text": normalized,
            "intent": intent_info["intent"],
            "confidence": intent_info["confidence"],
            "topics": topics,
            "word_count": word_count,
            "char_count": char_count,
            "is_code_related": intent_info["intent"] == "coding_question" or "Python" in topics or "JavaScript" in topics,
        }


# Singleton instance for direct import
nlp_service = NLPService()
