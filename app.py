import streamlit as st
import os
import json
import sys
import time
import requests
from datetime import datetime, timezone, timedelta

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

from google import genai
import gspread
from google.oauth2.service_account import Credentials

# ==========================================
# 0. Streamlit Page Config
# ==========================================
st.set_page_config(page_title="संजीवन क्लिनिक", page_icon="🏥", layout="centered")

hide_streamlit_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            .block-container {
                padding-top: 1rem !important;
                padding-bottom: 0rem !important;
            }
            </style>
            """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# ==========================================
# 1. क्लिनिकची माहिती
# ==========================================
CLINIC_INFO = """
क्लिनिकचे नाव: संजीवन क्लिनिक अँड हॉस्पिटल
डॉक्टरांचे नाव: Dr. Sarang Vasant Raiter (BHMS)
वेळ: सकाळी ११ ते दुपारी १, संध्याकाळी ५.३० ते रात्री १० वाजेपर्यंत (रविवार बंद)
फी: ५०० रुपये (UPI आणि रोख स्वीकारले जाते)
पत्ता: गल्ली क्रमांक ३, उदय नगर, नागपूर
फोन: ९३७३००३१२१
सुविधा: इंजेक्शन, सलाइन
कागदपत्रे: कृपया जुने वैद्यकीय रिपोर्ट्स घेऊन या.
आपत्कालीन: जर तातडीची गरज असेल तर कृपया थेट क्लिनिकला भेट द्या किंवा १०८ वर कॉल करा.
"""

# ==========================================
# 2. Gemini API Key
# ==========================================
try:
    GEMINI_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    GEMINI_KEY = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_KEY)

# ==========================================
# 3. Google Sheets Client
# ==========================================
try:
    GCP_INFO = dict(st.secrets["gcp_service_account"])
except Exception:
    GCP_INFO = json.loads(os.environ.get("GCP_SERVICE_ACCOUNT"))

GCP_INFO["private_key"] = GCP_INFO["private_key"].replace("\\n", "\n")
creds = Credentials.from_service_account_info(
    GCP_INFO,
    scopes=["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
)
client_sheet = gspread.authorize(creds)
sheet = client_sheet.open("Clinic Appointments").sheet1

# ==========================================
# 4. Telegram Notification Function
# ==========================================
def send_telegram_notification(name, phone, now_ist):
    try:
        bot_token = st.secrets["TELEGRAM_CLINIC_TOKEN"]
        chat_id = st.secrets["TELEGRAM_CLINIC_CHAT_ID"]

        message = (
            f"🏥 नवीन अपॉइंटमेंट!\n"
            f"रुग्ण: {name}\n"
            f"मोबाईल: {phone}\n"
            f"वेळ: {now_ist.strftime('%Y-%m-%d %H:%M')}"
        )

        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        response = requests.post(
            url,
            json={"chat_id": chat_id, "text": message},
            timeout=10
        )
        print(f"DEBUG Status: {response.status_code}")
        print(f"DEBUG Body: {response.text}")
    except Exception as e:
        print(f"Telegram Exception: {e}")

# ==========================================
# 5. Streamlit UI
# ==========================================
st.markdown("<h1 style='text-align: center; color: #008080; font-size: 26px; margin-bottom: 0;'>🏥 संजीवन क्लिनिक अँड हॉस्पिटल</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 14px; color: gray; margin-top: 0;'>नागपूर</p>", unsafe_allow_html=True)

st.markdown(
    """
    <div style="display: flex; justify-content: center;">
        <div style="text-align: center;">
            <img src="https://raw.githubusercontent.com/DhananjayLD/clinic-agent/main/clinic.jpg" width="200" style="border-radius: 10px;">
            <p style="font-size: 12px; margin: 0;">संजीवन क्लिनिक</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("---")

# ==========================================
# 6. टॅब्स
# ==========================================
tab1, tab2 = st.tabs(["📅 अपॉइंटमेंट बुक करा", "💬 चॅट करा"])

# ==========================================
# टॅब १: अपॉइंटमेंट
# ==========================================
with tab1:
    st.markdown("<h3 style='color: #008080;'>अपॉइंटमेंट बुक करा</h3>", unsafe_allow_html=True)
    patient_name = st.text_input("रुग्णाचे नाव:")
    patient_phone = st.text_input("मोबाईल नंबर:")

    if st.button("अपॉइंटमेंट निश्चित करा"):
        if patient_name and patient_phone:
            try:
                IST = timezone(timedelta(hours=5, minutes=30))
                now_ist = datetime.now(tz=IST)

                sheet.append_row([
                    now_ist.strftime("%Y-%m-%d %H:%M"),
                    patient_name,
                    patient_phone
                ])

                send_telegram_notification(patient_name, patient_phone, now_ist)

                st.success("अपॉइंटमेंट यशस्वीरित्या बुक झाली आहे! दिवस आणि वेळ पुष्टी करण्यासाठी तुम्हाला क्लिनिकमधून कॉल येईल.")
            except Exception as e:
                st.error(f"एरर: {e}")
        else:
            st.error("कृपया नाव आणि मोबाईल नंबर भरा.")

# ==========================================
# टॅब २: चॅट (AI)
# ==========================================
with tab2:
    st.markdown("<h3 style='color: #008080;'>AI सहाय्यकाशी बोला</h3>", unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("तुमचा प्रश्न इथे लिहा..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            with st.spinner("विचार करत आहे..."):
                try:
                    system_prompt = f"""
                    तुम्ही एका क्लिनिकचे AI सहाय्यक आहात. खाली क्लिनिकची माहिती दिली आहे:
                    {CLINIC_INFO}

                    नियम:
                    1. फक्त क्लिनिकच्या माहितीबद्दल उत्तर द्या.
                    2. कोणतेही औषध सुचवू नका. रुग्णाला थेट डॉक्टरांकडे जायला सांगा.
                    3. जर रुग्णाला तातडीची गरज असेल, तर लगेच रुग्णालयात जायला सांगा.
                    """

                    contents = []
                    for msg in st.session_state.messages:
                        role = "user" if msg["role"] == "user" else "model"
                        contents.append({"role": role, "parts": [{"text": msg["content"]}]})

                    max_retries = 3
                    for attempt in range(max_retries):
                        try:
                            response = client.models.generate_content(
                                model="gemini-3.5-flash-lite",
                                contents=contents,
                                config=genai.types.GenerateContentConfig(
                                    system_instruction=system_prompt
                                )
                            )
                            break
                        except Exception as e:
                            if "503" in str(e) and attempt < max_retries - 1:
                                time.sleep(3)
                            else:
                                raise e

                    ai_reply = response.text
                    st.markdown(ai_reply)
                    st.session_state.messages.append({"role": "assistant", "content": ai_reply})

                    # उत्तर आल्यावर आपोआप खाली स्क्रोल करा
                    st.markdown(
                        """
                        <script>
                        window.scrollTo(0, document.body.scrollHeight);
                        </script>
                        """,
                        unsafe_allow_html=True
                    )

                except Exception as e:
                    st.error(f"एक एरर आली: {e}")