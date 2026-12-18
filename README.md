# 🌾 Kisan Saathi

**A Hindi, voice-first AI assistant for small farmers: real local weather, official mandi prices, and safe crop advice, with one clear action every time.**

[![Live Demo](https://img.shields.io/badge/▶%20Try%20the%20Live%20Demo-2E7D32?style=for-the-badge&logo=streamlit&logoColor=white)](https://ayush-kisan-saathi.streamlit.app/)

> An AI PM portfolio project by **Ayush Singh**: from farmer interviews in Prayagraj to a live AI product.

---

## 😣 The problem

> *"Mausam sabse badi pareshani hai."* (Weather is the biggest problem.) Farmer, Prayagraj

Small farmers make daily decisions (irrigate, spray, harvest, sell) that depend on **weather and prices**. In interviews, **2 out of 2 farmers named weather as their biggest problem**, even though they already get weather information. Prices come from **the trader who buys their crop** or the mandi samiti, and crop advice needs a visit or call to an expert. The information is slow, scattered, and rarely tells them **what to do**.

## 💡 The solution

A farmer **speaks a question in Hindi**, such as *"क्या कल सिंचाई करूँ?"* or *"गेहूँ का आज का भाव क्या है?"*, and gets:
1. 🌦️ An answer based on the **real 5-day forecast** for their district
2. 💰 **Official mandi prices** (Agmarknet, via data.gov.in) with the mandi name and date
3. ✅ **One clear action**, e.g. *"आज सिंचाई न करें, कल बारिश की संभावना है"*
4. 🔊 The answer **read aloud** in Hindi (tap again to stop)
5. 🧑‍🌾 For serious crop problems: a clear pointer to the **KVK** or the **Kisan Call Centre (1800-180-1551)**

**👉 [Try it live](https://ayush-kisan-saathi.streamlit.app/)**: no login needed.

---

## 🧭 How I built it: the PM process

| Step | What I did | Document |
|---|---|---|
| 1. Research | Interviewed 2 farmers in the Prayagraj area | [Problem Statement](docs/01-problem-statement.md) |
| 2. Users | 3 personas; chose the small farmer as the MVP user | [User Personas](docs/02-user-personas.md) |
| 3. Prioritization | Mapped 3 daily decisions; prioritised 16 features with MoSCoW and RICE | [Journey & Features](docs/03-user-journey-and-features.md) |
| 4. PRD | User stories, grounding rules, safety guardrails, metrics, risks | [PRD](docs/04-PRD.md) |
| 5. Design | Low-fidelity wireframes built for low-cost phones and listening | [Wireframes](docs/05-wireframes.md) |
| 6. Build | Python + Streamlit + Gemini, with live weather and mandi data | [`kisan_saathi_app.py`](kisan_saathi_app.py) |
| 7. Evaluation | 30-question test set planned | *Coming soon* |
| 8. Field test | Interviewed farmers to try it on their own phones | *Coming soon* |

---

## 🤖 Key AI product decisions

| Decision | Why |
|---|---|
| **Grounding: the AI only uses data the app fetches** | An invented price or forecast could cost a farmer real money |
| **Code-level number check** after every answer | Any number not found in the source data triggers a warning to verify with the mandi samiti |
| **"Data not available" instead of guessing** | Honesty builds trust; tested before the price key was added, and the app refused to guess |
| **No pesticide names or doses** | A wrong recommendation can harm crops; serious cases go to the KVK |
| **"Sambhavna hai", never "barish hogi"** | Forecasts are probabilities; the app never promises certainty |
| **Photo disease diagnosis left out of the MVP** | Impressive in a demo, but too risky without expert-reviewed evaluation |
| **Lighter AI model first** | Short, data-based answers don't need a big model; speed matters for a farmer in the field |
| **Big buttons, quick-tap questions, read-aloud** | Built for low-cost phones, outdoor noise and users who prefer listening |

### Lessons learned while testing
1. **Weather answers failed at first.** The weather service sometimes didn't respond to the app's server, and the failure was being cached. **Fix:** a backup weather source (MET Norway), shorter waits, and failures are no longer cached.
2. **One answer took over 4 minutes.** The AI call had no time limit. **Fix:** a 20-second limit per call, a 40-second overall limit with a clear message, and a lighter, faster model first.
3. **Voice answers couldn't be stopped.** **Fix:** one button that switches between ▶ Listen and ⏹ Stop, and old answers stop automatically on a new screen.
4. **A "Data status" panel** shows which data loaded and how long each step took, which made every bug above quick to diagnose.

---

## 📊 How success will be measured

- ⭐ **North Star:** questions answered with a clear action per week
- **Input metrics:** voice questions understood · farmers asking 2+ questions · 7-day return rate · "answer helped me decide"
- **Guardrails:** **0%** invented numbers · **0%** pesticide or dose recommendations · error rate · answer time

Full details are in the [PRD](docs/04-PRD.md).

---

## 🛠️ Tech stack

| Layer | Tool |
|---|---|
| App & UI | Python, Streamlit |
| AI (speech-to-text, understanding, Hindi answers) | Google Gemini API (free tier) |
| Weather | Open-Meteo (CC BY 4.0), MET Norway as backup |
| Mandi prices | Agmarknet data via data.gov.in |
| Read-aloud | The phone's built-in Hindi voice (Web Speech API) |
| Hosting | Streamlit Community Cloud |

---

## 🔭 What's next

- [ ] Run the 30-question AI evaluation (grounding, safety, Hindi clarity)
- [ ] Field test with the interviewed farmers on their own phones
- [ ] Follow-up interviews: what exactly is the weather problem (rain, hail, frost)?
- [ ] Compare prices across nearby mandis
- [ ] Frost and hail alerts

---

## 👋 About me

I'm **Ayush Singh**, an aspiring **AI Product Manager** from Prayagraj with 4+ years in client servicing, sales and product marketing. I'm open to remote AI PM / APM roles.

📫 [GitHub profile](https://github.com/ayush-singh-pm)

*Weather data by [Open-Meteo](https://open-meteo.com) (CC BY 4.0) and MET Norway. Mandi prices from [Agmarknet](https://agmarknet.gov.in) via [data.gov.in](https://data.gov.in).*
