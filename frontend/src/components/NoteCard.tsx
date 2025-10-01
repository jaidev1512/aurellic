import React from 'react';
import { motion } from 'framer-motion';
import { Link, ExternalLink, Calendar, Tag, Sparkles } from 'lucide-react';
import { Note } from '../services/api.ts';

interface NoteCardProps {
  note: Note;
}

const NoteCard: React.FC<NoteCardProps> = ({ note }) => {
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

  const truncateSummary = (summary: string, maxLength: number = 200) => {
    if (summary.length <= maxLength) return summary;
    return summary.substring(0, maxLength).trim() + '...';
  };

  return (
    <motion.div 
      whileHover={{ y: -4, scale: 1.02 }}
      className="dark-card-hover p-6 group cursor-pointer"
    >
      <div className="flex flex-col h-full">
        <div className="flex-1">
          <Link to={`/note/${note.id}`} className="block">
            <motion.h3 
              whileHover={{ color: "#6366f1" }}
              className="text-lg font-semibold text-indigo-400 hover:text-indigo-300 cursor-pointer mb-3 line-clamp-2 group-hover:text-indigo-300 transition-colors"
            >
              {note.title}
            </motion.h3>
            <p className="text-sm text-gray-300 mt-2 leading-relaxed mb-4">
              {truncateSummary(note.summary)}
            </p>
          </Link>
          
          <div className="flex flex-wrap gap-2 mb-4">
            {note.tags.slice(0, 3).map((tag, index) => (
              <motion.span
                key={index}
                whileHover={{ scale: 1.05 }}
                className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-800/80 text-gray-300 border border-gray-700"
              >
                <Tag className="w-3 h-3 mr-1 text-indigo-400" />
                {tag}
              </motion.span>
            ))}
            {note.tags.length > 3 && (
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-800/80 text-gray-400 border border-gray-700">
                +{note.tags.length - 3} more
              </span>
            )}
          </div>
        </div>
        
        <div className="flex items-center justify-between text-sm text-gray-400 pt-4 border-t border-gray-800">
          <div className="flex items-center space-x-2">
            <ExternalLink className="w-4 h-4 text-gray-500" />
            <a
              href={note.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-indigo-400 hover:text-indigo-300 truncate max-w-xs font-medium transition-colors"
            >
              {new URL(note.url).hostname}
            </a>
          </div>
          <div className="flex items-center space-x-1 text-gray-500">
            <Calendar className="w-4 h-4" />
            <time dateTime={note.created_at} className="flex-shrink-0">
              {formatDate(note.created_at)}
            </time>
          </div>
        </div>
        
        <motion.div 
          initial={{ opacity: 0 }}
          whileHover={{ opacity: 1 }}
          className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity"
        >
          <Sparkles className="w-4 h-4 text-indigo-400" />
        </motion.div>
      </div>
    </motion.div>
  );
};

export default NoteCard; 