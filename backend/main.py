from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import numpy as np
import os

from langsmith_utils import configure_langsmith_environment, is_langsmith_enabled

configure_langsmith_environment()
from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings.sentence_transformer import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate

app = FastAPI(title="Mountain Safety API", version="0.3.0")

langsmith_config = configure_langsmith_environment()

class HazardInput(BaseModel):
    region: str
    slope: float
    rainfall: float
    temperature: float

MODEL_PATH = "models/hazard_rf_model.pkl"
model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None

class ChatInput(BaseModel):
    message: str

os.environ["GOOGLE_API_KEY"] = "YOUR_API_KEY_HERE"

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
print("Loading RAG Database...")
try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    FILE_PATH = os.path.join(BASE_DIR, "data", "safety_guidelines.txt")
    
    print(f"Attempting to load RAG file from: {FILE_PATH}")
    
    loader = TextLoader(FILE_PATH)
    docs = loader.load()
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(docs, embedding_function)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

    system_prompt = (
        "You are an expert AI Mountain Guide for Gilgit-Baltistan. "
        "Use the following pieces of retrieved context to answer the user's question. "
        "If you don't know the answer, say that you don't know. Keep answers concise, "
        "practical, and strictly focused on safety.\n\n"
        "{context}"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    rag_ready = True
except Exception as e:
    print(f"Error initializing RAG: {e}")
    rag_ready = False

@app.get("/")
def read_root():
    return {"status": "Backend is running"}

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy", 
        "model_loaded": model is not None, 
        "rag_loaded": rag_ready,
        "langsmith_enabled": is_langsmith_enabled(),
        "langsmith_project": langsmith_config.get("project")
    }

@app.post("/api/v1/predict-hazard")
def predict_hazard(data: HazardInput):
    if model is None:
        raise HTTPException(status_code=500, detail="Prediction model missing.")
    
    features = np.array([[data.slope, data.rainfall, data.temperature]])
    prediction = int(model.predict(features)[0])
    probabilities = model.predict_proba(features)[0].tolist()
    
    risk_mapping = {0: "Low Risk", 1: "Medium Risk", 2: "High Risk"}
    
    return {
        "region": data.region,
        "risk_level": risk_mapping[prediction],
        "confidence": round(probabilities[prediction] * 100, 2),
        "metrics": {
            "low_prob": round(probabilities[0] * 100, 2),
            "med_prob": round(probabilities[1] * 100, 2),
            "high_prob": round(probabilities[2] * 100, 2)
        },
        "disclaimer": "Disclaimer: Verify with local authorities before traveling."
    }

@app.post("/api/v1/chat")
def chat_with_guide(data: ChatInput):
    if not rag_ready:
        raise HTTPException(status_code=500, detail="RAG system is not properly initialized.")
    try:
        if is_langsmith_enabled():
            from langsmith import trace
            with trace(name="mountain-safety-chat", run_type="chain", project_name=langsmith_config["project"]):
                response = rag_chain.invoke({"input": data.message})
        else:
            response = rag_chain.invoke({"input": data.message})
        return {"reply": response["answer"]}
    except Exception as e:
        print(f"\n--- AI GENERATION ERROR ---\n{str(e)}\n---------------------------\n")
        raise HTTPException(status_code=500, detail=str(e))