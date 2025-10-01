import re
from bs4 import BeautifulSoup
from typing import Optional

def clean_html(html_content: str) -> Optional[str]:
    """
    Strip HTML tags, scripts, ads, and other unwanted content
    Returns clean text content or None if cleaning fails
    """
    try:
        if not html_content:
            return None
            
        # Parse HTML with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove unwanted elements
        unwanted_tags = [
            'script', 'style', 'nav', 'header', 'footer', 'aside', 
            'form', 'iframe', 'noscript', 'meta', 'link', 'title'
        ]
        
        for tag in unwanted_tags:
            for element in soup.find_all(tag):
                element.decompose()
        
        # Remove elements with common ad/navigation classes and IDs
        unwanted_selectors = [
            '[class*="nav"]', '[class*="menu"]', '[class*="sidebar"]',
            '[class*="ad"]', '[class*="advertisement"]', '[class*="banner"]',
            '[class*="social"]', '[class*="share"]', '[class*="comment"]',
            '[id*="nav"]', '[id*="menu"]', '[id*="sidebar"]',
            '[id*="ad"]', '[id*="advertisement"]', '[id*="banner"]'
        ]
        
        for selector in unwanted_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up whitespace and special characters
        text = clean_text(text)
        
        return text if len(text.strip()) > 50 else None
        
    except Exception as e:
        print(f"Error cleaning HTML: {str(e)}")
        return None

def clean_text(text: str) -> str:
    """
    Clean and normalize text content
    """
    if not text:
        return ""
    
    # Replace multiple whitespace with single space
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,;:!?()"-]', '', text)
    
    # Remove extra newlines and spaces
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text

def extract_readable_content(html_content: str) -> Optional[str]:
    """
    Extract the most readable content from HTML (main article content)
    """
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Try common article content selectors in order of preference
        content_selectors = [
            'article',
            '[role="main"]',
            '.post-content',
            '.article-content', 
            '.entry-content',
            '.content',
            'main',
            '.post-body',
            '.story-content'
        ]
        
        best_content = ""
        
        for selector in content_selectors:
            elements = soup.select(selector)
            for element in elements:
                content = clean_html(str(element))
                if content and len(content) > len(best_content):
                    best_content = content
        
        # If no specific content area found, clean the entire body
        if not best_content:
            body = soup.find('body')
            if body:
                best_content = clean_html(str(body))
        
        return best_content if best_content and len(best_content.strip()) > 100 else None
        
    except Exception as e:
        print(f"Error extracting readable content: {str(e)}")
        return None 