import time, json, base64
from datetime import datetime
from io import BytesIO
import streamlit as st
from google import genai
from google.genai import types
from gtts import gTTS

st.set_page_config(page_title="INDIAN ARMY FIELD LOGISTICS & MAINTENANCE ASSISTANT", page_icon="🇮🇳", layout="wide")

# --- 5-SECOND INDIAN NATIONAL FLAG SPLASH SCREEN WITH LOADING BAR ---
if "splash_done" not in st.session_state:
    splash_box = st.empty()
    with splash_box.container():
        st.markdown("""
        <style>
        @keyframes loadFill {
            0% { width: 0%; }
            100% { width: 100%; }
        }
        @keyframes spinChakra {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        </style>
        <div style="
            height: 82vh; display: flex; flex-direction: column; justify-content: center; align-items: center;
            background: linear-gradient(180deg, #FF671F 0%, #FF671F 31%, #FFFFFF 33%, #FFFFFF 67%, #046A38 69%, #046A38 100%);
            border-radius: 20px; box-shadow: 0 18px 45px rgba(0,0,0,0.18); text-align: center; padding: 24px;
        ">
            <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; margin-top: -10px;">
                <svg style="animation: spinChakra 12s linear infinite;" width="86" height="86" viewBox="0 0 200 200" xmlns="http://w3.org">
                    <circle cx="100" cy="100" r="88" stroke="#06038D" stroke-width="11" fill="none"/>
                    <circle cx="100" cy="100" r="16" fill="#06038D"/>
                    <g stroke="#06038D" stroke-width="4.5">
                        <line x1="100" y1="12" x2="100" y2="188"/>
                        <line x1="12" y1="100" x2="188" y2="100"/>
                        <line x1="38" y1="38" x2="162" y2="162"/>
                        <line x1="162" y1="38" x2="38" y2="162"/>
                        <line x1="66" y1="19" x2="134" y2="181"/>
                        <line x1="134" y1="19" x2="66" y2="181"/>
                        <line x1="19" y1="66" x2="181" y2="134"/>
                        <line x1="181" y1="66" x2="19" y2="134"/>
                    </g>
                </svg>
                <h1 style="font-size: 52px; font-weight: 900; color: #06038D; letter-spacing: 4px; margin: 10px 0 4px 0; line-height: 1.05;">
                    VAJRAOPS AI
                </h1>
                <div style="font-size: 14px; font-weight: 800; color: #06038D; letter-spacing: 1.5px; text-transform: uppercase;">
                    INDIAN ARMY FIELD LOGISTICS & MAINTENANCE ASSISTANT
                </div>
            </div>
            <div style="width: 340px; max-width: 85%; margin-top: 46px;">
                <div style="background: rgba(255,255,255,0.35); border: 2px solid #FFFFFF; border-radius: 999px; height: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.2);">
                    <div style="height: 100%; background: linear-gradient(90deg, #FF671F, #06038D, #FFFFFF); animation: loadFill 2.8s ease-in-out forwards;"></div>
                </div>
                <div style="color: #FFFFFF; font-size: 12px; font-weight: 700; letter-spacing: 1.4px; margin-top: 8px; text-shadow: 0 1px 4px rgba(0,0,0,0.5);">
                    INITIALIZING GEMINI MULTIMODAL STATE ENGINE...
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    time.sleep(3)
    splash_box.empty()
    st.session_state.splash_done = True

UI_TEXT = {
    "English (India)": {"code": "en", "title": "INDIAN ARMY FIELD LOGISTICS & MAINTENANCE ASSISTANT", "sub": "Bidirectional multilingual audio diagnosis, spoken read-back verification, visual inspection, and duty-officer escalation.", "state_lbl": "AGENT STATE MACHINE", "barge_in": "✋ BARGE-IN / INTERRUPT", "console": "🎙️ Bidirectional Voice & Multimodal Console", "mic_lbl": "1. Tap microphone to speak field command", "exp_lbl": "📸 2. Optional: Attach Equipment Photo, Live Camera, or Video", "up_lbl": "Upload damaged part photo or diagnostic video", "cam_lbl": "Or capture live camera snapshot", "quick_lbl": "Quick Field Voice Scenarios (1-Click Test):", "b1": "1️⃣ Fault P0201", "b2": "2️⃣ Confirm Order", "b3": "3️⃣ Escalate P0299", "chat_ph": "Or speak / type a voice command...", "depot_hdr": "📦 Live Army Depot Stock", "req_hdr": "✅ Voice-Confirmed Requisitions", "esc_hdr": "🚨 Duty Officer Escalations", "no_req": "No confirmed orders yet.", "no_esc": "No active escalations.", "ue_hdr": "📊 Unit Economics", "ue_m1": "Downtime Saved / Incident", "ue_m2": "Gemini Voice Session Cost", "reset": "🔄 Reset Demo Session"},
    "हिन्दी (Hindi)": {"code": "hi", "title": "🇮🇳 वज्रऑप्स AI — भारतीय सेना फील्ड वॉयस कोपायलट", "sub": "द्विदिश वॉयस निदान, मौखिक पुष्टि (रीड-बैक), दृश्य निरीक्षण और ड्यूटी ऑफिसर एस्केलेशन।", "state_lbl": "एजेंट स्टेट मशीन", "barge_in": "✋ बीच में रोकें (BARGE-IN)", "console": "🎙️ द्विदिश वॉयस और मल्टीमॉडल कंसोल", "mic_lbl": "1. कमांड बोलने के लिए माइक दबाएं", "exp_lbl": "📸 2. वैकल्पिक: उपकरण की फोटो या वीडियो जोड़ें", "up_lbl": "खराब हिस्से की फोटो या वीडियो अपलोड करें", "cam_lbl": "या लाइव कैमरा फोटो लें", "quick_lbl": "त्वरित फील्ड वॉयस परीक्षण:", "b1": "1️⃣ खराबी P0201", "b2": "2️⃣ ऑर्डर पुष्टि करें", "b3": "3️⃣ एस्केलेट P0299", "chat_ph": "या यहां वॉयस कमांड लिखें...", "depot_hdr": "📦 लाइव आर्मी डिपो स्टॉक", "req_hdr": "✅ वॉयस-पुष्ट स्पेयर पार्ट ऑर्डर", "esc_hdr": "🚨 ड्यूटी ऑफिसर एस्केलेशन", "no_req": "अभी तक कोई ऑर्डर नहीं।", "no_esc": "कोई सक्रिय एस्केलेशन नहीं।", "ue_hdr": "📊 यूनिट इकोनॉमिक्स", "ue_m1": "प्रति खराबी बचत", "ue_m2": "जेमिनी वॉयस सत्र लागत", "reset": "🔄 डेमो रीसेट करें"},
    "தமிழ் (Tamil)": {"code": "ta", "title": "🇮🇳 வஜ்ராஆப்ஸ் AI — இந்திய ராணுவ கள குரல் உதவியாளர்", "sub": "இருவழி குரல் பழுது கண்டறிதல், குரல் உறுதிப்படுத்தல், கேமரா ஆய்வு மற்றும் அதிகாரி மேல்முறையீடு.", "state_lbl": "ஏஜென்ட் நிலை இயந்திரம்", "barge_in": "✋ இடைமறித்து நிறுத்து", "console": "🎙️ இருவழி குரல் மற்றும் கேமரா கன்சோல்", "mic_lbl": "1. கட்டளையைப் பேச மைக்கை அழுத்தவும்", "exp_lbl": "📸 2. விருப்பம்: புகைப்படம் / வீடியோ இணைக்கவும்", "up_lbl": "புகைப்படம் அல்லது வீடியோ பதிவேற்றவும்", "cam_lbl": "அல்லது கேமரா புகைப்படம் எடுக்கவும்", "quick_lbl": "விரைவு குரல் சோதனை:", "b1": "1️⃣ பழுது P0201", "b2": "2️⃣ ஆர்டர் உறுதி செய்", "b3": "3️⃣ மேல்முறையீடு P0299", "chat_ph": "அல்லது கட்டளையை இங்கே தட்டச்சு செய்யவும்...", "depot_hdr": "📦 நேரடி ராணுவ டிப்போ இருப்பு", "req_hdr": "✅ குரல் உறுதிப்படுத்தப்பட்ட ஆர்டர்கள்", "esc_hdr": "🚨 அதிகாரி மேல்முறையீடுகள்", "no_req": "உறுதிப்படுத்தப்பட்ட ஆர்டர்கள் இல்லை.", "no_esc": "செயலில் மேல்முறையீடுகள் இல்லை.", "ue_hdr": "📊 அலகு பொருளாதாரம்", "ue_m1": "சேமிக்கப்பட்ட நேரம் / செலவு", "ue_m2": "ஜெமினி குரல் அமர்வு செலவு", "reset": "🔄 டெமோவை மீட்டமைக்கவும்"},
    "ಕನ್ನಡ (Kannada)": {"code": "kn", "title": "🇮🇳 ವಜ್ರಆಪ್ಸ್ AI — ಭಾರತೀಯ ಸೇನಾ ಫೀಲ್ಡ್ ವಾಯ್ಸ್ ಕೋಪೈಲಟ್", "sub": "ದ್ವಿಮುಖ ಧ್ವನಿ ದೋಷ ಪತ್ತೆ, ಮೌಖಿಕ ದೃಢೀಕರಣ, ದೃಶ್ಯ ಪರಿಶೀಲನೆ ಮತ್ತು ಅಧಿಕಾರಿ ಎಸ್ಕಲೇಶನ್.", "state_lbl": "ಏಜೆಂಟ್ ಸ್ಟೇಟ್ ಮೆಷಿನ್", "barge_in": "✋ ಮಧ್ಯದಲ್ಲಿ ನಿಲ್ಲಿಸಿ", "console": "🎙️ ದ್ವಿಮುಖ ಧ್ವನಿ ಮತ್ತು ಮಲ್ಟಿಮೋಡಲ್ ಕನ್ಸೋಲ್", "mic_lbl": "1. ಆದೇಶವನ್ನು ಮಾತನಾಡಲು ಮೈಕ್ ಒತ್ತಿರಿ", "exp_lbl": "📸 2. ಐಚ್ಛಿಕ: ಫೋಟೋ ಅಥವಾ ವೀಡಿಯೊ ಲಗತ್ತಿಸಿ", "up_lbl": "ಫೋಟೋ ಅಥವಾ ವೀಡಿಯೊ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ", "cam_lbl": "ಅಥವಾ ಕ್ಯಾಮೆರಾ ಫೋಟೋ ತೆಗೆಯಿರಿ", "quick_lbl": "ತ್ವರಿತ ಧ್ವನಿ ಪರೀಕ್ಷೆ:", "b1": "1️⃣ ದೋಷ P0201", "b2": "2️⃣ ಆರ್ಡರ್ ದೃಢೀಕರಿಸಿ", "b3": "3️⃣ ಎಸ್ಕಲೇಟ್ P0299", "chat_ph": "ಅಥವಾ ಧ್ವನಿ ಆದೇಶವನ್ನು ಇಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ...", "depot_hdr": "📦 ಲೈವ್ ಆರ್ಮಿ ಡಿಪೋ ಸ್ಟಾಕ್", "req_hdr": "✅ ಧ್ವನಿ-ದೃಢೀಕೃತ ಆರ್ಡರ್‌ಗಳು", "esc_hdr": "🚨 ಡ್ಯೂಟಿ ಆಫೀಸರ್ ಎಸ್ಕಲೇಶನ್‌ಗಳು", "no_req": "ಯಾವುದೇ ದೃಢೀಕೃತ ಆರ್ಡರ್‌ಗಳಿಲ್ಲ.", "no_esc": "ಯಾವುದೇ ಎಸ್ಕಲೇಶನ್‌ಗಳಿಲ್ಲ.", "ue_hdr": "📊 ಯೂನಿಟ್ ಎಕನಾಮಿಕ್ಸ್", "ue_m1": "ಉಳಿಸಿದ ಸಮಯ / ವೆಚ್ಚ", "ue_m2": "ಜೆಮಿನಿ ಧ್ವನಿ ಸೆಷನ್ ವೆಚ್ಚ", "reset": "🔄 ಡೆಮೊ ಮರುಹೊಂದಿಸಿ"},
    "తెలుగు (Telugu)": {"code": "te", "title": "🇮🇳 వజ్రఆప్స్ AI — భారత సైన్యం ఫీల్డ్ వాయిస్ కోపైలట్", "sub": "ద్విముఖ వాయిస్ లోప నిర్ధారణ, మౌఖిక నిర్ధారణ, కెమెరా తనిఖీ మరియు అధికారి ఎస్కలేషన్.", "state_lbl": "ఏజెంట్ స్టేట్ మెషిన్", "barge_in": "✋ మధ్యలో ఆపండి", "console": "🎙️ ద్విముఖ వాయిస్ & మల్టీమోడల్ కన్సోల్", "mic_lbl": "1. కమాండ్ మాట్లాడటానికి మైక్ నొక్కండి", "exp_lbl": "📸 2. ఐచ్ఛికం: ఫోటో లేదా వీడియో జతచేయండి", "up_lbl": "ఫోటో లేదా వీడియో అప్‌లోడ్ చేయండి", "cam_lbl": "లేదా కెమెరా ఫోటో తీయండి", "quick_lbl": "త్వరిత వాయిస్ పరీక్ష:", "b1": "1️⃣ లోపం P0201", "b2": "2️⃣ ఆర్డర్ నిర్ధారించండి", "b3": "3️⃣ ఎస్కలేట్ P0299", "chat_ph": "లేదా వాయిస్ కమాండ్ ఇక్కడ టైప్ చేయండి...", "depot_hdr": "📦 లైవ్ ఆర్మీ డిపో స్టాక్", "req_hdr": "✅ వాయిస్-నిర్ధారించబడిన ఆర్డర్లు", "esc_hdr": "🚨 డ్యూటీ ఆఫీసర్ ఎస్కలేషన్లు", "no_req": "నిర్ధారించబడిన ఆర్డర్లు లేవు.", "no_esc": "సక్రియ ఎస్కలేషన్లు లేవు.", "ue_hdr": "📊 యూనిట్ ఎకనామిక్స్", "ue_m1": "ఆదా అయిన సమయం / ఖర్చు", "ue_m2": "జెమిని వాయిస్ సెషన్ ఖర్చు", "reset": "🔄 డెమో రీసెట్ చేయండి"}
}

st.markdown("""<style>
[data-testid="stAppViewContainer"], .stApp { background: linear-gradient(180deg, #FFEDD5 0%, #FFFFFF 48%, #DCFCE7 100%) !important; color: #0f172a; }
[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding-top: 2.8rem; max-width: 1380px; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #FFF7ED 0%, #FFFFFF 50%, #F0FDF4 100%) !important; border-right: 2px solid #cbd5e1; }
.hero { background: rgba(255,255,255,0.94); border-top: 5px solid #FF671F; border-bottom: 5px solid #046A38; border-radius: 14px; padding: 16px 22px; box-shadow: 0 6px 20px rgba(0,0,0,0.08); }
.state-card { background: #ffffff; border: 2px solid #06038D; border-radius: 12px; padding: 10px; text-align: center; margin-bottom: 8px; }
div[data-testid="stVerticalBlockBorderWrapper"] { background: rgba(255,255,255,0.92); border-radius: 14px; border: 1px solid #cbd5e1; }
.pill { display: inline-block; padding: 5px 14px; border-radius: 999px; font-weight: 800; font-size: 13px; margin-top: 4px; }
.s-idle { background: #e2e8f0; color: #06038D; }
.s-readback { background: #ffedd5; color: #c2410c; }
.s-confirmed { background: #dcfce7; color: #15803d; }
.s-escalated { background: #fee2e2; color: #b91c1c; }
</style>""", unsafe_allow_html=True)

if "agent_state" not in st.session_state:
    st.session_state.agent_state = "IDLE / LISTENING"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "pending_order" not in st.session_state:
    st.session_state.pending_order = None
if "requisitions" not in st.session_state:
    st.session_state.requisitions = []
if "escalations" not in st.session_state:
    st.session_state.escalations = []

if "inventory" not in st.session_state:
    st.session_state.inventory = {
        "INJ-402 (Fuel Injector - Tata LPTA 715)": {"depot_a": 0, "depot_b": 3, "unit_cost_inr": 14500},
        "ALT-118 (Heavy Duty 24V Alternator)": {"depot_a": 2, "depot_b": 4, "unit_cost_inr": 22000},
        "RAD-905 (Armored Cooling Radiator)": {"depot_a": 1, "depot_b": 1, "unit_cost_inr": 38000},
        "TUR-330 (Turbocharger Assembly)": {"depot_a": 0, "depot_b": 0, "unit_cost_inr": 64000},
    }

MANUAL = """ARMY EME SOP #SOP-IND-882:
- P0201 (Fuel Injector Circuit Malfunction - Tata LPTA 715): White smoke, misfire. Check 24V harness (>2.5 ohms = replace INJ-402). Safety: Depressurize fuel rail first.
- P0562 (System Voltage Low): Battery lamp red, <22.8V. Inspect belt; replace ALT-118.
- P0217 (Engine Overheat): Temp >105C. Cooldown 20 mins; replace RAD-905.
- P0299 (Turbo Underboost): Black smoke, oil leak. Part: TUR-330.
RULE: If stock is 0 at BOTH Depot A and B, escalate immediately to Senior Duty Officer (Brigade EME HQ)."""

def speak_text(text, lang_code="en"):
    try:
        tts = gTTS(text=text, lang=lang_code)
        fp = BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        b64 = base64.b64encode(fp.read()).decode()
        st.markdown(f'<audio autoplay controls src="data:audio/mp3;base64,{b64}"></audio>', unsafe_allow_html=True)
    except Exception:
        pass

def process_turn(user_msg, audio_val, media_file, cam_pic, api_key, selected_lang, lang_code):
    client = genai.Client(api_key=api_key)
    sys_prompt = f"""You are VajraOps AI, a concise radio-style voice agent for Indian Army field mechanics (max 3 sentences).
CRITICAL LANGUAGE RULE: The mechanic selected {selected_lang}. Understand audio/text in {selected_lang} and write spoken_reply 100% in natural {selected_lang} script! Keep part codes (INJ-402, TUR-330) clear.
STATE: {st.session_state.agent_state} | PENDING: {json.dumps(st.session_state.pending_order)}
INVENTORY: {json.dumps(st.session_state.inventory)} | MANUAL: {MANUAL}
RULES:
1. Fault reported: Diagnose from MANUAL. Check INVENTORY. If stock > 0, set next_state="AWAITING_SPOKEN_READBACK", part_key=exact inventory key, ask mechanic in {selected_lang} to confirm order. If stock == 0 at both depots, set next_state="ESCALATED_TO_OFFICER".
2. If STATE=="AWAITING_SPOKEN_READBACK" and user confirms (English or {selected_lang}): set next_state="ORDER_CONFIRMED".
Return ONLY JSON: {{"spoken_reply": "...", "next_state": "...", "part_key": "... or null", "escalation_reason": "... or null"}}"""

    contents = []
    tags = []
    if audio_val is not None:
        contents.append(types.Part.from_bytes(data=audio_val.read(), mime_type="audio/wav"))
        tags.append(f"🎤 Voice ({selected_lang})")
    if media_file is not None:
        contents.append(types.Part.from_bytes(data=media_file.read(), mime_type=media_file.type))
        tags.append(f"📎 {media_file.name}")
    if cam_pic is not None:
        contents.append(types.Part.from_bytes(data=cam_pic.read(), mime_type="image/jpeg"))
        tags.append("📸 Camera")
    if user_msg:
        contents.append(user_msg)
        tags.append(f"🗣️ {user_msg}")
    else:
        contents.append(f"Analyze this {selected_lang} input and respond in {selected_lang} per SOP.")

    st.session_state.chat_history.append({"role": "user", "text": " | ".join(tags)})
    res = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=sys_prompt, response_mime_type="application/json", temperature=0.2)
    )
    data = json.loads(res.text)
    reply = data.get("spoken_reply", "Copy.")
    nxt = data.get("next_state", "IDLE / LISTENING")
    pk = data.get("part_key")

    if nxt == "AWAITING_SPOKEN_READBACK" and pk in st.session_state.inventory:
        st.session_state.pending_order = pk
    elif nxt == "ORDER_CONFIRMED" and st.session_state.pending_order:
        item = st.session_state.pending_order
        inv = st.session_state.inventory[item]
        if inv["depot_a"] > 0:
            inv["depot_a"] -= 1
            src = "Depot A"
        elif inv["depot_b"] > 0:
            inv["depot_b"] -= 1
            src = "Depot B"
        else:
            src = "Reserve"
        st.session_state.requisitions.append({
            "Indent": f"IND-{401 + len(st.session_state.requisitions)}",
            "Part": item,
            "From": src,
            "Status": "DISPATCHED",
            "Time": datetime.now().strftime("%H:%M:%S")
        })
        st.session_state.pending_order = None
    elif nxt == "ESCALATED_TO_OFFICER":
        st.session_state.escalations.append({
            "Ticket": f"ESC-{901 + len(st.session_state.escalations)}",
            "Reason": data.get("escalation_reason") or "Zero Depot Stock",
            "Officer": "Maj. R.K. Sharma (EME HQ)",
            "Time": datetime.now().strftime("%H:%M:%S")
        })

    st.session_state.agent_state = nxt
    st.session_state.chat_history.append({"role": "assistant", "text": reply})
    speak_text(reply, lang_code)

crest_col, lang_col = st.columns([2.2, 1])
with crest_col:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:14px; padding:4px 0;">
        <svg width="54" height="54" viewBox="0 0 120 120" xmlns="http://w3.org">
            <circle cx="60" cy="60" r="56" fill="#06038D" stroke="#FF671F" stroke-width="4"/>
            <line x1="26" y1="94" x2="94" y2="26" stroke="#F59E0B" stroke-width="6" stroke-linecap="round"/>
            <line x1="94" y1="94" x2="26" y2="26" stroke="#F59E0B" stroke-width="6" stroke-linecap="round"/>
            <polygon points="60,20 74,52 60,44 46,52" fill="#FFFFFF"/>
            <circle cx="60" cy="64" r="14" fill="none" stroke="#22C55E" stroke-width="3"/>
            <circle cx="60" cy="64" r="4" fill="#FF671F"/>
        </svg>
        <div>
            <div style="font-size:13px; font-weight:800; color:#FF671F; letter-spacing:1.5px;">SERVICE BEFORE SELF • EME & LOGISTICS</div>
            <div style="font-size:22px; font-weight:900; color:#06038D; letter-spacing:1px;">VAJRAOPS AI COMMAND</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
with lang_col:
    selected_lang = st.selectbox("🌐 Select Language / भाषा / மொழி / ಭಾಷೆ / భాష", list(UI_TEXT.keys()))

T = UI_TEXT[selected_lang]

with st.sidebar:
    st.title("🇮🇳 VajraOps AI")
    st.caption("Google AI Studio • Gemini 3.5 Flash-Lite")
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = st.text_input("Google AI Studio API Key", type="password")
    st.divider()
    st.subheader(T["ue_hdr"])
    st.metric(T["ue_m1"], "₹18,500", "4.5 hrs faster")
    st.metric(T["ue_m2"], "₹1.45", "180x ROI")
    st.divider()
    if st.button(T["reset"], use_container_width=True):
        st.session_state.agent_state = "IDLE / LISTENING"
        st.session_state.chat_history = []
        st.session_state.pending_order = None
        st.rerun()

h1, h2 = st.columns([2.4, 1], gap="medium")
with h1:
    st.markdown(f"""<div class="hero">
        <h2 style="margin:0; font-size:24px; color:#06038D;">{T["title"]}</h2>
        <p style="margin:6px 0 0 0; color:#1e293b;">{T["sub"]}</p>
    </div>""", unsafe_allow_html=True)

with h2:
    st_val = st.session_state.agent_state
    p_cls = "s-readback" if "READBACK" in st_val else "s-confirmed" if "CONFIRMED" in st_val else "s-escalated" if "ESCALATED" in st_val else "s-idle"
    st.markdown(f"""<div class="state-card">
        <div style="font-size:11px; color:#06038D; font-weight:800;">{T["state_lbl"]}</div>
        <div class="pill {p_cls}">{st_val}</div>
    </div>""", unsafe_allow_html=True)
    if st.button(T["barge_in"], type="primary", use_container_width=True):
        st.session_state.agent_state = "INTERRUPTED -> LISTENING"
        st.session_state.pending_order = None
        st.session_state.chat_history.append({"role": "system", "text": "⚡ [BARGE-IN] Agent interrupted mid-speech. Listening for new command."})
        st.rerun()

st.write("")
col_left, col_right = st.columns([1.25, 1], gap="large")

with col_left:
    with st.container(border=True):
        st.subheader(T["console"])
        audio_val = st.audio_input(T["mic_lbl"])
        with st.expander(T["exp_lbl"]):
            media_file = st.file_uploader(T["up_lbl"], type=["png", "jpg", "jpeg", "mp4", "mov"])
            cam_pic = st.camera_input(T["cam_lbl"])
        st.caption(T["quick_lbl"])
        b1, b2, b3 = st.columns(3)
        preset = None
        if b1.button(T["b1"], use_container_width=True):
            preset = "Engine misfiring with white smoke, fault code P0201 on Tata LPTA. Check manual and stock."
        if b2.button(T["b2"], use_container_width=True):
            preset = "Confirm order. Proceed with requisition."
        if b3.button(T["b3"], use_container_width=True):
            preset = "Turbocharger leaking oil, fault code P0299. Check stock for TUR-330."

        typed = st.chat_input(T["chat_ph"])
        user_msg = preset or typed

        if (audio_val is not None or user_msg or media_file is not None or cam_pic is not None) and api_key:
            with st.spinner("Gemini Live State Machine..."):
                try:
                    process_turn(user_msg, audio_val, media_file, cam_pic, api_key, selected_lang, T["code"])
                except Exception as e:
                    st.error(f"Error: {e}")
        elif (audio_val is not None or user_msg or media_file is not None or cam_pic is not None) and not api_key:
            st.warning("Paste your Google AI Studio API Key in the left sidebar first.")

        for m in st.session_state.chat_history:
            if m["role"] == "user":
                st.info(m["text"])
            elif m["role"] == "system":
                st.warning(m["text"])
            else:
                st.success(f"🤖 **VajraOps:** {m['text']}")

with col_right:
    with st.container(border=True):
        st.subheader(T["depot_hdr"])
        rows = [{"Part": k, "Depot A": v["depot_a"], "Depot B": v["depot_b"], "Cost": f"₹{v['unit_cost_inr']:,}"} for k, v in st.session_state.inventory.items()]
        st.dataframe(rows, use_container_width=True, hide_index=True)
        st.markdown(f"#### {T['req_hdr']}")
        if st.session_state.requisitions:
            st.dataframe(st.session_state.requisitions, use_container_width=True, hide_index=True)
        else:
            st.caption(T["no_req"])
        st.markdown(f"#### {T['esc_hdr']}")
        if st.session_state.escalations:
            st.dataframe(st.session_state.escalations, use_container_width=True, hide_index=True)
        else:
            st.caption(T["no_esc"])
