# Hybrid AI Services in Aurelic

Aurelic supports both OpenAI and Hugging Face models for cost-effective AI operations.

## Configuration

API keys in `.env`:
- OPENAI_API_KEY=sk-proj-...
- HUGGINGFACE_API_TOKEN=hf_...

## Service Options

### Embeddings
- OpenAI: text-embedding-3-small (1536 dim, high quality)
- Hugging Face: all-MiniLM-L6-v2 (384 dim, free)

### Summarization  
- OpenAI: gpt-3.5-turbo (excellent quality)
- Hugging Face: facebook/bart-large-cnn (good quality, free)

### Chat
- OpenAI: gpt-3.5-turbo (superior quality)
- Hugging Face: microsoft/DialoGPT-medium (basic, free)

## Default Setup (Cost-Optimized)
- Embeddings: Hugging Face
- Summarization: Hugging Face
- Chat: OpenAI

## API Endpoints

Check config: GET /api/config
Cost mode: POST /api/config/cost-optimized
Quality mode: POST /api/config/quality-optimized

## Benefits
- Cost savings with Hugging Face
- Quality assurance with OpenAI fallbacks
- Flexible configuration per service 