"""
TruthLens — Fake News Detection System
Core text analysis and credibility scoring engine.
"""

import re
import math
import logging
from dataclasses import dataclass, field
from typing import Optional
from collections import Counter

logger = logging.getLogger("TruthLens.Analyzer")


@dataclass
class CredibilityReport:
    url: str = ""
    title: str = ""
    overall_score: float = 0.0  # 0.0 (fake) to 1.0 (credible)
    verdict: str = ""  # "likely_credible", "uncertain", "likely_fake"
    text_analysis: dict = field(default_factory=dict)
    source_credibility: dict = field(default_factory=dict)
    claims: list = field(default_factory=list)
    flags: list = field(default_factory=list)


class TextAnalyzer:
    """Analyzes text for linguistic indicators of misinformation."""

    SENSATIONAL_WORDS = {
        "shocking", "breaking", "urgent", "exposed", "secret", "revealed",
        "bombshell", "devastating", "incredible", "unbelievable", "terrifying",
        "miracle", "guaranteed", "conspiracy", "cover-up", "banned", "censored",
        "they don't want you to know", "mainstream media", "wake up",
    }

    EMOTIONAL_MANIPULATION = {
        "fear": {"danger", "threat", "crisis", "emergency", "deadly", "lethal", "kill", "die"},
        "outrage": {"outrageous", "disgusting", "shameful", "unacceptable", "corrupt", "scandal"},
        "urgency": {"now", "immediately", "urgent", "breaking", "just in", "developing"},
    }

    HEDGING_WORDS = {"allegedly", "reportedly", "sources say", "according to", "unconfirmed",
                     "some people say", "it is believed", "rumor", "speculation"}

    def analyze(self, text: str, title: str = "") -> dict:
        """Comprehensive linguistic analysis."""
        result = {
            "sensationalism_score": self._sensationalism_score(text, title),
            "emotional_manipulation": self._emotional_analysis(text),
            "hedging_score": self._hedging_score(text),
            "readability": self._readability_score(text),
            "all_caps_ratio": self._caps_ratio(text),
            "exclamation_density": text.count("!") / max(len(text.split()), 1),
            "question_density": text.count("?") / max(len(text.split()), 1),
            "source_citation_count": self._count_citations(text),
            "first_person_ratio": self._first_person_ratio(text),
        }

        # Calculate linguistic credibility score
        score = 1.0
        if result["sensationalism_score"] > 0.5:
            score -= 0.2
        if result["all_caps_ratio"] > 0.1:
            score -= 0.15
        if result["exclamation_density"] > 0.05:
            score -= 0.1
        if result["source_citation_count"] == 0:
            score -= 0.15
        if result["emotional_manipulation"]["total_score"] > 0.3:
            score -= 0.15
        if result["hedging_score"] > 0.3:
            score -= 0.1

        result["linguistic_credibility"] = max(0, min(1.0, score))
        return result

    def _sensationalism_score(self, text: str, title: str = "") -> float:
        """Score clickbait/sensationalism level."""
        combined = f"{title} {text}".lower()
        word_count = len(combined.split())
        matches = sum(1 for word in self.SENSATIONAL_WORDS if word in combined)
        return min(matches / max(word_count / 100, 1), 1.0)

    def _emotional_analysis(self, text: str) -> dict:
        """Analyze emotional manipulation tactics."""
        text_lower = text.lower()
        results = {}
        total = 0

        for emotion, keywords in self.EMOTIONAL_MANIPULATION.items():
            count = sum(1 for kw in keywords if kw in text_lower)
            score = min(count / 5, 1.0)
            results[emotion] = score
            total += score

        results["total_score"] = min(total / len(self.EMOTIONAL_MANIPULATION), 1.0)
        return results

    def _hedging_score(self, text: str) -> float:
        """Detect vague sourcing and hedging language."""
        text_lower = text.lower()
        count = sum(1 for phrase in self.HEDGING_WORDS if phrase in text_lower)
        return min(count / 5, 1.0)

    def _readability_score(self, text: str) -> float:
        """Calculate Flesch reading ease."""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        words = text.split()
        syllables = sum(self._count_syllables(w) for w in words)

        if not sentences or not words:
            return 0.0

        asl = len(words) / len(sentences)
        asw = syllables / len(words)
        score = 206.835 - 1.015 * asl - 84.6 * asw
        return max(0, min(100, score))

    def _count_syllables(self, word: str) -> int:
        """Estimate syllable count."""
        word = word.lower().strip(".,!?;:")
        if len(word) <= 3:
            return 1
        count = len(re.findall(r'[aeiouy]+', word))
        if word.endswith("e"):
            count -= 1
        return max(count, 1)

    def _caps_ratio(self, text: str) -> float:
        """Calculate ratio of ALL CAPS words."""
        words = text.split()
        caps = sum(1 for w in words if w.isupper() and len(w) > 1)
        return caps / max(len(words), 1)

    def _count_citations(self, text: str) -> int:
        """Count source citations."""
        patterns = [
            r'according to [\w\s]+',
            r'[\w\s]+ said',
            r'[\w\s]+ reported',
            r'\([\w\s,]+\d{4}\)',  # Academic citations
            r'https?://\S+',  # URLs
        ]
        return sum(len(re.findall(p, text, re.IGNORECASE)) for p in patterns)

    def _first_person_ratio(self, text: str) -> float:
        """Detect excessive first-person usage (opinion vs. reporting)."""
        words = text.lower().split()
        first_person = {"i", "me", "my", "mine", "we", "us", "our"}
        count = sum(1 for w in words if w in first_person)
        return count / max(len(words), 1)


class ClaimExtractor:
    """Extracts verifiable factual claims from text."""

    CLAIM_PATTERNS = [
        r'(?:studies? show|research (?:shows|indicates|suggests))\s+(.+?)[.]',
        r'(?:according to .+?),?\s+(.+?)[.]',
        r'(\d+%? (?:of |percent ).+?)[.]',
        r'(?:it is|it\'s) (?:a fact|true|proven|known) that\s+(.+?)[.]',
        r'(?:scientists?|experts?|researchers?) (?:found|discovered|confirmed)\s+(.+?)[.]',
    ]

    def extract(self, text: str) -> list[dict]:
        """Extract verifiable claims from text."""
        claims = []
        for pattern in self.CLAIM_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match) > 20:
                    claims.append({
                        "claim": match.strip(),
                        "type": "factual",
                        "verifiable": True,
                    })

        # Deduplicate
        seen = set()
        unique = []
        for claim in claims:
            if claim["claim"] not in seen:
                seen.add(claim["claim"])
                unique.append(claim)

        return unique[:20]


class SourceCredibilityScorer:
    """Scores domain and author credibility."""

    TRUSTED_DOMAINS = {
        "reuters.com": 0.95, "apnews.com": 0.95, "bbc.com": 0.9,
        "nytimes.com": 0.85, "washingtonpost.com": 0.85,
        "nature.com": 0.95, "science.org": 0.95, "pubmed.ncbi.nlm.nih.gov": 0.95,
    }

    LOW_CREDIBILITY_PATTERNS = [
        r'\.info$', r'\.xyz$', r'\.click$', r'\.buzz$',
        r'news\d+', r'truth', r'real.*news', r'patriot',
    ]

    def score_domain(self, url: str) -> dict:
        """Score domain credibility."""
        from urllib.parse import urlparse

        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower().replace("www.", "")
        except Exception:
            return {"domain": url, "score": 0.5, "category": "unknown"}

        # Check trusted list
        if domain in self.TRUSTED_DOMAINS:
            return {"domain": domain, "score": self.TRUSTED_DOMAINS[domain], "category": "trusted"}

        # Check suspicious patterns
        for pattern in self.LOW_CREDIBILITY_PATTERNS:
            if re.search(pattern, domain):
                return {"domain": domain, "score": 0.2, "category": "suspicious"}

        # Default: moderate trust
        score = 0.5
        if domain.endswith((".edu", ".gov", ".org")):
            score = 0.7

        return {"domain": domain, "score": score, "category": "unknown"}
