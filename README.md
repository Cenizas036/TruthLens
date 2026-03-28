# 🔍 TruthLens — Fake News Detection System

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![NLP](https://img.shields.io/badge/NLP-Misinformation--Detection-red)

> **Fusion: NLP + Network Science + Fact-Checking**

Multi-modal fake news detection using NLP text analysis, source credibility scoring, network propagation analysis, and cross-reference fact-checking. Features a real-time browser extension API.

## ✨ Features

- **Text Analysis** — Linguistic cues, sensationalism scoring, emotional manipulation detection
- **Source Credibility** — Domain reputation, author history, citation analysis
- **Claim Extraction** — Auto-extract verifiable claims from articles
- **Cross-Reference** — Check claims against fact-check databases (ClaimBuster, Google Fact Check)
- **Propagation Analysis** — Track how stories spread across social networks
- **Stance Detection** — Determine if sources agree/disagree with claims
- **Visual Analysis** — Reverse image search, manipulation detection
- **Browser Extension API** — Real-time article credibility scoring

## 🚀 Quick Start

```bash
pip install -r requirements.txt
python -m src.main check "https://example.com/suspicious-article"
python -m src.main analyze --text "Scientists discover that 5G causes..."
python -m src.main serve --port 8002
```

## 📦 Structure

```
TruthLens/
├── src/
│   ├── main.py
│   ├── analysis/
│   │   ├── text_analyzer.py       # Linguistic analysis
│   │   ├── claim_extractor.py     # Verifiable claim extraction
│   │   ├── stance_detector.py     # Agree/disagree classification
│   │   └── sensationalism.py      # Clickbait/sensationalism scoring
│   ├── credibility/
│   │   ├── source_scorer.py       # Domain & author credibility
│   │   └── fact_checker.py        # Cross-reference verification
│   ├── network/
│   │   └── propagation.py         # Social spread analysis
│   └── api/
│       └── server.py
├── requirements.txt
└── LICENSE
```
