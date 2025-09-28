from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Literal
import requests
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Fire Department AI Analysis Service",
    description="AI-powered analysis of fire department chat messages to suggest appropriate alarm levels",
    version="1.0.0"
)

# Ollama configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama2"  # You can change this to any model you have installed

class ChatMessage(BaseModel):
    message: str = Field(..., description="The chat message to analyze")
    sender: Optional[str] = Field(None, description="Who sent the message (Responder, Station, Command Center)")

class FireAlarmResponse(BaseModel):
    houses: Optional[int] = Field(None, description="Number of houses affected")
    high_rise: bool = Field(False, description="Whether high-rise buildings are affected")
    area_scale: Literal["none", "significant", "major"] = Field("none", description="Scale of area affected")
    suggested_alarm: Optional[Literal[
        "First Alarm", "Second Alarm", "Third Alarm", "Fourth Alarm", "Fifth Alarm",
        "Task Force Alpha", "Task Force Bravo", "Task Force Charlie", 
        "Task Force Delta Echo Hotel India", "General Alarm"
    ]] = Field(None, description="Suggested fire alarm level")

class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model
    
    def generate_response(self, prompt: str) -> str:
        """Send prompt to Ollama and get response"""
        try:
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }
            
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error communicating with Ollama: {e}")
            raise HTTPException(status_code=500, detail="Failed to communicate with Ollama service")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")

class FireAlarmAnalyzer:
    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client
    
    def create_analysis_prompt(self, message: str, sender: str = None) -> str:
        """Create the prompt for the language model"""
        sender_info = f" (from {sender})" if sender else ""
        
        return f"""You are an AI assistant integrated into a Fire Department communication system. 
Your task is to analyze chat messages between Responders, Stations, and the Command Center. 
Extract structured information about fire incidents and suggest the appropriate Fire Alarm Level.

Rules:
- Focus only on messages that describe the fire situation.
- Identify the number of houses affected, whether high-rise buildings are affected, or if the fire is affecting a significant or major part of the area.
- Always respond in JSON with this schema:
{{
  "houses": number or null,
  "high_rise": true/false,
  "area_scale": "none" | "significant" | "major",
  "suggested_alarm": "First Alarm" | "Second Alarm" | "Third Alarm" | "Fourth Alarm" | "Fifth Alarm" | "Task Force Alpha" | "Task Force Bravo" | "Task Force Charlie" | "Task Force Delta Echo Hotel India" | "General Alarm" | null
}}

Fire Alarm Mapping:
- First Alarm: 2–3 houses
- Second Alarm: 4–5 houses
- Third Alarm: 6–7 houses OR high-rise affected
- Fourth Alarm: 8–9 houses OR high-rise affected
- Fifth Alarm: 10–11 houses OR high-rise affected
- Task Force Alpha: ~12 houses
- Task Force Bravo: ~15 houses
- Task Force Charlie: fire affecting significant part of area
- Task Force Delta Echo Hotel India: fire affecting significant part of area
- General Alarm: fire affecting major part of area

Message to analyze{sender_info}: "{message}"

Respond with only the JSON object:"""

    def analyze_message(self, message: str, sender: str = None) -> FireAlarmResponse:
        """Analyze a chat message and return fire alarm suggestion"""
        try:
            prompt = self.create_analysis_prompt(message, sender)
            logger.info(f"Analyzing message: {message[:100]}...")
            
            response_text = self.ollama_client.generate_response(prompt)
            logger.info(f"Received response from Ollama: {response_text[:200]}...")
            
            # Parse JSON response
            try:
                response_data = json.loads(response_text.strip())
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.error(f"Raw response: {response_text}")
                # Return default response if JSON parsing fails
                return FireAlarmResponse(
                    houses=None,
                    high_rise=False,
                    area_scale="none",
                    suggested_alarm=None
                )
            
            # Validate and create response
            return FireAlarmResponse(
                houses=response_data.get("houses"),
                high_rise=response_data.get("high_rise", False),
                area_scale=response_data.get("area_scale", "none"),
                suggested_alarm=response_data.get("suggested_alarm")
            )
            
        except Exception as e:
            logger.error(f"Error analyzing message: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to analyze message: {str(e)}")

# Initialize services
ollama_client = OllamaClient()
analyzer = FireAlarmAnalyzer(ollama_client)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Fire Department AI Analysis Service is running",
        "timestamp": datetime.now().isoformat(),
        "ollama_model": OLLAMA_MODEL
    }

@app.get("/health")
async def health_check():
    """Detailed health check including Ollama connectivity"""
    try:
        # Test Ollama connectivity
        test_response = ollama_client.generate_response("Test connection")
        return {
            "status": "healthy",
            "ollama_connected": True,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "ollama_connected": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.post("/analyze", response_model=FireAlarmResponse)
async def analyze_fire_message(chat_message: ChatMessage):
    """
    Analyze a fire department chat message and suggest appropriate alarm level.
    
    This endpoint takes a chat message from responders, stations, or command center
    and uses AI to extract structured information about fire incidents and suggest
    the appropriate fire alarm level based on the severity and scope of the incident.
    """
    try:
        result = analyzer.analyze_message(chat_message.message, chat_message.sender)
        logger.info(f"Analysis completed: {result.suggested_alarm}")
        return result
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-batch", response_model=list[FireAlarmResponse])
async def analyze_fire_messages_batch(chat_messages: list[ChatMessage]):
    """
    Analyze multiple fire department chat messages in batch.
    
    This endpoint processes multiple messages at once for efficiency.
    """
    try:
        results = []
        for msg in chat_messages:
            result = analyzer.analyze_message(msg.message, msg.sender)
            results.append(result)
        
        logger.info(f"Batch analysis completed for {len(chat_messages)} messages")
        return results
    except Exception as e:
        logger.error(f"Error in batch analyze endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

