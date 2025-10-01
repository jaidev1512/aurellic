import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Plus, BookOpen, MessageCircle, Zap, Sparkles } from 'lucide-react';
import { apiService, Note, SummarizeResponse } from '../services/api.ts';
import NoteCard from '../components/NoteCard.tsx';
import ChatBox from '../components/ChatBox.tsx';
import Loader from '../components/Loader.tsx';

const HomePage: React.FC = () => {
  const [url, setUrl] = useState('');
  const [notes, setNotes] = useState<Note[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSummarizing, setIsSummarizing] = useState(false);
  const [loadingNotes, setLoadingNotes] = useState(true);
  const [error, setError] = useState('');

  // Load notes on component mount
  useEffect(() => {
    loadNotes();
  }, []);

  const loadNotes = async () => {
    try {
      setLoadingNotes(true);
      const fetchedNotes = await apiService.getAllNotes();
      setNotes(fetchedNotes);
    } catch (error) {
      console.error('Error loading notes:', error);
      setError('Failed to load notes');
    } finally {
      setLoadingNotes(false);
    }
  };

  const handleSummarize = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim() || isSummarizing) return;

    setIsSummarizing(true);
    setError('');

    try {
      const result: SummarizeResponse = await apiService.summarizeUrl(url.trim());
      
      // Add the new note to the list
      const newNote: Note = {
        id: result.id,
        title: result.title,
        url: result.url,
        summary: result.summary,
        tags: result.tags,
        created_at: result.created_at,
      };
      
      setNotes(prev => [newNote, ...prev]);
      setUrl('');
      
    } catch (error: any) {
      console.error('Error summarizing URL:', error);
      setError(error.response?.data?.detail || 'Failed to summarize URL. Please check the link and try again.');
    } finally {
      setIsSummarizing(false);
    }
  };

  const isValidUrl = (urlString: string) => {
    try {
      const url = new URL(urlString.startsWith('http') ? urlString : `https://${urlString}`);
      return url.protocol === 'http:' || url.protocol === 'https:';
    } catch {
      return false;
    }
  };

  return (
    <div className="flex flex-col gap-8 md:flex-row">
      {/* Main Content */}
      <div className="flex-1 space-y-8">
        {/* URL Input Section */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="dark-card p-8"
        >
          <div className="flex items-center space-x-4 mb-8">
            <motion.div 
              whileHover={{ scale: 1.1, rotate: 5 }}
              className="icon-container w-10 h-10"
            >
              <Plus className="w-5 h-5 text-indigo-400" />
            </motion.div>
            <div>
              <h2 className="text-xl font-semibold text-white">Add New Article</h2>
              <p className="text-sm text-gray-400">Transform any URL into searchable knowledge</p>
            </div>
          </div>
          
          <form onSubmit={handleSummarize} className="space-y-6">
            <div>
              <label htmlFor="url" className="block text-sm font-medium text-gray-300 mb-3">
                Paste Link
              </label>
              <input
                type="url"
                id="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://example.com/article"
                className="input-neon w-full"
                disabled={isSummarizing}
              />
              {error && (
                <motion.p 
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="mt-3 text-sm text-red-400"
                >
                  {error}
                </motion.p>
              )}
            </div>
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              type="submit"
              disabled={!url.trim() || !isValidUrl(url.trim()) || isSummarizing}
              className="btn-neon-primary w-full disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-3"
            >
              {isSummarizing ? (
                <>
                  <div className="loading-dots-dark">
                    <div></div>
                    <div></div>
                    <div></div>
                  </div>
                  <span>Processing...</span>
                </>
              ) : (
                <>
                  <Zap className="w-5 h-5" />
                  <span>Summarize</span>
                </>
              )}
            </motion.button>
          </form>
        </motion.div>

        {/* Notes Section */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
        >
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center space-x-4">
              <motion.div 
                whileHover={{ scale: 1.1 }}
                className="icon-container w-10 h-10"
              >
                <BookOpen className="w-5 h-5 text-indigo-400" />
              </motion.div>
              <div>
                <h2 className="text-xl font-semibold text-white">Your Notes</h2>
                <p className="text-sm text-gray-400">Your AI-powered knowledge base</p>
              </div>
            </div>
            <motion.div 
              whileHover={{ scale: 1.05 }}
              className="text-sm text-gray-400 bg-gray-800/50 px-4 py-2 rounded-full border border-gray-700"
            >
              {notes.length} {notes.length === 1 ? 'note' : 'notes'}
            </motion.div>
          </div>
          
          {loadingNotes ? (
            <div className="flex justify-center py-16">
              <Loader text="Loading your notes..." />
            </div>
          ) : notes.length === 0 ? (
            <motion.div 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="text-center py-20 dark-card"
            >
              <motion.div 
                animate={{ float: "y", transition: { duration: 3, repeat: Infinity, ease: "easeInOut" } }}
                className="flex items-center justify-center w-20 h-20 bg-gradient-to-br from-indigo-600/20 to-purple-600/20 rounded-full mx-auto mb-6 border border-indigo-500/30"
              >
                <BookOpen className="w-10 h-10 text-indigo-400" />
              </motion.div>
              <h3 className="text-xl font-medium text-white mb-3">No notes yet</h3>
              <p className="text-gray-400 max-w-md mx-auto mb-6">
                Get started by adding your first article link above. I'll transform it into searchable knowledge.
              </p>
              <motion.div
                animate={{ glow: true }}
                className="inline-flex items-center space-x-2 text-indigo-400"
              >
                <Sparkles className="w-4 h-4" />
                <span className="text-sm">Ready to begin your knowledge journey</span>
              </motion.div>
            </motion.div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {notes.map((note, index) => (
                <motion.div
                  key={note.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3, delay: index * 0.1 }}
                >
                  <NoteCard note={note} />
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>
      </div>

      {/* Chat Sidebar */}
      <div className="md:w-1/3">
        <motion.div 
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3, delay: 0.2 }}
          className="sticky top-8"
        >
          <div className="flex items-center space-x-4 mb-6">
            <motion.div 
              whileHover={{ scale: 1.1 }}
              className="icon-container w-10 h-10"
            >
              <MessageCircle className="w-5 h-5 text-green-400" />
            </motion.div>
            <div>
              <h3 className="text-lg font-semibold text-white">Ask Your Memory</h3>
              <p className="text-sm text-gray-400">Chat with your knowledge base</p>
            </div>
          </div>
          <ChatBox />
        </motion.div>
      </div>
    </div>
  );
};

export default HomePage; 