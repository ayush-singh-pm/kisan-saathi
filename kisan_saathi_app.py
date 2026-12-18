"""
Kisan Saathi: a Hindi, voice-first AI assistant for small farmers.
The farmer asks a question by voice -> the app fetches REAL weather and mandi price data ->
Gemini writes a short Hindi answer with one clear action, using only that data (grounding).
Built by Ayush Singh as an AI PM portfolio project. See docs/04-PRD.md for the full spec.
"""

import datetime as dt
import json
import os
import re
import time

import requests
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "gemini-3.5-flash"
DEFAULT_FALLBACK_MODEL = "gemini-3.5-flash-lite"
RETRY_WAITS = [2, 5]

# Kisan Call Centre: official toll-free number (mkisan.gov.in), 6 AM - 10 PM, all days.
KCC_NUMBER = "1800-180-1551"

# District -> (English name, latitude, longitude, names used in mandi data)
DISTRICTS = {
    "प्रयागराज": ("Prayagraj", 25.4358, 81.8463, ["Prayagraj", "Allahabad"]),
    "कौशाम्बी": ("Kaushambi", 25.5310, 81.3770, ["Kaushambi"]),
    "प्रतापगढ़": ("Pratapgarh", 25.8970, 81.9430, ["Pratapgarh"]),
    "फ़तेहपुर": ("Fatehpur", 25.9300, 80.8130, ["Fatehpur"]),
    "मिर्ज़ापुर": ("Mirzapur", 25.1460, 82.5690, ["Mirzapur"]),
    "भदोही": ("Bhadohi", 25.3950, 82.5680, ["Bhadohi", "Sant Ravidas Nagar"]),
}

CROPS = {"गेहूँ": "Wheat", "मटर": "Peas", "धान": "Paddy", "सरसों": "Mustard", "आलू": "Potato"}

QUICK_QUESTIONS = ["आज का मौसम कैसा है?", "क्या कल सिंचाई करूँ?", "गेहूँ का आज का भाव क्या है?", "फसल में रोग लग गया है"]

# Government open data: "Current Daily Price of Various Commodities from Various Markets (Mandi)"
MANDI_API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

st.set_page_config(page_title="किसान साथी", page_icon="🌾", layout="centered")

# Bigger text and buttons for small phones
st.markdown(
    """
    <style>
    html, body, [class*="css"] { font-size: 18px; }
    div.stButton > button { font-size: 19px; padding: 0.7rem 1rem; border-radius: 12px; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Settings and Gemini helpers (same reliability pattern as the Interview Coach)
# ---------------------------------------------------------------------------

def get_setting(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, default)


@st.cache_resource
def get_client(api_key):
    return genai.Client(api_key=api_key)


def is_busy_error(error):
    text = str(error)
    return any(code in text for code in ["503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "500", "INTERNAL", "overloaded"])


def is_model_missing_error(error):
    text = str(error)
    return "404" in text or "NOT_FOUND" in text


def ask_gemini(contents, temperature=0.2):
    client = get_client(get_setting("GEMINI_API_KEY"))
    models = [get_setting("GEMINI_MODEL", DEFAULT_MODEL), get_setting("GEMINI_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL)]
    models = list(dict.fromkeys(m for m in models if m))
    last_error = None
    for model in models:
        for attempt in range(len(RETRY_WAITS) + 1):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(temperature=temperature, response_mime_type="application/json"),
                )
                return json.loads(response.text)
            except Exception as e:
                last_error = e
                if is_model_missing_error(e):
                    break
                if not is_busy_error(e):
                    raise
                if attempt < len(RETRY_WAITS):
                    time.sleep(RETRY_WAITS[attempt])
    raise last_error


# ---------------------------------------------------------------------------
# Real data: weather (Open-Meteo) and mandi prices (data.gov.in / Agmarknet)
# ---------------------------------------------------------------------------

@st.cache_data(ttl=1800, show_spinner=False)
def get_weather(lat, lon):
    """5-day daily forecast. Returns (list_of_days, error_message)."""
    try:
        r = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
                "timezone": "Asia/Kolkata",
                "forecast_days": 5,
            },
            timeout=15,
        )
        r.raise_for_status()
        d = r.json()["daily"]
        days = []
        for i, date in enumerate(d["time"]):
            days.append({
                "date": date,
                "max_temp_c": d["temperature_2m_max"][i],
                "min_temp_c": d["temperature_2m_min"][i],
                "rain_mm": d["precipitation_sum"][i],
                "rain_chance_percent": d["precipitation_probability_max"][i],
                "max_wind_kmh": d["wind_speed_10m_max"][i],
            })
        return days, None
    except Exception as e:
        return None, f"weather unavailable: {e}"


@st.cache_data(ttl=3600, show_spinner=False)
def get_mandi_prices(district_names):
    """Today's mandi prices for the district. Returns (list_of_records, error_message)."""
    api_key = get_setting("DATA_GOV_IN_API_KEY")
    if not api_key:
        return None, "no data.gov.in API key configured"

    last_error = "no records found for this district"
    # The API has used two filter styles; try both, and both old and new district names.
    for name in district_names:
        for state_key, district_key in [("filters[state.keyword]", "filters[district]"), ("filters[state]", "filters[district]")]:
            try:
                r = requests.get(
                    MANDI_API_URL,
                    params={
                        "api-key": api_key,
                        "format": "json",
                        "limit": 300,
                        state_key: "Uttar Pradesh",
                        district_key: name,
                    },
                    timeout=20,
                )
                r.raise_for_status()
                records = r.json().get("records", [])
            except Exception as e:
                last_error = f"price service error: {e}"
                continue
            if records:
                clean = []
                for rec in records:
                    rec = {k.lower(): v for k, v in rec.items()}
                    clean.append({
                        "market": rec.get("market"),
                        "commodity": rec.get("commodity"),
                        "variety": rec.get("variety"),
                        "date": rec.get("arrival_date"),
                        "min_price": rec.get("min_price"),
                        "max_price": rec.get("max_price"),
                        "modal_price": rec.get("modal_price"),
                    })
                return clean, None
    return None, last_error


# ---------------------------------------------------------------------------
# The AI answer (one Gemini call per question, grounded in the data above)
# ---------------------------------------------------------------------------

def build_prompt(district_hi, crops_hi, weather, weather_error, prices, price_error, has_audio):
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
    weather_block = json.dumps(weather, ensure_ascii=False) if weather else f"NOT AVAILABLE ({weather_error})"
    price_block = json.dumps(prices, ensure_ascii=False) if prices else f"NOT AVAILABLE ({price_error})"
    return f"""
You are "Kisan Saathi", a helpful assistant for small farmers in Uttar Pradesh, India.
Today's date: {today}. Farmer's district: {district_hi}. Farmer's crops: {", ".join(crops_hi)}.

{"The farmer's question is in the attached audio, probably in Hindi. First transcribe it exactly in Devanagari." if has_audio else "The farmer's question is given below as text."}

REAL DATA YOU MAY USE (this is the ONLY source of numbers):
Weather forecast for the district, next 5 days (Open-Meteo):
{weather_block}

Today's mandi prices in the district, in rupees per quintal (Agmarknet via data.gov.in):
{price_block}

STRICT RULES:
1. Never invent numbers. Every price, temperature, rain amount or chance you mention must appear in the data above.
   If the data needed is NOT AVAILABLE or the crop/mandi is missing, say clearly that this information is not available right now,
   and suggest checking the Agmarknet or e-NAM portal or asking the mandi samiti. Do not guess.
2. Answer in simple, everyday Hindi (Devanagari script), 3 to 5 short sentences. Avoid English jargon. Write numbers as 0-9 digits.
3. Always give ONE clear action the farmer can take (e.g. "आज सिंचाई न करें, कल बारिश की संभावना है").
4. Forecasts are probabilities: say "संभावना है", never promise that it will rain.
5. Watch for crop risks in the forecast: heavy rain, strong wind, very low night temperature (frost risk, especially for peas and potato
   when the minimum is around 4°C or below), or high heat. Mention a risk only if the data shows it.
6. Crop problems: give only safe, general first steps (check water, look at how much of the field is affected, etc.).
   NEVER name a pesticide or chemical brand, and NEVER give a dose. If the problem could be a disease, pest or anything serious,
   set needs_expert to true and advise contacting the local Krishi Vigyan Kendra (KVK) or the Kisan Call Centre.
7. If the question is not about farming, politely say you can help with weather, mandi prices and crop advice.
8. For prices, mention the mandi name and the date of the price.

Reply ONLY with JSON in this format:
{{
  "transcript": "the farmer's question in Devanagari",
  "question_type": "weather | price | crop_problem | other",
  "answer_hindi": "the full short answer in Hindi",
  "action": "one short sentence in Hindi: what to do",
  "needs_expert": false,
  "sources_used": ["weather" and/or "mandi_prices", or empty]
}}
"""


DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def numbers_in(text):
    text = str(text).translate(DEVANAGARI_DIGITS).replace(",", "")
    return {float(n) for n in re.findall(r"\d+(?:\.\d+)?", text)}


def check_grounding(answer_text, weather, prices):
    """
    Guardrail: every number of 10 or more in the answer must exist in the source data
    (allowing rounding). Returns the list of numbers that could not be found.
    """
    allowed = set()
    for source in (weather or [], prices or []):
        for value in numbers_in(json.dumps(source)):
            allowed.update({value, float(round(value)), round(value, 1)})
    allowed.update(numbers_in(KCC_NUMBER))
    allowed.update(numbers_in(dt.date.today().isoformat()))
    unknown = [n for n in numbers_in(answer_text) if n >= 10 and n not in allowed]
    return unknown


def answer_question(text=None, audio_bytes=None):
    s = st.session_state
    name_en, lat, lon, mandi_names = DISTRICTS[s.district]
    weather, weather_error = get_weather(lat, lon)
    prices, price_error = get_mandi_prices(tuple(mandi_names))

    prompt = build_prompt(s.district, s.crops, weather, weather_error, prices, price_error, audio_bytes is not None)
    contents = [prompt]
    if audio_bytes is not None:
        contents.append(types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"))
    else:
        contents.append(f"Farmer's question: {text}")

    result = ask_gemini(contents)
    result["unknown_numbers"] = check_grounding(result.get("answer_hindi", "") + " " + result.get("action", ""), weather, prices)
    result["weather"] = weather
    result["price_available"] = prices is not None
    result["asked_at"] = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%d %b %Y, %I:%M %p")
    return result


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------

def speak_button(text):
    """'Listen' button that reads the answer aloud with the phone's own Hindi voice."""
    safe_text = json.dumps(text, ensure_ascii=False)
    components.html(
        f"""
        <button id="speak" style="width:100%;padding:14px;font-size:20px;font-weight:bold;border-radius:30px;
                border:2px solid #333;background:#fff;cursor:pointer">▶ सुनें (Listen)</button>
        <p id="msg" style="font-family:sans-serif;font-size:13px;color:#888;text-align:center"></p>
        <script>
        const text = {safe_text};
        document.getElementById("speak").onclick = () => {{
            const synth = window.speechSynthesis;
            if (!synth) {{ document.getElementById("msg").innerText = "इस फ़ोन पर आवाज़ उपलब्ध नहीं है।"; return; }}
            synth.cancel();
            const u = new SpeechSynthesisUtterance(text);
            u.lang = "hi-IN";
            u.rate = 0.9;
            const hindi = synth.getVoices().find(v => v.lang && v.lang.toLowerCase().startsWith("hi"));
            if (hindi) u.voice = hindi;
            synth.speak(u);
        }};
        </script>
        """,
        height=95,
    )


def show_error(error):
    if is_busy_error(error):
        st.error("😅 अभी सेवा व्यस्त है। कृपया एक मिनट बाद फिर से कोशिश करें।")
    else:
        st.error("माफ़ कीजिए, अभी जवाब नहीं मिल पाया। कृपया थोड़ी देर बाद फिर कोशिश करें।")
    with st.expander("Technical details"):
        st.code(str(error))


def footer():
    st.divider()
    st.caption(
        "मौसम डेटा: Open-Meteo (CC BY 4.0) · मंडी भाव: Agmarknet / data.gov.in · "
        "यह ऐप आपकी आवाज़ सेव नहीं करता। जवाब AI से बनाए जाते हैं, ज़रूरी फ़ैसलों से पहले विशेषज्ञ से पुष्टि करें।"
    )


# ---------------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------------

def setup_screen():
    st.title("🌾 किसान साथी")
    st.markdown("### नमस्ते! अपना ज़िला और फसल चुनिए")
    district = st.selectbox("ज़िला", list(DISTRICTS.keys()))
    crops = st.multiselect("आपकी फसलें", list(CROPS.keys()), default=["गेहूँ"])
    if st.button("शुरू करें", type="primary", use_container_width=True):
        if not crops:
            st.warning("कम से कम एक फसल चुनिए।")
            return
        st.session_state.district = district
        st.session_state.crops = crops
        st.session_state.stage = "ask"
        st.rerun()
    st.caption("लॉगिन की ज़रूरत नहीं।")
    footer()


def run_question(text=None, audio_bytes=None):
    with st.spinner("जवाब तैयार हो रहा है..."):
        try:
            st.session_state.result = answer_question(text=text, audio_bytes=audio_bytes)
            ok = True
        except Exception as e:
            show_error(e)
            ok = False
    if ok:
        st.session_state.stage = "answer"
        st.rerun()


def ask_screen():
    s = st.session_state
    st.markdown(f"#### 🌾 किसान साथी · {s.district} · {', '.join(s.crops)}")

    audio = st.audio_input("🎙️ बोलकर पूछिए (Tap and speak)", key=f"audio_{s.ask_count}")
    if audio is not None and st.button("✅ यह सवाल भेजें", type="primary", use_container_width=True):
        run_question(audio_bytes=audio.getvalue())

    st.markdown("**या यह चुनिए:**")
    col1, col2 = st.columns(2)
    for i, q in enumerate(QUICK_QUESTIONS):
        if (col1 if i % 2 == 0 else col2).button(q, use_container_width=True, key=f"quick_{i}"):
            run_question(text=q)

    st.markdown("**या लिखिए:**")
    text = st.text_input("आपका सवाल", key=f"text_{s.ask_count}", label_visibility="collapsed", placeholder="यहाँ लिखें...")
    if st.button("भेजें", use_container_width=True):
        if text.strip():
            run_question(text=text.strip())
        else:
            st.warning("कृपया सवाल लिखें या बोलें।")

    if st.button("⚙️ ज़िला / फसल बदलें"):
        s.stage = "setup"
        st.rerun()
    footer()


def answer_screen():
    s = st.session_state
    r = s.result

    st.caption("आपने पूछा:")
    st.info(r.get("transcript") or "—")

    st.markdown(f"### {r.get('answer_hindi', '')}")

    if r.get("action"):
        st.markdown(
            f"<div style='background:#2f2f2f;color:#fff;padding:16px;border-radius:12px;margin:8px 0'>"
            f"<div style='font-size:14px;color:#ccc'>क्या करें:</div>"
            f"<div style='font-size:22px;font-weight:bold'>{r['action']}</div></div>",
            unsafe_allow_html=True,
        )

    if r.get("unknown_numbers"):
        st.warning("⚠️ इस जवाब के कुछ आँकड़े स्रोत डेटा से मेल नहीं खाते। कृपया भाव/मौसम की पुष्टि मंडी समिति या Agmarknet से करें।")

    if r.get("needs_expert"):
        st.error(
            f"**ज़रूरी:** सही इलाज के लिए अपने नज़दीकी कृषि विज्ञान केंद्र (KVK) से संपर्क करें, "
            f"या किसान कॉल सेंटर पर मुफ़्त कॉल करें: **{KCC_NUMBER}** (सुबह 6 से रात 10 बजे तक)"
        )
        st.caption("हम दवाई का नाम या मात्रा नहीं बताते।")

    speak_button(f"{r.get('answer_hindi', '')} {r.get('action', '')}")

    weather = r.get("weather")
    if weather and r.get("question_type") in ("weather", "crop_problem"):
        with st.expander("अगले 5 दिन का मौसम"):
            for day in weather:
                st.write(
                    f"{day['date']}: {day['min_temp_c']}°–{day['max_temp_c']}°C · "
                    f"बारिश की संभावना {day['rain_chance_percent']}% · {day['rain_mm']} mm"
                )

    sources = {"weather": "Open-Meteo मौसम पूर्वानुमान", "mandi_prices": "Agmarknet मंडी भाव (data.gov.in)"}
    used = [sources[x] for x in r.get("sources_used", []) if x in sources]
    st.caption(f"स्रोत: {', '.join(used) if used else 'सामान्य जानकारी'} · {r.get('asked_at', '')}")

    st.write("")
    col1, col2 = st.columns(2)
    if col1.button("👍 जवाब काम का था", use_container_width=True):
        st.toast("धन्यवाद!")
    if col2.button("👎 काम का नहीं", use_container_width=True):
        st.toast("धन्यवाद, हम इसे बेहतर करेंगे।")

    if st.button("🔁 और पूछें", type="primary", use_container_width=True):
        s.ask_count += 1
        s.stage = "ask"
        st.rerun()
    footer()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

for key, value in {"stage": "setup", "district": None, "crops": [], "result": None, "ask_count": 0}.items():
    if key not in st.session_state:
        st.session_state[key] = value

if not get_setting("GEMINI_API_KEY"):
    st.title("🌾 किसान साथी")
    st.error("No Gemini API key found. Add GEMINI_API_KEY in the app Secrets.")
    st.stop()

{"setup": setup_screen, "ask": ask_screen, "answer": answer_screen}[st.session_state.stage]()
