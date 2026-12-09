import streamlit as st
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
        import streamlit as st
from google import genai
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
import os

# ==========================================
# 1. क्लिनिकची माहिती
# ==========================================
CLINIC_INFO = """
क्लिनिकचे नाव: आरोग्य क्लिनिक
डॉक्टरांचे नाव: डॉ. अमित देशपांडे
वेळ: सकाळी १० ते दुपारी १, आणि संध्याकाळी ५ ते रात्री ८.
फी: ३०० रुपये.
पत्ता: दुकान क्र. १, गांधी चौक, पुणे.
फोन: ९८७६५४३२१०
"""

# ==========================================
# 2. Gemini AI Client सेट करा
# ==========================================
# इथे तुमची AQ. ने सुरू होणारी Gemini API Key टाका
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# ==========================================
# 3. Google Sheets Client सेट करा
# ==========================================
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
# तुमच्या clinic-key.json फाईलचे नाव इथे टाका
creds = Credentials.from_service_account_info(
    st.secrets["gcp_service_account"], 
    scopes=scope)
client_sheet = gspread.authorize(creds)
# Google Sheet चे नाव इथे टाका
sheet = client_sheet.open("Clinic Appointments").sheet1

# ==========================================
# 4. Streamlit UI
# ==========================================
st.set_page_config(page_title="क्लिनिक AI एजंट", page_icon="🏥")
st.title("🏥 क्लिनिक AI एजंट")
st.write("नमस्कार! मी तुमचा क्लिनिक सहाय्यक आहे. काही विचारायचं आहे का?")

# ==========================================
# 5. अपॉइंटमेंट फॉर्म (डावीकडचा भाग)
# ==========================================
with st.sidebar:
    st.header("अपॉइंटमेंट बुक करा")
    patient_name = st.text_input("रुग्णाचे नाव:")
    patient_phone = st.text_input("मोबाईल नंबर:")
    
    if st.button("अपॉइंटमेंट निश्चित करा"):
        if patient_name and patient_phone:
            try:
                # Google Sheet मध्ये नवीन ओळ जोडा
                sheet.append_row([datetime.now().strftime("%Y-%m-%d %H:%M"), patient_name, patient_phone])
                st.success("अपॉइंटमेंट Google Sheet मध्ये यशस्वीरित्या बुक झाली!")
            except Exception as e:
                st.error(f"Google Sheet मध्ये सेव्ह करताना एरर आली: {e}")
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
                
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite", # किंवा तुमचं मॉडेल
                    contents=contents,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=system_prompt
                    )
                )
                
                ai_reply = response.text
                st.markdown(ai_reply)
                st.session_state.messages.append({"role": "assistant", "content": ai_reply})
                
            except Exception as e:
                st.error(f"एक एरर आली: {e}")