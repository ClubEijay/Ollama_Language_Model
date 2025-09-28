# Fire Department AI Analysis Service

An AI-powered API service that analyzes fire department chat messages and suggests appropriate fire alarm levels using Ollama language models.

## Features

- **AI-Powered Analysis**: Uses Ollama language models to analyze fire department communications
- **Structured Output**: Returns JSON responses with structured fire incident data
- **Fire Alarm Mapping**: Automatically suggests appropriate alarm levels based on incident severity
- **Batch Processing**: Supports both single message and batch analysis
- **Docker Support**: Easy deployment with Docker and Docker Compose
- **Health Monitoring**: Built-in health checks and logging

## Fire Alarm Levels

The service maps fire incidents to appropriate alarm levels:

- **First Alarm**: 2–3 houses
- **Second Alarm**: 4–5 houses
- **Third Alarm**: 6–7 houses OR high-rise affected
- **Fourth Alarm**: 8–9 houses OR high-rise affected
- **Fifth Alarm**: 10–11 houses OR high-rise affected
- **Task Force Alpha**: ~12 houses
- **Task Force Bravo**: ~15 houses
- **Task Force Charlie**: Fire affecting significant part of area
- **Task Force Delta Echo Hotel India**: Fire affecting significant part of area
- **General Alarm**: Fire affecting major part of area

## Quick Start

### Option 1: Docker Compose (Recommended)

1. **Clone and navigate to the project directory**
   ```bash
   cd Ollama_LanguageModel
   ```

2. **Start the services**
   ```bash
   docker-compose up -d
   ```

3. **Pull and set up a language model in Ollama**
   ```bash
   # Access the Ollama container
   docker exec -it ollama_languagemodel_ollama_1 ollama pull llama2
   # Or use a different model like:
   # docker exec -it ollama_languagemodel_ollama_1 ollama pull mistral
   ```

4. **Test the service**
   ```bash
   python test_api.py
   ```

### Option 2: Manual Setup

1. **Install Ollama**
   - Download and install from [https://ollama.ai](https://ollama.ai)
   - Pull a language model: `ollama pull llama2`

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the service**
   ```bash
   python main.py
   ```

4. **Test the service**
   ```bash
   python test_api.py
   ```

## API Endpoints

### Health Check
```http
GET /health
```
Returns service health status and Ollama connectivity.

### Analyze Single Message
```http
POST /analyze
Content-Type: application/json

{
  "message": "Fire reported at 123 Main Street, 3 houses affected",
  "sender": "Station 1"
}
```

**Response:**
```json
{
  "houses": 3,
  "high_rise": false,
  "area_scale": "none",
  "suggested_alarm": "First Alarm"
}
```

### Analyze Batch Messages
```http
POST /analyze-batch
Content-Type: application/json

[
  {
    "message": "Small fire at 456 Oak Street, 2 houses affected",
    "sender": "Station 2"
  },
  {
    "message": "High-rise building on fire, 20+ floors affected",
    "sender": "Command Center"
  }
]
```

## Configuration

### Environment Variables

Create a `.env` file (copy from `env.example`):

```bash
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Logging
LOG_LEVEL=INFO
```

### Supported Ollama Models

The service works with any Ollama model, but recommended models include:
- `llama2` (default)
- `mistral`
- `codellama`
- `phi`

## Usage Examples

### Python Client Example

```python
import requests

# Analyze a single message
response = requests.post("http://localhost:8000/analyze", json={
    "message": "Large fire spreading rapidly, affecting 8 houses and a 15-story apartment building",
    "sender": "Command Center"
})

result = response.json()
print(f"Suggested alarm: {result['suggested_alarm']}")
print(f"Houses affected: {result['houses']}")
print(f"High-rise affected: {result['high_rise']}")
```

### cURL Example

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Fire reported at 123 Main Street, 3 houses affected",
    "sender": "Station 1"
  }'
```

## Integration with Chat Systems

This API is designed to integrate with existing fire department chat systems. The service:

1. **Receives chat messages** from your chat system
2. **Analyzes fire-related content** using AI
3. **Returns structured data** about the incident
4. **Suggests alarm level changes** based on severity

### Integration Flow

```
Chat System → Fire AI Service → Alarm Level Suggestion → Your System
```

## Development

### Running Tests

```bash
python test_api.py
```

### Logs

The service provides detailed logging for monitoring and debugging:

```bash
# View logs in Docker
docker-compose logs -f fire-ai-service

# View Ollama logs
docker-compose logs -f ollama
```

### Customizing the AI Prompt

The AI analysis prompt can be customized in `main.py` in the `create_analysis_prompt` method to better suit your specific fire department's terminology and procedures.

## Troubleshooting

### Common Issues

1. **Ollama not responding**
   - Ensure Ollama is running: `docker-compose ps`
   - Check Ollama logs: `docker-compose logs ollama`
   - Verify model is pulled: `docker exec -it <ollama_container> ollama list`

2. **Service not starting**
   - Check port availability (8000, 11434)
   - Verify Docker is running
   - Check service logs: `docker-compose logs fire-ai-service`

3. **AI responses not accurate**
   - Try a different model: `ollama pull mistral`
   - Update the model in your environment variables
   - Check the prompt in `main.py`

### Health Check

Visit `http://localhost:8000/health` to verify service status.

## License

This project is open source and available under the MIT License.

## Support

For issues and questions, please check the logs and ensure Ollama is properly configured with a compatible language model.

