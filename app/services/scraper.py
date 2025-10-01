import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
import io
from typing import Optional, Dict
from app.utils.clean_html import clean_html, extract_readable_content

# PDF processing imports
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from pypdf import PdfReader
    MODERN_PDF_AVAILABLE = True
except ImportError:
    MODERN_PDF_AVAILABLE = False

class WebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def scrape_article(self, url: str) -> Optional[Dict[str, str]]:
        """
        Scrape article content from URL (supports HTML and PDF)
        Returns: {"title": str, "content": str, "url": str}
        """
        try:
            # Validate URL
            parsed_url = urlparse(url)
            if not parsed_url.scheme:
                url = "https://" + url
            
            response = self.session.get(url, timeout=30)  # Increased timeout for PDFs
            response.raise_for_status()
            
            # Check if it's a PDF
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' in content_type or url.lower().endswith('.pdf'):
                return self._process_pdf(response.content, url)
            else:
                return self._process_html(response.content, url)
            
        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            return None

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract article title from various sources"""
        # Try different title selectors in order of preference
        title_selectors = [
            'h1',
            'title',
            '[property="og:title"]',
            '[name="twitter:title"]',
            '.article-title',
            '.post-title',
            '.entry-title'
        ]
        
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text(strip=True)
                if title:
                    # Clean up title
                    title = re.sub(r'\s+', ' ', title)
                    return title[:200]  # Limit title length
        
        return "Untitled Article"

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main article content"""
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'form']):
            element.decompose()
        
        # Try common article content selectors
        content_selectors = [
            'article',
            '[role="main"]',
            '.post-content',
            '.article-content',
            '.entry-content',
            '.content',
            'main',
            '.post-body'
        ]
        
        best_content = ""
        
        for selector in content_selectors:
            elements = soup.select(selector)
            for element in elements:
                content = self._clean_text(element.get_text())
                if len(content) > len(best_content):
                    best_content = content
        
        # If no content found with selectors, try to find the longest text block
        if not best_content:
            all_paragraphs = soup.find_all(['p', 'div'])
            all_text = ""
            for p in all_paragraphs:
                text = self._clean_text(p.get_text())
                if len(text) > 50:  # Only consider substantial paragraphs
                    all_text += text + "\n\n"
            
            best_content = all_text.strip()
        
        return best_content[:10000]  # Limit content length

    def _process_html(self, content: bytes, url: str) -> Optional[Dict[str, str]]:
        """Process HTML content"""
        soup = BeautifulSoup(content, 'html.parser')
        
        # Extract title
        title = self._extract_title(soup)
        
        # Extract main content
        content_text = self._extract_content(soup)
        
        if not content_text:
            return None
            
        return {
            "title": title,
            "content": content_text,
            "url": url
        }
    
    def _process_pdf(self, content: bytes, url: str) -> Optional[Dict[str, str]]:
        """Process PDF content"""
        try:
            # Try modern pypdf first
            if MODERN_PDF_AVAILABLE:
                return self._process_pdf_modern(content, url)
            # Fallback to PyPDF2
            elif PDF_AVAILABLE:
                return self._process_pdf_legacy(content, url)
            else:
                print("No PDF processing libraries available")
                return None
        except Exception as e:
            print(f"Error processing PDF: {str(e)}")
            return None
    
    def _process_pdf_modern(self, content: bytes, url: str) -> Optional[Dict[str, str]]:
        """Process PDF using modern pypdf library"""
        try:
            pdf_file = io.BytesIO(content)
            reader = PdfReader(pdf_file)
            
            # Extract title from metadata or filename
            title = self._extract_pdf_title(reader, url)
            
            # Extract text from all pages
            text_content = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content += page_text + "\n\n"
            
            if not text_content.strip():
                return None
            
            # Clean the text
            cleaned_content = self._clean_text(text_content)
            
            return {
                "title": title,
                "content": cleaned_content[:15000],  # Limit PDF content length
                "url": url
            }
        except Exception as e:
            print(f"Error with modern PDF processing: {str(e)}")
            return None
    
    def _process_pdf_legacy(self, content: bytes, url: str) -> Optional[Dict[str, str]]:
        """Process PDF using legacy PyPDF2 library"""
        try:
            pdf_file = io.BytesIO(content)
            reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract title from metadata or filename
            title = self._extract_pdf_title_legacy(reader, url)
            
            # Extract text from all pages
            text_content = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content += page_text + "\n\n"
            
            if not text_content.strip():
                return None
            
            # Clean the text
            cleaned_content = self._clean_text(text_content)
            
            return {
                "title": title,
                "content": cleaned_content[:15000],  # Limit PDF content length
                "url": url
            }
        except Exception as e:
            print(f"Error with legacy PDF processing: {str(e)}")
            return None
    
    def _extract_pdf_title(self, reader, url: str) -> str:
        """Extract title from PDF metadata or URL"""
        try:
            # Try to get title from metadata
            if reader.metadata and reader.metadata.get('/Title'):
                title = reader.metadata['/Title']
                if title:
                    return str(title)[:200]
        except:
            pass
        
        # Fallback to filename
        return self._extract_title_from_url(url)
    
    def _extract_pdf_title_legacy(self, reader, url: str) -> str:
        """Extract title from PDF metadata or URL (legacy PyPDF2)"""
        try:
            # Try to get title from metadata
            if reader.metadata and reader.metadata.get('/Title'):
                title = reader.metadata['/Title']
                if title:
                    return str(title)[:200]
        except:
            pass
        
        # Fallback to filename
        return self._extract_title_from_url(url)
    
    def _extract_title_from_url(self, url: str) -> str:
        """Extract title from URL filename"""
        try:
            filename = url.split('/')[-1]
            # Remove file extension
            title = filename.rsplit('.', 1)[0]
            # Replace underscores and hyphens with spaces
            title = title.replace('_', ' ').replace('-', ' ')
            # Clean up
            title = re.sub(r'\s+', ' ', title).strip()
            return title[:200] if title else "PDF Document"
        except:
            return "PDF Document"

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,;:!?()-]', '', text)
        return text.strip()

# Global scraper instance
scraper = WebScraper() 