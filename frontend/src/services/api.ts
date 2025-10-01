import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface Note {
  id: string;
  title: string;
  url: string;
  summary: string;
  tags: string[];
  created_at: string;
}

export interface ChatMessage {
  query: string;
}

export interface ChatResponse {
  answer: string;
  sources: Note[];
}

export interface SummarizeRequest {
  url: string;
}

export interface SummarizeResponse {
  id: string;
  title: string;
  summary: string;
  tags: string[];
  url: string;
  created_at: string;
}

export const apiService = {
  // Notes
  async getAllNotes(): Promise<Note[]> {
    const response = await api.get('/notes');
    return response.data;
  },

  async getNote(id: string): Promise<Note> {
    const response = await api.get(`/notes/${id}`);
    return response.data;
  },

  // Summarize
  async summarizeUrl(url: string): Promise<SummarizeResponse> {
    const response = await api.post('/summarize', { url });
    return response.data;
  },

  // Chat
  async chatWithMemory(query: string): Promise<ChatResponse> {
    const response = await api.post('/chat', { query });
    return response.data;
  },

  // Test endpoints
  async testScrape(url: string): Promise<any> {
    const response = await api.get(`/test-scrape?url=${encodeURIComponent(url)}`);
    return response.data;
  },

  async testChat(): Promise<any> {
    const response = await api.get('/chat/test');
    return response.data;
  }
}; 