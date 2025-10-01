# Aurelic - AI-Native Note-Taking App

A "Perplexity for Note-taking" tool where users can paste links that get automatically summarized, stored, embedded, and retrieved via a chatbot interface using Retrieval-Augmented Generation (RAG).

## 🚀 Features

- **Smart Summarization**: Paste any article URL and get AI-powered summaries
- **Memory Chat**: Ask questions about your saved notes using RAG
- **Auto-Tagging**: AI extracts relevant tags from articles
- **Vector Search**: Find similar content using semantic embeddings
- **Hybrid AI**: Use both OpenAI and Hugging Face models with automatic fallbacks
- **Cost Optimization**: Free Hugging Face models with OpenAI quality fallbacks
- **Beautiful UI**: Modern React interface with Tailwind CSS

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with Python
- **Database**: SQLite (upgradeable to PostgreSQL)
- **Vector Store**: Chroma (local for MVP)
- **AI Models**: 
  - OpenAI GPT-3.5-turbo + Hugging Face BART for summarization
  - OpenAI text-embedding-3-small + Hugging Face sentence-transformers for embeddings
  - Automatic fallback between services
- **Web Scraping**: Custom scraper with BeautifulSoup

### Frontend (React)
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS
- **Routing**: React Router v6
- **API Client**: Axios

## 📦 Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- OpenAI API Key
- Hugging Face API Token (free)

### Backend Setup

1. Navigate to the project root:
```bash
cd Aurelic
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Create .env file with both API keys
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
echo "HUGGINGFACE_API_TOKEN=your_hf_token_here" >> .env
```

4. Run the backend server:
```bash
cd app
python main.py
```

The API will be available at http://localhost:8000

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The app will be available at http://localhost:3000

## 🔧 API Endpoints

### Core Endpoints

- `POST /api/summarize` - Summarize and save a URL
- `POST /api/chat` - Chat with your memory using RAG
- `GET /api/notes` - Get all saved notes
- `GET /api/notes/{id}` - Get a specific note

### Configuration Endpoints

- `GET /api/config` - Get current AI service configuration
- `POST /api/config/cost-optimized` - Enable cost-optimized mode (Hugging Face)
- `POST /api/config/quality-optimized` - Enable quality-optimized mode (OpenAI)
- `POST /api/config/embeddings/openai` - Switch embeddings to OpenAI
- `POST /api/config/summarization/huggingface` - Switch summarization to Hugging Face

### Example Usage

**Summarize a URL:**
```bash
curl -X POST "http://localhost:8000/api/summarize" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/article"}'
```

**Chat with memory:**
```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the main trends in AI?"}'
```

## 🎯 Usage

1. **Add Articles**: Paste any article URL in the input box and click "Summarize"
2. **Browse Notes**: View all your saved summaries on the homepage
3. **Chat**: Use the "Ask Your Memory" sidebar to query your notes
4. **Explore**: Click on any note to view the full summary and source

## 🧠 How It Works

1. **URL Processing**: Article content is scraped and cleaned
2. **AI Summarization**: GPT-3.5 creates concise summaries and extracts tags
3. **Vector Embedding**: Content is converted to embeddings using OpenAI
4. **Storage**: Notes saved to SQLite, embeddings to Chroma vector database
5. **RAG Retrieval**: Chat queries find similar notes and generate contextual responses

## 🛠️ Development

### Project Structure
```
Aurelic/
├── app/                    # FastAPI backend
│   ├── main.py            # Main application
│   ├── routes/            # API routes
│   ├── services/          # Business logic
│   ├── db/                # Database models and operations
│   └── utils/             # Utility functions
├── frontend/              # React frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   └── services/      # API client
│   └── public/            # Static assets
└── requirements.txt       # Python dependencies
```

### Running Tests

Backend tests:
```bash
cd app
python -m pytest
```

### Environment Variables

Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
HUGGINGFACE_API_TOKEN=your_hf_token_here
```

**Default Configuration**: Cost-optimized (Hugging Face for embeddings/summarization, OpenAI for chat)

## 🚀 Deployment

### Backend (Railway/Render)
1. Connect your repository
2. Set environment variables
3. Deploy with automatic builds

### Frontend (Vercel/Netlify)
1. Connect your repository
2. Set build command: `npm run build`
3. Set publish directory: `build`

## 🔮 Future Features

- [ ] YouTube video summarization
- [ ] PDF document processing
- [ ] Memory graph visualization
- [ ] Obsidian/Notion integration
- [ ] User authentication (Clerk/Supabase)
- [ ] Multi-user support
- [ ] Advanced search filters
- [ ] Export functionality

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

If you encounter issues:
1. Check the console logs for errors
2. Ensure your OpenAI API key is valid
3. Verify all dependencies are installed
4. Open an issue on GitHub

---

Built with ❤️ using AI-first principles 