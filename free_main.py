"""
FREE Fire Department AI Analysis Service
Uses rule-based analysis instead of AI APIs - NO COSTS!
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Literal
import re
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Fire Department AI Analysis Service (FREE)",
    description="Rule-based analysis of fire department chat messages - NO AI API COSTS!",
    version="1.0.0"
)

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

class FreeFireAlarmAnalyzer:
    """Rule-based analyzer that doesn't require any AI APIs - completely FREE!"""
    
    def __init__(self):
        # Keywords for different severity levels
        self.house_keywords = [
            r'(\d+)\s*house', r'(\d+)\s*home', r'(\d+)\s*building',
            r'(\d+)\s*structure', r'(\d+)\s*residence'
        ]
        
        self.high_rise_keywords = [
            'high-rise', 'high rise', 'apartment building', 'tower', 'skyscraper',
            'multi-story', 'multi story', 'floor', 'story', 'level'
        ]
        
        self.area_scale_keywords = {
            'significant': [
                'significant', 'large area', 'spreading', 'multiple blocks',
                'neighborhood', 'district', 'several', 'widespread'
            ],
            'major': [
                'major', 'massive', 'entire', 'whole', 'city-wide', 'city wide',
                'evacuation', 'emergency', 'disaster', 'catastrophic'
            ]
        }
        
        self.fire_keywords = [
            'fire', 'burning', 'flame', 'smoke', 'blaze', 'inferno',
            'combustion', 'ignition', 'conflagration'
        ]
    
    def extract_house_count(self, message: str) -> Optional[int]:
        """Extract number of houses from message"""
        message_lower = message.lower()
        
        for pattern in self.house_keywords:
            match = re.search(pattern, message_lower)
            if match:
                return int(match.group(1))
        
        # Look for standalone numbers near fire keywords
        numbers = re.findall(r'\b(\d+)\b', message)
        fire_context = any(keyword in message_lower for keyword in self.fire_keywords)
        
        if fire_context and numbers:
            # Return the largest number found (likely the house count)
            return max([int(n) for n in numbers if int(n) <= 50])  # Reasonable upper limit
        
        return None
    
    def detect_high_rise(self, message: str) -> bool:
        """Detect if high-rise buildings are mentioned"""
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in self.high_rise_keywords)
    
    def detect_area_scale(self, message: str) -> Literal["none", "significant", "major"]:
        """Detect the scale of area affected"""
        message_lower = message.lower()
        
        for scale, keywords in self.area_scale_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                return scale
        
        return "none"
    
    def suggest_alarm_level(self, houses: Optional[int], high_rise: bool, area_scale: str) -> Optional[str]:
        """Suggest alarm level based on extracted information"""
        
        # If no fire-related information, return null
        if not houses and not high_rise and area_scale == "none":
            return None
        
        # Area scale takes precedence
        if area_scale == "major":
            return "General Alarm"
        elif area_scale == "significant":
            if houses and houses >= 15:
                return "Task Force Bravo"
            else:
                return "Task Force Charlie"
        
        # High-rise buildings
        if high_rise:
            if houses and houses >= 10:
                return "Fifth Alarm"
            elif houses and houses >= 8:
                return "Fourth Alarm"
            else:
                return "Third Alarm"
        
        # House count based
        if houses:
            if houses >= 15:
                return "Task Force Bravo"
            elif houses >= 12:
                return "Task Force Alpha"
            elif houses >= 10:
                return "Fifth Alarm"
            elif houses >= 8:
                return "Fourth Alarm"
            elif houses >= 6:
                return "Third Alarm"
            elif houses >= 4:
                return "Second Alarm"
            elif houses >= 2:
                return "First Alarm"
        
        return None
    
    def analyze_message(self, message: str, sender: str = None) -> FireAlarmResponse:
        """Analyze a chat message using rule-based approach"""
        try:
            logger.info(f"Analyzing message: {message[:100]}...")
            
            # Extract information
            houses = self.extract_house_count(message)
            high_rise = self.detect_high_rise(message)
            area_scale = self.detect_area_scale(message)
            suggested_alarm = self.suggest_alarm_level(houses, high_rise, area_scale)
            
            result = FireAlarmResponse(
                houses=houses,
                high_rise=high_rise,
                area_scale=area_scale,
                suggested_alarm=suggested_alarm
            )
            
            logger.info(f"Analysis completed: {suggested_alarm}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing message: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to analyze message: {str(e)}")

# Initialize analyzer
analyzer = FreeFireAlarmAnalyzer()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Fire Department AI Analysis Service (FREE) is running",
        "timestamp": datetime.now().isoformat(),
        "cost": "FREE - No AI API costs!",
        "method": "Rule-based analysis"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "cost": "FREE",
        "method": "Rule-based analysis",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/analyze", response_model=FireAlarmResponse)
async def analyze_fire_message(chat_message: ChatMessage):
    """
    Analyze a fire department chat message using FREE rule-based analysis.
    No AI API costs - completely free to run!
    """
    try:
        result = analyzer.analyze_message(chat_message.message, chat_message.sender)
        return result
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-batch", response_model=list[FireAlarmResponse])
async def analyze_fire_messages_batch(chat_messages: list[ChatMessage]):
    """
    Analyze multiple fire department chat messages in batch - FREE!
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
