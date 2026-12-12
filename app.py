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
try:
    GEMINI_KEY = st.secrets["GEMINI_API_KEY"]
    GCP_INFO = dict(st.secrets["gcp_service_account"])
except Exception:
    GEMINI_KEY = "AQ.Ab8RN6I7yc2mvSK6flYpfGk_MLfIBmqx-554xDM3Wfe0_SCngQ" # फक्त लोकल टेस्टिंगसाठी
    GCP_INFO = None

client = genai.Client(api_key=GEMINI_KEY)

# ==========================================
# 3. Google Sheets Client सेट करा
# ==========================================
try:
    # ==========================================
# 3. Google Sheets Client सेट करा
# ==========================================
GCP_INFO = dict(st.secrets["gcp_service_account"])
GCP_INFO["key_data"] = GCP_INFO["key_data"].replace("\\n", "\n")
creds = Credentials.from_service_account_info(
    GCP_INFO, 
    scopes=["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
)
client_sheet = gspread.authorize(creds)
sheet = client_sheet.open("Clinic Appointments").sheet1
doc_sheet = client_sheet.open("Doctor_Private").sheet1
    client_sheet = gspread.authorize(creds)
    sheet = client_sheet.open("Clinic Appointments").sheet1
    doc_sheet = client_sheet.open("Doctor_Private").sheet1
except Exception as e:
    st.error(f"Google Sheet जोडण्यात अडचण: {e}")

# ==========================================
# 4. Streamlit UI
# ==========================================
st.set_page_config(page_title="संजीवन क्लिनिक अँड हॉस्पिटल", page_icon="🏥", layout="wide")

st.title("🏥 संजीवन क्लिनिक अँड हॉस्पिटल AI एजंट")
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
                # १. Clinic Appointments शीटमध्ये सेव्ह करा
                sheet.append_row([
                    datetime.now().strftime("%Y-%m-%d %H:%M"),
                    patient_name,
                    patient_phone
                ])
                
                # २. Doctor_Private शीटमध्ये पहिले ४ कॉलम्स टाका
                doc_sheet.append_row([
                    "",                                        # Sr no.
                    datetime.now().strftime("%Y-%m-%d %H:%M"), # Booking Date/Time
                    patient_name,                              # Patient Name
                    patient_phone,                             # Mobile number
                    "",                                        # Appointment Date/Time
                    "",                                        # Examination
                    "",                                        # Diagnosis
                    "",                                        # Fees Paid
                    "",                                        # Next Visit
                    ""                                         # Remarks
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
                            model="gemini-3.8-flash",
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

# ==========================================
# 7. Doctor Panel (पासवर्डसह)
# ==========================================
st.sidebar.markdown("---")
st.sidebar.header("🔐 Doctor Login")

doctor_password = st.sidebar.text_input("पासवर्ड टाका:", type="password")

if doctor_password == st.secrets.get("DOCTOR_PASSWORD", "doctor123"):
    st.sidebar.success("लॉग इन झाले!")
    
    patient_name_update = st.sidebar.text_input("रुग्णाचे नाव (अपडेटसाठी):")
    appointment_date = st.sidebar.text_input("अपॉइंटमेंट तारीख (YYYY-MM-DD HH:MM):")
    examination = st.sidebar.text_area("तपासणी (Symptoms):")
    diagnosis = st.sidebar.text_area("निदान (Diagnosis):")
    fees = st.sidebar.text_input("फी (Fees Paid):")
    next_visit = st.sidebar.date_input("पुढील भेट:")
    remarks = st.sidebar.text_area("शेरा (Remarks):")
    
    if st.sidebar.button("अपडेट करा"):
        try:
            cell = doc_sheet.find(patient_name_update)
            if cell:
                row = cell.row
                if appointment_date:
                    doc_sheet.update(f"E{row}", appointment_date)
                doc_sheet.update(f"F{row}", examination)
                doc_sheet.update(f"G{row}", diagnosis)
                doc_sheet.update(f"H{row}", fees)
                doc_sheet.update(f"I{row}", str(next_visit))
                doc_sheet.update(f"J{row}", remarks)
                st.sidebar.success("माहिती अपडेट झाली!")
            else:
                st.sidebar.error("रुग्ण सापडला नाही!")
        except Exception as e:
            st.sidebar.error(f"एरर: {e}")
else:
    st.sidebar.warning("पासवर्ड टाका किंवा चुकीचा पासवर्ड!")

# ==========================================
# 8. Analytics Dashboard (डॉक्टरांसाठी प्रगती)
# ==========================================
st.sidebar.markdown("---")
st.sidebar.header("📊 Analytics Dashboard")

if st.sidebar.button("Show Analytics"):
    try:
        records = doc_sheet.get_all_records()
        
        if len(records) > 0:
            import pandas as pd
            df = pd.DataFrame(records)
            
            total_patients = len(df)
            st.metric("एकूण रुग्ण", total_patients)
            
            if 'Examination(Symptoms)' in df.columns:
                completed = df[df['Examination(Symptoms)'].astype(str).str.strip() != ""].shape[0]
                st.metric("तपासणी पूर्ण", completed)
            
            if 'Fees Paid' in df.columns:
                total_fees = pd.to_numeric(df['Fees Paid'], errors='coerce').sum()
                st.metric("एकूण फी जमा", f"₹{total_fees}")
        else:
            st.info("अजून कोणतीही नोंद नाही.")
    except Exception as e:
        st.error(f"डेटा वाचताना एरर आली: {e}")