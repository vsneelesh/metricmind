from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import sys
import uuid
from dotenv import load_dotenv

# Load environment variables from root .env file
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=env_path)

# Verify API key
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("❌ ERROR: OPENAI_API_KEY not found!")
    print(f"Looking for .env at: {env_path}")
elif api_key.startswith("sk-"):
    print(f"✓ OpenAI API key loaded (starts with: {api_key[:10]}...)")
else:
    print(f"⚠️ WARNING: API key doesn't look valid: {api_key[:20]}...")

# Add backend to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from agents.langgraph_ad_agent import LangGraphAdAgent

app = FastAPI(title="Marketing Agent API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class QueryRequest(BaseModel):
    query: str
    session_id: str

class AgentResponse(BaseModel):
    answer: str
    charts: list = []
    insights: list = []
    creative_suggestions: list = []
    platform: str = "unknown"

class InitializeRequest(BaseModel):
    session_id: str
    column_descriptions: dict

# Global storage
csv_storage = {}
agent_storage = {}  # Store initialized agents

@app.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    """Upload CSV and return session ID with auto-generated column descriptions"""
    session_id = str(uuid.uuid4())
    
    # Save file
    file_path = f"uploads/{session_id}_{file.filename}"
    os.makedirs("uploads", exist_ok=True)
    
    with open(file_path, "wb") as f:
        f.write(await file.read())
    
    csv_storage[session_id] = file_path
    
    try:
        # Create LangGraph agent and generate descriptions
        agent = LangGraphAdAgent(file_path)
        column_descriptions = agent.generate_descriptions()
        
        return {
            "session_id": session_id,
            "filename": file.filename,
            "column_descriptions": column_descriptions,
            "row_count": len(agent.df),
            "column_count": len(agent.df.columns),
            "platform": agent.platform
        }
    except Exception as e:
        return {
            "session_id": session_id,
            "filename": file.filename,
            "error": str(e)
        }

@app.post("/initialize-agent")
async def initialize_agent(request: InitializeRequest):
    """Initialize agent with custom column descriptions"""
    csv_path = csv_storage.get(request.session_id)
    
    if not csv_path:
        return {"success": False, "error": "Session not found"}
    
    try:
        # Create and initialize LangGraph agent with custom descriptions
        agent = LangGraphAdAgent(csv_path)
        agent.set_column_descriptions(request.column_descriptions)
        agent_storage[request.session_id] = agent
        
        return {
            "success": True,
            "message": "LangGraph Ad Agent initialized successfully",
            "platform": agent.platform
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/run-agent", response_model=AgentResponse)
async def run_agent(request: QueryRequest):
    """Main agent endpoint"""
    
    # Check if agent is initialized
    agent = agent_storage.get(request.session_id)
    
    if not agent:
        return AgentResponse(
            answer="Agent not initialized. Please initialize with column descriptions first."
        )
    
    try:
        result = agent.run(request.query)
        return AgentResponse(**result)
    except Exception as e:
        return AgentResponse(answer=f"Error: {str(e)}")

@app.get("/health")
async def health():
    api_key_status = "loaded" if os.getenv("OPENAI_API_KEY") else "missing"
    return {
        "status": "healthy",
        "api_key": api_key_status
    }

@app.post("/repurpose-content")
async def repurpose_content():
    return {"message": "Coming soon"}

@app.post("/analyze-reviews")
async def analyze_reviews():
    return {"message": "Coming soon"}