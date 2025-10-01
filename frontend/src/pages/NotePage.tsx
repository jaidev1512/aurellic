import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, ExternalLink, Calendar, Tag, MessageCircle, FileText, Sparkles } from 'lucide-react';
import { apiService, Note } from '../services/api.ts';
import ChatBox from '../components/ChatBox.tsx';
import Loader from '../components/Loader.tsx';

const NotePage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [note, setNote] = useState<Note | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (id) {
      loadNote(id);
    }
  }, [id]);

  const loadNote = async (noteId: string) => {
    try {
      setLoading(true);
      const fetchedNote = await apiService.getNote(noteId);
      setNote(fetchedNote);
    } catch (error) {
      console.error('Error loading note:', error);
      setError('Failed to load note');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  if (loading) {
    return (
      <div className="flex justify-center py-16">
        <Loader text="Loading note..." />
      </div>
    );
  }

  if (error || !note) {
    return (
      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="text-center py-20"
      >
        <div className="max-w-md mx-auto">
          <motion.div 
            animate={{ float: "y", transition: { duration: 3, repeat: Infinity, ease: "easeInOut" } }}
            className="flex items-center justify-center w-20 h-20 bg-gradient-to-br from-red-600/20 to-pink-600/20 rounded-full mx-auto mb-6 border border-red-500/30"
          >
            <FileText className="w-10 h-10 text-red-400" />
          </motion.div>
          <h3 className="text-xl font-medium text-white mb-3">Note not found</h3>
          <p className="text-gray-400 mb-8">
            The note you're looking for doesn't exist or has been removed.
          </p>
          <Link to="/" className="btn-neon-primary inline-flex items-center">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Home
          </Link>
        </div>
      </motion.div>
    );
  }

  return (
    <div className="flex flex-col gap-8 md:flex-row">
      {/* Note Content */}
      <div className="flex-1 space-y-8">
        {/* Back Navigation */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <Link to="/" className="inline-flex items-center text-sm font-medium text-gray-400 hover:text-white transition-colors">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to notes
          </Link>
        </motion.div>

        {/* Note Header */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
          className="dark-card p-8"
        >
          <div className="space-y-6">
            <h1 className="text-3xl font-bold text-white leading-tight">{note.title}</h1>
            
            <div className="flex flex-wrap gap-3">
              {note.tags.map((tag, index) => (
                <motion.span
                  key={index}
                  whileHover={{ scale: 1.05 }}
                  className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-gray-800/80 text-gray-300 border border-gray-700"
                >
                  <Tag className="w-3 h-3 mr-1 text-indigo-400" />
                  {tag}
                </motion.span>
              ))}
            </div>

            <div className="flex items-center justify-between text-sm text-gray-400 pt-4 border-t border-gray-800">
              <div className="flex items-center space-x-2">
                <ExternalLink className="w-4 h-4 text-gray-500" />
                <a
                  href={note.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-indigo-400 hover:text-indigo-300 hover:underline font-medium transition-colors"
                >
                  {new URL(note.url).hostname}
                </a>
              </div>
              <div className="flex items-center space-x-1 text-gray-500">
                <Calendar className="w-4 h-4" />
                <time dateTime={note.created_at}>
                  {formatDate(note.created_at)}
                </time>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Note Summary */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.2 }}
          className="dark-card p-8"
        >
          <div className="flex items-center space-x-4 mb-6">
            <motion.div 
              whileHover={{ scale: 1.1 }}
              className="icon-container w-10 h-10"
            >
              <FileText className="w-5 h-5 text-indigo-400" />
            </motion.div>
            <div>
              <h2 className="text-xl font-semibold text-white">Summary</h2>
              <p className="text-sm text-gray-400">AI-generated insights</p>
            </div>
          </div>
          <div className="prose prose-gray max-w-none">
            <p className="text-gray-300 leading-relaxed whitespace-pre-wrap text-base">
              {note.summary}
            </p>
          </div>
        </motion.div>

        {/* Actions */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.3 }}
          className="dark-card p-8"
        >
          <h3 className="text-lg font-semibold text-white mb-6">Actions</h3>
          <div className="flex flex-wrap gap-4">
            <motion.a
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              href={note.url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn-neon-primary inline-flex items-center"
            >
              <ExternalLink className="w-4 h-4 mr-2" />
              Read Original
            </motion.a>
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => {
                const chatInput = document.querySelector('#chat-input') as HTMLInputElement;
                if (chatInput) {
                  chatInput.value = `Tell me more about "${note.title}"`;
                  chatInput.focus();
                }
              }}
              className="btn-neon-secondary inline-flex items-center"
            >
              <MessageCircle className="w-4 h-4 mr-2" />
              Ask about this note
            </motion.button>
          </div>
        </motion.div>
      </div>

      {/* Chat Sidebar */}
      <div className="md:w-1/3">
        <motion.div 
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3, delay: 0.4 }}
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

export default NotePage; 