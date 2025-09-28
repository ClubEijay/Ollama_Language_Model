"""
Serverless version of Fire Department AI Analysis Service
Uses external AI APIs instead of local Ollama for Vercel deployment
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Literal
import requests
import json
import logging
import os
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Fire Department AI Analysis Service (Serverless)",
    description="AI-powered analysis of fire department chat messages using external AI APIs",
    version="1.0.0"
)

# External AI API configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
AI_PROVIDER = os.getenv("AI_PROVIDER", "openai")  # openai, anthropic, or together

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

class ExternalAIClient:
    def __init__(self, provider: str = AI_PROVIDER):
        self.provider = provider
        self.api_key = self._get_api_key()
    
    def _get_api_key(self):
        if self.provider == "openai":
            return OPENAI_API_KEY
        elif self.provider == "anthropic":
            return ANTHROPIC_API_KEY
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")
    
    def generate_response(self, prompt: str) -> str:
        """Send prompt to external AI API and get response"""
        try:
            if self.provider == "openai":
                return self._call_openai(prompt)
            elif self.provider == "anthropic":
                return self._call_anthropic(prompt)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
        except Exception as e:
            logger.error(f"Error calling {self.provider}: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to communicate with {self.provider}")
    
    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API"""
        if not self.api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")
        
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "You are a fire department AI assistant. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 500
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic API"""
        if not self.api_key:
            raise HTTPException(status_code=500, detail="Anthropic API key not configured")
        
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        payload = {
            "model": "claude-3-sonnet-20240229",
            "max_tokens": 500,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result["content"][0]["text"]

class FireAlarmAnalyzer:
    def __init__(self, ai_client: ExternalAIClient):
        self.ai_client = ai_client
    
    def create_analysis_prompt(self, message: str, sender: str = None) -> str:
        """Create the prompt for the AI model"""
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
            
            response_text = self.ai_client.generate_response(prompt)
            logger.info(f"Received response from {AI_PROVIDER}: {response_text[:200]}...")
            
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
ai_client = ExternalAIClient()
analyzer = FireAlarmAnalyzer(ai_client)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Fire Department AI Analysis Service (Serverless) is running",
        "timestamp": datetime.now().isoformat(),
        "ai_provider": AI_PROVIDER
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    try:
        # Test AI API connectivity
        test_response = ai_client.generate_response("Test connection")
        return {
            "status": "healthy",
            "ai_provider": AI_PROVIDER,
            "ai_connected": True,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "ai_provider": AI_PROVIDER,
            "ai_connected": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.post("/analyze", response_model=FireAlarmResponse)
async def analyze_fire_message(chat_message: ChatMessage):
    """
    Analyze a fire department chat message and suggest appropriate alarm level.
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

# For Vercel deployment
def handler(request):
    return app

