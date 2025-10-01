import openai
import os
from typing import Dict, List, Optional
import re
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ArticleSummarizer:
    def __init__(self):
        # Get API key with better error handling
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("⚠️  WARNING: OPENAI_API_KEY not found in environment variables")
            print("   Please run: python setup_api_key.py")
            self.openai_client = None
        else:
            print(f"✅ OpenAI API key loaded: {api_key[:20]}...")
            self.openai_client = openai.OpenAI(api_key=api_key)
    
    def _clean_content(self, content: str) -> str:
        """Clean and prepare content for summarization"""
        # Remove extra whitespace
        content = re.sub(r'\s+', ' ', content)
        # Remove special characters but keep punctuation
        content = re.sub(r'[^\w\s.,;:!?()-]', '', content)
        # Remove multiple periods
        content = re.sub(r'\.{2,}', '.', content)
        return content.strip()
    
    def _enhance_summary(self, summary: str, title: str, content: str) -> str:
        """Enhance a short summary with more context"""
        if len(summary) < 100:
            # Take first few meaningful sentences from content
            sentences = content.split('. ')
            additional_context = '. '.join(sentences[:2])
            return f"{summary} {additional_context}"
        return summary
    
    def extract_tags_enhanced(self, title: str, content: str) -> List[str]:
        """Enhanced tag extraction with better keyword detection"""
        text = (title + " " + content).lower()
        
        # Enhanced keyword categories
        keyword_categories = {
            "technology": ["ai", "artificial intelligence", "machine learning", "technology", "software", "programming", "development", "data science", "automation", "digital", "cybersecurity", "blockchain", "cloud computing"],
            "business": ["business", "startup", "finance", "marketing", "entrepreneurship", "investment", "strategy", "management", "leadership", "innovation", "growth", "market"],
            "education": ["education", "learning", "teaching", "academic", "research", "study", "curriculum", "pedagogy", "student", "university", "school"],
            "health": ["health", "medical", "healthcare", "medicine", "wellness", "fitness", "nutrition", "mental health", "therapy", "treatment"],
            "politics": ["politics", "government", "policy", "legislation", "democracy", "election", "political", "social", "justice", "rights"],
            "science": ["science", "research", "study", "experiment", "discovery", "innovation", "scientific", "analysis", "data", "evidence"],
            "environment": ["environment", "climate", "sustainability", "green", "renewable", "energy", "conservation", "ecology", "carbon"],
            "culture": ["culture", "society", "social", "community", "diversity", "inclusion", "identity", "heritage", "tradition"]
        }
        
        found_tags = []
        
        # Check each category
        for category, keywords in keyword_categories.items():
            for keyword in keywords:
                if keyword in text and category not in found_tags:
                    found_tags.append(category)
                    break
        
        # Extract specific terms from title
        title_words = title.lower().split()
        specific_terms = []
        for word in title_words:
            if len(word) > 4 and word not in ["about", "with", "from", "this", "that", "their", "there"]:
                specific_terms.append(word)
        
        # Combine category tags with specific terms
        all_tags = found_tags + specific_terms[:3]
        
        # Ensure we have meaningful tags
        if not all_tags:
            all_tags = ["article", "content"]
        
        return all_tags[:6]  # Return up to 6 tags
    
    def extract_tags_simple(self, title: str, content: str) -> List[str]:
        """Simple tag extraction fallback"""
        return self.extract_tags_enhanced(title, content)
        
    def summarize_and_extract_tags(self, title: str, content: str) -> Dict[str, any]:
        """
        Summarize article content and extract relevant tags using OpenAI
        Returns: {"summary": str, "tags": List[str]}
        """
        try:
            # Clean and prepare content
            cleaned_content = self._clean_content(content)
            
            # Enhanced prompt for better summarization
            prompt = f"""
            You are an expert content analyst. Please analyze this article and create a comprehensive summary.

            ARTICLE TITLE: {title}

            ARTICLE CONTENT:
            {cleaned_content[:6000]}

            INSTRUCTIONS:
            1. Create a detailed, well-structured summary (250-300 words) that captures:
               - Main arguments and key points
               - Important facts and data
               - Context and implications
               - Author's perspective or conclusions
            
            2. Extract 4-6 relevant tags that accurately categorize this content
               - Use specific, descriptive terms
               - Include both broad categories and specific topics
               - Avoid generic terms like "article" or "content"

            FORMAT YOUR RESPONSE EXACTLY AS FOLLOWS:
            SUMMARY:
            [Write your detailed summary here]

            TAGS:
            [tag1, tag2, tag3, tag4, tag5]
            """
            
            response = self.openai_client.chat.completions.create(
                model=os.getenv("GPT_MODEL", "gpt-4"),  # Use GPT-4 for better quality
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a professional content analyst specializing in creating high-quality summaries and accurate content categorization. Always provide detailed, insightful summaries that capture the essence and key details of the content."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,  # Increased for better summaries
                temperature=0.2,  # Lower temperature for more consistent quality
                top_p=0.9
            )
            
            response_content = response.choices[0].message.content
            
            # Parse the response
            summary, tags = self._parse_response(response_content)
            
            # Validate and enhance the summary
            if len(summary) < 100:
                summary = self._enhance_summary(summary, title, cleaned_content)
            
            return {
                "summary": summary,
                "tags": tags,
                "model_used": "gpt-4",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error in summarization: {str(e)}")
            
            # Check if it's an API key error
            if "401" in str(e) or "invalid_api_key" in str(e).lower():
                print("OpenAI API key is invalid. Using enhanced fallback summarization.")
                return {
                    "summary": self._enhanced_fallback_summary(title, content),
                    "tags": self.extract_tags_enhanced(title, content),
                    "model_used": "fallback_api_key_error",
                    "error": "Invalid OpenAI API key",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Enhanced fallback summary
            return {
                "summary": self._enhanced_fallback_summary(title, content),
                "tags": self.extract_tags_enhanced(title, content),
                "model_used": "fallback",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _parse_response(self, response: str) -> tuple[str, List[str]]:
        """Parse the GPT response to extract summary and tags"""
        try:
            # Split by SUMMARY and TAGS markers
            parts = response.split("TAGS:")
            
            if len(parts) == 2:
                summary_part = parts[0].replace("SUMMARY:", "").strip()
                tags_part = parts[1].strip()
                
                # Clean up summary (remove extra formatting)
                summary_lines = []
                for line in summary_part.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('[') and not line.endswith(']'):
                        summary_lines.append(line)
                
                summary = ' '.join(summary_lines)
                
                # Extract tags (handle both comma-separated and bracket formats)
                tags = []
                if tags_part.startswith('[') and tags_part.endswith(']'):
                    # Handle [tag1, tag2, tag3] format
                    tag_content = tags_part[1:-1]
                    tags = [tag.strip() for tag in tag_content.split(",")]
                else:
                    # Handle comma-separated format
                    tags = [tag.strip() for tag in tags_part.split(",")]
                
                # Clean tags
                tags = [tag for tag in tags if tag and len(tag) > 1 and tag.lower() not in ['article', 'content']]
                
                return summary, tags[:6]  # Limit to 6 tags
            else:
                # Enhanced fallback parsing
                lines = response.split("\n")
                summary_lines = []
                tags = []
                
                in_tags_section = False
                for line in lines:
                    line = line.strip()
                    if "TAGS:" in line.upper():
                        in_tags_section = True
                        # Extract tags from the same line if present
                        tag_part = line.split(":")[-1].strip()
                        if tag_part:
                            # Handle bracket format
                            if tag_part.startswith('[') and tag_part.endswith(']'):
                                tag_content = tag_part[1:-1]
                                tags.extend([t.strip() for t in tag_content.split(",")])
                            else:
                                tags.extend([t.strip() for t in tag_part.split(",")])
                    elif in_tags_section and line:
                        # Handle multi-line tags
                        if line.startswith('[') and line.endswith(']'):
                            tag_content = line[1:-1]
                            tags.extend([t.strip() for t in tag_content.split(",")])
                        else:
                            tags.extend([t.strip() for t in line.split(",")])
                    elif not in_tags_section and line:
                        if "SUMMARY:" not in line.upper() and not line.startswith('['):
                            summary_lines.append(line)
                
                summary = " ".join(summary_lines)
                tags = [tag for tag in tags if tag and len(tag) > 1 and tag.lower() not in ['article', 'content']]
                
                return summary, tags[:6]
                
        except Exception as e:
            print(f"Error parsing response: {str(e)}")
            return response[:500], ["article"]
    
    def _enhanced_fallback_summary(self, title: str, content: str) -> str:
        """Create an enhanced fallback summary if GPT fails"""
        # Clean content
        cleaned_content = self._clean_content(content)
        
        # Extract key sentences (longer sentences tend to be more informative)
        sentences = cleaned_content.split('. ')
        key_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 50 and len(sentence) < 200:  # Good sentence length
                key_sentences.append(sentence)
                if len(key_sentences) >= 4:  # Get 4 key sentences
                    break
        
        if not key_sentences:
            # Fallback to first few sentences
            key_sentences = sentences[:3]
        
        # Create structured summary
        summary = f"Article: {title}\n\n"
        summary += "Key Points:\n"
        for i, sentence in enumerate(key_sentences, 1):
            summary += f"{i}. {sentence}.\n"
        
        # Add content overview
        word_count = len(cleaned_content.split())
        summary += f"\nThis article contains approximately {word_count} words covering the topic of {title.lower()}."
        
        return summary
    
    def _fallback_summary(self, title: str, content: str) -> str:
        """Legacy fallback method"""
        return self._enhanced_fallback_summary(title, content)

# Global summarizer instance
summarizer = ArticleSummarizer() 