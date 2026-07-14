import streamlit as st
import requests

st.set_page_config(page_title="Your Safety Agent", page_icon="", layout="wide")

st.title("Your Safety Agent")
st.markdown("---")

BACKEND_URL = "http://127.0.0.1:8000"
with st.sidebar:
    st.header("System Settings")
    if st.button("Check Server Health"):
        try:
            res = requests.get(f"{BACKEND_URL}/api/v1/health").json()
            if res.get("model_loaded") and res.get("rag_loaded"):
                st.success("System fully operational!")
            elif res.get("model_loaded"):
                st.warning("Backend up, but RAG model missing.")
            else:
                st.warning("Backend up, but prediction model missing.")
        except Exception as e:
            st.error("Backend unreachable. Is FastAPI running?")

tab1, tab2 ,tab3 = st.tabs([" Hazard Predictor", "Your personal Guide"," About "])
with tab1:
    st.subheader("Interactive Hazard Assessment")
    st.write("Enter local conditions to run a machine learning risk assessment.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        with st.form("hazard_form"):
            region = st.selectbox(
                "Select Target Valley/Route", 
                ["Hunza Valley", "Skardu Road", "Nalter Valley", "Gilgit District", "Khunjerab Pass"]
            )
            slope = st.slider("Average Terrain Slope Angle (Degrees)", 10.0, 50.0, 25.0, help="Steeper slopes increase landslide/avalanche risks.")
            rainfall = st.slider("Accumulated 24h Rainfall (mm)", 0.0, 60.0, 5.0)
            temperature = st.slider("Current Temperature (°C)", -10.0, 40.0, 15.0)
            
            submit_btn = st.form_submit_button("Run Risk Analysis")

    with col2:
        st.subheader("Analysis Results")
        
        if submit_btn:
            payload = {
                "region": region,
                "slope": slope,
                "rainfall": rainfall,
                "temperature": temperature
            }
            
            try:
                response = requests.post(f"{BACKEND_URL}/api/v1/predict-hazard", json=payload)
                if response.status_code == 200:
                    result = response.json()
                    
                    risk = result["risk_level"]
                    if risk == "Low Risk":
                        st.success(f"### Assessment: {risk}")
                    elif risk == "Medium Risk":
                        st.warning(f"### Assessment: {risk}")
                    else:
                        st.error(f"### Assessment: {risk}")
                        
                    st.metric(label="Model Confidence", value=f"{result['confidence']}%")
                    
                    st.write("**Risk Probability Distribution:**")
                    st.progress(result["metrics"]["low_prob"] / 100, text=f"Low: {result['metrics']['low_prob']}%")
                    st.progress(result["metrics"]["med_prob"] / 100, text=f"Medium: {result['metrics']['med_prob']}%")
                    st.progress(result["metrics"]["high_prob"] / 100, text=f"High: {result['metrics']['high_prob']}%")
                    
                    st.info(result["disclaimer"])
                    
                else:
                    st.error("Backend processed request but failed to run calculation.")
            except Exception as e:
                st.error(f"Could not connect to analysis endpoint. Error: {e}")
        else:
            st.info("Adjust parameters on the left and submit to trigger model evaluation.")
with tab2:
    st.subheader("Talk to the Local Safety Guide")
    st.write("Ask questions about protocols, routes, and emergency contacts.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask about altitude sickness, Hunza valley, etc..."):
        st.chat_message("user").markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.spinner("Consulting knowledge base..."):
            try:
                res = requests.post(f"{BACKEND_URL}/api/v1/chat", json={"message": prompt})
                if res.status_code == 200:
                    reply = res.json()["reply"]
                    
                    with st.chat_message("assistant"):
                        st.markdown(reply)
                    
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                else:
                    st.error(f"Error communicating with the AI Guide. Status code: {res.status_code}")
            except Exception as e:
                st.error(f"Failed to connect to backend: {e}")

with tab3:
    st.subheader("About This Application")
    st.write("""
        **Your Safety Agent** is a web application designed to provide real-time hazard assessments and personalized guidance for outdoor enthusiasts. 
        It leverages machine learning models to predict risks based on environmental conditions and offers an AI-powered chat interface for safety advice.
        
        **Features:**
        - Hazard Predictor: Input local conditions to receive a risk assessment.
        - Personal Guide: Chat with an AI assistant for safety tips and emergency protocols.
        
        **Developed by:** Kashan Alyas.
        **Version:** 1.0.0
    """)