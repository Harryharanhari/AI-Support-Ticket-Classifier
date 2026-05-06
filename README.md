# 🎯 AI Support Ticket Classifier

> **Production-grade AI-powered support ticket intelligence platform for e-commerce.**
> Built with Python · Streamlit · Groq API · LLaMA 3 · Pydantic

---

## ✨ Features

| Feature | Details |
|---|---|
| **Multi-Input** | Web Form + Raw Email paste |
| **AI Classification** | Issue Category, Team, Priority, Sentiment, Confidence |
| **Groq LLMs** | LLaMA 3 70B, LLaMA 3 8B, Mixtral 8x7B, Gemma 2 9B |
| **Pydantic Validation** | Strict JSON schema enforcement |
| **PII Detection** | Email, phone, card number auto-detection |
| **Legal Threat Detection** | Auto-escalation on legal keywords |
| **Analytics Dashboard** | Charts: category, priority, team, sentiment |
| **JSON Export** | Download per-ticket JSON + bulk CSV |
| **Dark Mode UI** | Fully styled dark theme via `.streamlit/config.toml` |

---

## 🗂️ Project Structure

```
ticket-classifier/
├── app.py                    # Streamlit frontend
├── requirements.txt
├── .env.example
├── sample_data.py            # 8 demo tickets
│
├── services/
│   ├── llm_service.py        # Groq API integration
│   ├── classifier.py         # Classification orchestrator
│   └── validation.py         # Pydantic validation layer
│
├── models/
│   └── response_schema.py    # Pydantic output schema
│
├── prompts/
│   └── system_prompt.txt     # Optimized LLM system prompt
│
├── utils/
│   ├── constants.py          # App-wide constants & enums
│   └── helpers.py            # PII detection, formatting, etc.
│
└── .streamlit/
    └── config.toml           # Dark theme config
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/your-username/ticket-classifier
cd ticket-classifier
pip install -r requirements.txt
```

### 2. Get a Free Groq API Key

1. Go to [https://console.groq.com](https://console.groq.com)
2. Sign up (free)
3. Create an API key

### 3. Set Environment Variable

```bash
cp .env.example .env
# Edit .env and paste your key:
# GROQ_API_KEY=gsk_...
```

### 4. Run

```bash
streamlit run app.py
```

---

## 🤖 Supported Models

| Model | Speed | Context | Use Case |
|---|---|---|---|
| `llama3-70b-8192` | Medium | 8K | **Best accuracy** (recommended) |
| `llama3-8b-8192` | Fast | 8K | High-throughput pipelines |
| `mixtral-8x7b-32768` | Medium | 32K | Long tickets / full email threads |
| `gemma2-9b-it` | Fast | 8K | Lightweight alternative |

---

## 📤 Output JSON Schema

```json
{
  "issue_category": "Payment Issue",
  "assigned_team": "Billing Team",
  "priority": "Critical",
  "sentiment": "Angry",
  "confidence_score": 0.94,
  "summary": "Customer reports three unauthorized charges totalling $847.50.",
  "recommended_action": "Escalate to Fraud Team immediately. Freeze account pending investigation.",
  "ticket_id": "TKT-A1B2C3D4",
  "pii_detected": true,
  "legal_threat": true,
  "classified_at": "May 06, 2026 · 09:35:00",
  "latency_ms": 820,
  "model_used": "llama3-70b-8192"
}
```

---

## ⚙️ Confidence Thresholds

| Score | Decision |
|---|---|
| `≥ 0.85` | ✅ Auto-route to assigned team |
| `0.60 – 0.84` | 👁️ Route but flag for manual review |
| `< 0.60` | 🚨 Hold — require human classification |

---

## ☁️ Deploy on Streamlit Cloud (Free)

1. Push repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo, set `app.py` as entry point
4. Add secret: `GROQ_API_KEY = "gsk_..."`
5. Deploy ✅

---

## 🔮 Future Enhancements

- [ ] Multi-language support (auto-translate + classify)
- [ ] Email auto-response generation
- [ ] RAG knowledge base integration
- [ ] Agentic escalation workflow
- [ ] SLA prediction model
- [ ] Fraud detection scoring
- [ ] Voice-to-ticket conversion

---

## 📄 License

MIT License — free for personal and commercial use.
