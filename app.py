import streamlit as st
import sys
import time
from datetime import datetime

# Windows मध्ये मराठी अक्षरे व्यवस्थित दिसण्यासाठी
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
# 2. Secrets मधून Keys घ्या
# ==========================================
GEMINI_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=GEMINI_KEY)

# ==========================================
# 3. Google Sheets Client सेट करा
# ==========================================
GCP_INFO = dict(st.secrets["gcp_service_account"])
GCP_INFO["private_key"] = GCP_INFO["private_key"].replace("\\n", "\n")
creds = Credentials.from_service_account_info(
    GCP_INFO, 
    scopes=["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
)
client_sheet = gspread.authorize(creds)
sheet = client_sheet.open("Clinic Appointments").sheet1

# ==========================================
# 4. Streamlit UI (Professional & Colorful)
# ==========================================
st.set_page_config(page_title="संजीवन क्लिनिक अँड हॉस्पिटल", page_icon="🏥", layout="wide")

# डॉक्टरांचा आणि क्लिनिकचा फोटो
col1, col2 = st.columns([1, 2])
with col1:
    try:
        st.image("doctor.jpg", caption="Dr. Sarang Vasant Raiter (BHMS)", use_container_width=True)
    except:
        st.info("डॉक्टरांचा फोटो इथे दिसेल (doctor.jpg)")
with col2:
    try:
        st.image("clinic.jpg", caption="संजीवन क्लिनिक अँड हॉस्पिटल", use_container_width=True)
    except:
        st.info("क्लिनिकचा फोटो इथे दिसेल (clinic.jpg)")

st.markdown("---")

# शीर्षक
st.markdown("<h1 style='text-align: center; color: #008080;'>🏥 संजीवन क्लिनिक अँड हॉस्पिटल AI एजंट</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 18px;'>नमस्कार! मी तुमचा क्लिनिक सहाय्यक आहे. काही विचारायचं आहे का?</p>", unsafe_allow_html=True)

# ==========================================
# 5. अपॉइंटमेंट फॉर्म (डावीकडचा भाग)
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='color: #008080;'>📅 अपॉइंटमेंट बुक करा</h2>", unsafe_allow_html=True)
    patient_name = st.text_input("रुग्णाचे नाव:")
    patient_phone = st.text_input("मोबाईल नंबर:")
    
    if st.button("अपॉइंटमेंट निश्चित करा"):
        if patient_name and patient_phone:
            try:
                sheet.append_row([
                    datetime.now().strftime("%Y-%m-%d %H:%M"),
                    patient_name,
                    patient_phone
                ])
                st.success("अपॉइंटमेंट यशस्वीरित्या बुक झाली आहे! दिवस आणि वेळ पुष्टी करण्यासाठी तुम्हाला क्लिनिकमधून कॉल येईल.")
            except Exception as e:
                st.error(f"एरर: {e}")
        else:
            st.error("कृपया नाव आणि मोबाईल नंबर भरा.")

# ==========================================
# 6. चॅट सेक्शन
# ==========================================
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
                
            except Exception as e:
                st.error(f"एक एरर आली: {e}")