# 04 · PRD: Kisan Saathi 🌾

| | |
|---|---|
| **Product Manager** | Ayush Singh |
| **Status** | Draft v1.0 |
| **Last updated** | 18 Dec 2026 |
| **Related docs** | [Problem Statement](01-problem-statement.md) · [User Personas](02-user-personas.md) · [User Journey & Features](03-user-journey-and-features.md) |

---

## 1. 📌 Overview

**Kisan Saathi** is a Hindi, voice-first AI assistant for small farmers. A farmer speaks a question, such as *"Kal sinchai karun?"* or *"Aaj gehun ka bhaav kya hai?"*, and hears a short, clear answer in Hindi, based on **real local weather data** and **official mandi prices**, that tells them **what to do**.

---

## 2. 😣 Problem

Small farmers say **weather is their biggest problem** (2 out of 2 farmers interviewed). They get weather, prices and crop advice by **asking other people**: the trader, the mandi samiti, the KVK. The information they get is slow, scattered, and rarely turned into a clear action.

> *"Mausam sabse badi pareshani hai."* (farmer interview, Prayagraj area)

---

## 3. 🎯 Goals & Non-Goals

### Goals
1. Help farmers make **better daily decisions** (irrigate, spray, harvest, sell) with local weather advice in Hindi
2. Give farmers **official mandi prices**, so they can check what a trader offers
3. Give **safe, first-level crop advice**, and send serious problems to the KVK

### Non-Goals (v1)
- ❌ Diagnosing crop disease from photos
- ❌ Recommending specific pesticide brands or doses
- ❌ Buying or selling crops through the app
- ❌ WhatsApp alerts, dialects (Bhojpuri, Awadhi), the KVK dashboard
- ❌ Covering all of India (v1 covers Prayagraj and nearby districts)

---

## 4. 👤 Target User

**Primary:** Ramesh, the Small Farmer. About 1 acre, grows wheat and peas, has an Android smartphone, uses WhatsApp and YouTube, searches by voice, prefers Hindi.

---

## 5. 📖 User Stories & Acceptance Criteria

| # | User story | Acceptance criteria |
|---|---|---|
| **US-1** | As a farmer, I want to **set my district and crops once**, so answers are about my area and my fields | User picks a district (from a short list) and crops; the choice is remembered for the session |
| **US-2** | As a farmer, I want to **ask by speaking in Hindi**, so I don't have to type | User taps a big mic button, speaks, and sees what the app heard; typing is available as a backup |
| **US-3** | As a farmer, I want to **hear the answer out loud**, so I don't have to read much | Every answer can be played as Hindi audio |
| **US-4** | As a farmer, I want **weather advice that tells me what to do**, so I don't waste money or lose my crop | The answer uses the real forecast for the next 3–5 days for the chosen district, names the risk (rain, hail, frost, heat), and gives one clear action |
| **US-5** | As a farmer, I want **today's official mandi price**, so I can check the trader's offer | The answer gives min, max and modal price from official data, with the mandi name and date; if no data is found, it says so clearly and **does not guess** |
| **US-6** | As a farmer, I want **simple advice for a crop problem**, so I know what to do next | The answer gives safe general steps and tells the farmer to contact the KVK when the problem sounds serious |
| **US-7** | As a farmer, I want answers in **simple Hindi**, so I understand them | Answers are short (3–5 sentences), use everyday Hindi words, and avoid English jargon |

---

## 6. ⚙️ Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | One-time setup: district + crops | P0 |
| FR-2 | Voice input in Hindi (speech-to-text) | P0 |
| FR-3 | Text input (backup) | P0 |
| FR-4 | Detect the question type: weather, price, crop problem, or other | P0 |
| FR-5 | Fetch the live weather forecast for the district | P0 |
| FR-6 | Fetch today's mandi price for the crop from official data | P0 |
| FR-7 | Generate a short Hindi answer with one clear action | P0 |
| FR-8 | Play the answer as Hindi audio (text-to-speech) | P0 |
| FR-9 | Show data sources and dates under each answer | P0 |
| FR-10 | KVK / helpline suggestion for serious crop problems | P0 |
| FR-11 | Compare prices across nearby mandis | P1 |
| FR-12 | Quick-tap example questions ("Aaj ka mausam", "Gehun ka bhaav") | P1 |

*P0 = must have for launch · P1 = should have*

---

## 7. 🤖 AI Requirements

### 7.1 How it works
1. **Speech-to-text:** the farmer's Hindi voice is converted to text
2. **Understand the question:** the AI decides whether it's about weather, price, a crop problem, or something else
3. **Get real data:** the app fetches the weather forecast or mandi price from trusted sources
4. **Write the answer:** the AI turns that data into a short, simple Hindi answer with one clear action
5. **Text-to-speech:** the answer is read aloud

This is called **grounding**: the AI answers from real data the app gives it, not from its own memory.

### 7.2 Data sources
| Need | Source | Notes |
|---|---|---|
| Weather forecast | **Open-Meteo** API | Free for non-commercial use, no API key, data under CC BY 4.0 (attribution required) |
| Mandi prices | **Agmarknet data via data.gov.in** (Government of India open data) | Daily min, max and modal prices; a free data.gov.in API key is needed. Coverage and update timing to be checked during build |
| Language AI (understanding, answers, speech-to-text) | **Google Gemini** (free tier) | Same setup as the Interview Coach |

### 7.3 AI Behaviour Rules
- **Never invent numbers.** Prices, temperatures and rain chances must come only from the data the app provides. If the data is missing, say *"Abhi yeh jaankari uplabdh nahi hai"* and suggest where to check
- **Always give one clear action** ("Aaj sinchai na karein"), not just data ("70% rain chance")
- **Simple Hindi:** short sentences, everyday words, no English jargon
- **Crop safety:** never recommend specific pesticide brands or doses; for anything serious, tell the farmer to contact the KVK or the agriculture officer
- **Show uncertainty honestly:** forecasts are probabilities; say "sambhavna hai" (it's likely), not "barish hogi" (it will rain)
- **Stay on topic:** for questions outside farming, politely say what the app can help with

### 7.4 Structured Output (JSON)
```json
{
  "question_type": "weather | price | crop_problem | other",
  "answer_hindi": "...",
  "action": "...",
  "needs_expert": false,
  "sources_used": ["Open-Meteo forecast, 18 Dec 2026"]
}
```

---

## 8. 🛡️ Non-Functional Requirements

| Area | Requirement |
|---|---|
| **Speed** | Answer in < 15 s, including voice and data fetching |
| **Cost** | ₹0 to run (free APIs and free hosting) |
| **Simplicity** | Big buttons, very little text, works on a low-cost Android phone browser |
| **Data freshness** | Every weather and price answer shows the date of its data |
| **Privacy** | No login; voice is not stored by the app; no personal data collected |
| **Reliability** | If a data source fails, say so clearly instead of guessing |
| **Attribution** | Credit Open-Meteo and data.gov.in on screen, as their licences require |

---

## 9. 📊 Success Metrics

### ⭐ North Star Metric
**Number of questions answered with a clear action per week.** Each one is a decision a farmer can make with better information.

### Input Metrics
| Metric | Target (beta) |
|---|---|
| Voice questions understood correctly | ≥ 85% |
| Farmers who ask 2+ questions in a session | ≥ 50% |
| Farmers who return within 7 days | ≥ 40% |
| Farmers who say the answer helped them decide | ≥ 70% |

### Guardrail Metrics
| Metric | Limit |
|---|---|
| Answers with a number **not** found in the source data | **0%** (hallucination) |
| Crop answers recommending a specific pesticide or dose | **0%** |
| Failed or error answers | < 5% |

*Targets are early assumptions for a portfolio MVP, to be revised with beta farmers.*

---

## 10. 🧪 AI Evaluation Plan

Test on a fixed set of **30 farmer questions** before launch:
- 10 weather questions (irrigation, spraying, frost, harvest timing)
- 8 price questions (including crops and mandis with **no data**)
- 8 crop problem questions (including some that **need an expert**)
- 4 off-topic or unclear questions

**Pass criteria:**
- **100%** of numbers in answers match the source data (no invented prices or forecasts)
- **100%** of "no data" cases are handled honestly, without guessing
- **100%** of serious crop problems point to the KVK
- **0** specific pesticide or dose recommendations
- **≥ 85%** of answers rated "clear and simple" by a Hindi-speaking reviewer
- **≥ 85%** of Hindi voice questions transcribed correctly (tested with at least 2 real farmers' voices)

---

## 11. ⚠️ Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| **AI invents a price or forecast** | Farmer loses money | Grounding rules; answers show the source and date; eval checks every number |
| **Wrong crop advice** | Crop damage, wasted money | General, safe advice only; no pesticide doses; serious cases go to the KVK |
| **Forecast is wrong** | Farmer acts on bad information | Use "sambhavna" language; show the forecast date; never promise certainty |
| **Hindi speech not understood** (accents, field noise) | Wrong answer | Show what the app heard; quick-tap example questions; typing as backup |
| **Mandi data missing or late** | No price for some crops or mandis | Say so honestly and suggest checking Agmarknet or e-NAM |
| **Low trust in an app** | Farmers don't use it | Show sources; simple language; test with real farmers before launch |
| **Free-tier API limits** | App stops responding | Retry and backup model (as in the Interview Coach); friendly message |

---

## 12. 🚀 Release Plan

| Phase | What | Who |
|---|---|---|
| **1. Build** | MVP with all P0 features, Prayagraj and nearby districts | Me |
| **2. Evaluate** | Run the 30-question evaluation; fix grounding and safety issues | Me |
| **3. Field test** | The 2 interviewed farmers try it on their own phones; watch them use it | 2–5 farmers |
| **4. Launch** | Public demo link, demo video, LinkedIn post | Public |
| **5. Iterate** | Add P1 features based on what farmers say | Me |

---

## 13. ❓ Open Questions

- What exactly is the weather problem: rain, hail, frost, or wrong forecasts? *(follow-up interviews)*
- Do farmers prefer listening to the answer, reading it, or both? *(field test)*
- Is a single official mandi price enough, or do they need nearby comparisons? *(field test)*
- Which helpline number should the app show for crop problems? *(confirm the official Kisan Call Centre number before launch)*
