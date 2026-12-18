# 03 · User Journey & Feature Prioritization: Kisan Saathi 🌾

Persona in focus: **Ramesh, the Small Farmer** (see [02-user-personas.md](02-user-personas.md))

---

## 🗺️ Part 1: Current journey (how Ramesh decides today)

Three everyday decisions: **irrigate or spray**, **sell the crop**, **deal with a sick crop**.

| Stage | What Ramesh does | What he feels | Pain point |
|---|---|---|---|
| **1. Plans the day's work** | Looks at the sky, checks the weather on his mobile or with the weather department | 😟 Unsure | Forecast is general, not for his village, and doesn't say what to do |
| **2. Decides to irrigate or spray** | Guesses based on the forecast | 🎲 Gambling | If it rains right after, water, fertiliser or spray money is wasted |
| **3. Weather hits** | Unseasonal rain, hail or frost damages the crop | 😞 Helpless | **Weather is his #1 problem**; no early warning that he acts on |
| **4. Wants to sell** | Calls the trader or asks the mandi samiti for the rate | 🤔 Doubtful | The buyer gives the price; hard to check if it's fair |
| **5. Crop looks sick** | Contacts the KVK doctor or the agriculture officer | ⏳ Waiting | Advice takes time; disease may spread |

**Biggest moments of pain:** stages 2 and 3. Weather decisions come with no clear, local advice. This is where Kisan Saathi must win.

---

## ✨ Part 2: Future journey (with Kisan Saathi)

| Stage | What Ramesh does | What he feels |
|---|---|---|
| **1. Sets up once** | Picks his district and his crops (wheat, peas) | 🙂 Easy |
| **2. Asks by voice** | Taps the mic and asks: *"Kal sinchai karun?"* | 😌 Natural, no typing |
| **3. Gets clear advice** | Hears in Hindi: *"Kal barish ki sambhavna hai. Aaj sinchai na karein, paisa bachega."* | 💡 Knows what to do |
| **4. Checks the price** | Asks: *"Aaj gehun ka bhaav kya hai?"* and hears the official mandi rate | 💪 Confident when talking to the trader |
| **5. Asks about a sick crop** | Describes the problem; gets first-level advice and the KVK contact if it's serious | 🤝 Supported |

---

## 💡 Part 3: Feature brainstorm

1. Ask a question by **voice in Hindi**
2. Ask by **typing** (backup)
3. Answer **read aloud** in Hindi
4. **Local weather forecast** for the farmer's district (next 3–5 days)
5. **Weather-based action advice** (irrigate, spray, harvest, protect from frost)
6. **Today's mandi price** for a crop from official government data
7. **Compare prices** across nearby mandis
8. **Crop problem advice** from a spoken description
9. **Crop disease diagnosis from a photo**
10. **"Contact your KVK"** escalation for serious problems
11. **One-time setup**: district and crops
12. **Daily weather alert on WhatsApp**
13. **Frost and hailstorm warnings** sent automatically
14. **Government scheme information**
15. **Local dialects** (Bhojpuri, Awadhi)
16. **Expert dashboard** for KVK staff

---

## 🧮 Part 4: Prioritization with MoSCoW

| Priority | Features | Why |
|---|---|---|
| **Must have** (MVP) | 1, 2, 3, 4, 5, 6, 8, 10, 11 | The core loop: **ask by voice → get a clear spoken answer → know what to do**, for the 3 needs farmers named: weather, price, crop health |
| **Should have** | 7 | Price comparison is valuable, but a single official price already helps |
| **Could have** | 9, 12, 13, 14 | High value, but need more build time, more data, or carry more risk (see below) |
| **Won't have (for now)** | 15, 16 | Dialect support needs specialised speech models; the KVK dashboard is a separate B2B product |

### ⚠️ Why photo diagnosis is *not* in the MVP
It looks impressive in a demo, but **a wrong diagnosis can make a farmer spray the wrong pesticide**, which costs money and can harm the crop. Before building it, we'd need a reliable evaluation with real crop images and expert review. For the MVP, crop advice stays **general and cautious**, and points to the KVK for anything serious.

---

## 📊 Part 5: RICE scoring

**RICE = (Reach × Impact × Confidence) ÷ Effort**
*Reach: out of 10 farmers · Impact: 3 = massive, 2 = high, 1 = medium · Confidence: 100% / 80% / 50% · Effort: person-weeks. Early estimates, to be revised.*

| Feature | Reach | Impact | Confidence | Effort | **RICE** |
|---|---|---|---|---|---|
| Answer read aloud in Hindi | 8 | 2 | 80% | 0.5 | **25.6** |
| Weather-based action advice | 10 | 3 | 80% | 1 | **24.0** |
| Official mandi price | 8 | 2 | 80% | 1 | **12.8** |
| Compare nearby mandis | 6 | 2 | 50% | 1 | **6.0** |
| Photo disease diagnosis | 6 | 3 | 50% | 2 | **4.5** |
| Government schemes | 5 | 1 | 50% | 1 | **2.5** |
| WhatsApp daily alert | 7 | 2 | 50% | 3 | **2.3** |
| KVK expert dashboard | 3 | 2 | 50% | 4 | **0.75** |

**Insight:** Weather advice and spoken answers score highest, matching what farmers told us. WhatsApp alerts are valuable but need a business messaging setup, which makes the effort high, so they come later.

---

## 🚀 MVP scope (final)

> **Ramesh picks his district and crops once → asks a question by voice in Hindi → Kisan Saathi uses real local weather data and official mandi prices → answers in simple Hindi, out loud, with a clear action → for serious crop problems, it tells him to contact the KVK.**

**Out of scope for MVP:** photo diagnosis, WhatsApp alerts, dialects, the KVK dashboard.
