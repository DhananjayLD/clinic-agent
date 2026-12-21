import streamlit as st

# पेजची मुख्य सेटिंग
st.set_page_config(
    page_title="संजीवन क्लिनिक अँड हॉस्पिटल",
    page_icon="🏥",
    layout="centered"
)

# ==========================================
# Custom CSS: टॅब्सचा फॉन्ट मोठा करण्यासाठी आणि डिझाईन सुधारण्यासाठी
# ==========================================
st.markdown("""
    <style>
    /* मुख्य टॅब्सचा फॉन्ट साईज आणि पॅडिंग वाढवण्यासाठी */
    button[data-baseweb="tab"] {
        font-size: 24px !important;
        font-weight: 700 !important;
        padding: 12px 24px !important;
        color: #333333 !important;
    }
    
    /* निवडलेल्या (Active) टॅबचा रंग */
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #e63946 !important;
    }

    /* टॅबच्या खालील लाल रेषेची जाडी */
    div[data-baseweb="tab-highlight"] {
        height: 4px !important;
        background-color: #e63946 !important;
    }

    /* हेडिंगचे स्टाईल */
    .clinic-title {
        text-align: center;
        color: #007979;
        font-size: 36px;
        font-weight: bold;
        margin-bottom: 0px;
    }
    .clinic-subtitle {
        text-align: center;
        color: #666666;
        font-size: 18px;
        margin-top: 5px;
        margin-bottom: 30px;
    }
    .section-title {
        color: #007979;
        font-size: 28px;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# हेडर भाग
st.markdown('<div class="clinic-title">🏥 संजीवन क्लिनिक अँड हॉस्पिटल</div>', unsafe_allow_html=True)
st.markdown('<div class="clinic-subtitle">नागपूर</div>', unsafe_allow_html=True)
st.divider()

# ==========================================
# टॅब्स (आता हे मोठ्या आकारात दिसतील)
# ==========================================
tab1, tab2 = st.tabs(["📅 अपॉइंटमेंट बुक करा", "💬 चॅट करा"])

# --- टॅब 1: अपॉइंटमेंट बुकिंग ---
with tab1:
    st.markdown('<div class="section-title">अपॉइंटमेंट बुकिंग</div>', unsafe_allow_html=True)
    with st.form("appointment_form"):
        name = st.text_input("रुग्णाचे पूर्ण नाव")
        phone = st.text_input("मोबाईल नंबर")
        date = st.date_input("तारीख निवडा")
        time = st.time_input("वेळ निवडा")
        doctor = st.selectbox("डॉक्टर निवडा", ["डॉ. पाटील (सामान्य व्याधी)", "डॉ. देशमुख (बालरोग)", "डॉ. जोशी (हृदयरोग)"])
        submit = st.form_submit_button("अपॉइंटमेंट निश्चित करा", use_container_width=True)
        
        if submit:
            if name and phone:
                st.success(f"धन्यवाद {name}! तुमची अपॉइंटमेंट {date} रोजी {time} वाजता निश्चित करण्यात आली आहे.")
            else:
                st.error("कृपया नाव आणि मोबाईल नंबर भरा.")

# --- टॅब 2: AI सहाय्यकाशी चॅट ---
with tab2:
    st.markdown('<div class="section-title">AI सहाय्यकाशी बोला</div>', unsafe_allow_html=True)
    
    # चॅट इतिहास सेव्ह करण्यासाठी
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # जुने मेसेज दाखवा
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # इनपुट बॉक्स (तुमच्या स्क्रीनशॉटप्रमाणे)
    prompt = st.chat_input("तुमचा प्रश्न इथे लिहा...")
    
    if prompt:
        # युजरचा मेसेज दाखवा
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # AI चे उत्तर (इथे तुम्ही तुमचे Google Gemini / OpenAI लॉजिक जोडू शकता)
        with st.chat_message("assistant"):
            response = f"नमस्कार! संजीवन क्लिनिकमध्ये तुमचे स्वागत आहे. तुमचा प्रश्न '{prompt}' आम्हाला मिळाला आहे. आमचे रिसेप्शन तुम्हाला लवकरच मदत करेल."
            st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})

st.divider()

# ==========================================
# खालील फोटो सेक्शन
# ==========================================
col1, col2, col3 = st.columns([1, 1.2, 1])
with col2:
    # टीप: तुमच्या प्रोजेक्ट फोल्डरमध्ये 'clinic.jpg' हा फोटो असल्यास खालील लाईन वापरा:
    # st.image("clinic.jpg", caption="संजीवन क्लिनिक", use_container_width=True)
    
    # सध्या इंटरनेटवरील डमी फोटो (तुमचा फोटो जोडण्यासाठी वरील कमेंट काढा आणि खालील लाईन काढून टाका)
    st.image("https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?w=600", caption="संजीवन क्लिनिक", use_container_width=True)