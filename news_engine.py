import feedparser
import logging
import random
import requests
import re
import database as db

logger = logging.getLogger(__name__)

class NewsEngine:
    def __init__(self):
        # Kaynak listesi (Türkçe spor haberleri)
        self.rss_feeds = {
            "BBC Spor": "https://www.bbc.com/turkce/topics/c7zp5795101t/rss.xml",
            "TRT Spor": "https://www.trtspor.com.tr/spor-haberleri.rss",
            "Yahoo Sports": "https://sports.yahoo.com/rss/",
            "ESPN": "https://www.espn.com/espn/rss/news"
        }
        self.seen_news = set()

    def _clean_xml(self, text):
        """XML için geçersiz olan karakterleri temizler."""
        if not text:
            return ""
        # HTML entities unescape
        import html
        text = html.unescape(text)
        # XML illegal characters range
        # We also remove some common XML breakages like multiple declarations or weird prefixes
        illegal_chars = re.compile(u'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x84\x86-\x9f\ud800-\udfff\ufdd0-\ufddf\ufffe\uffff]')
        clean = illegal_chars.sub('', text)
        # Ensure it starts with <?xml if present, or just remove leading whitespace
        clean = clean.strip()
        return clean

    def fetch_latest_news(self, source_name=None):
        """RSS feed'den en güncel haberleri çeker."""
        if source_name and source_name in self.rss_feeds:
            feeds = {source_name: self.rss_feeds[source_name]}
        else:
            feeds = self.rss_feeds

        news_items = []
        for name, url in feeds.items():
            try:
                logger.info(f"{name} kaynağından haberler çekiliyor...")
                
                # Raw fetch to handle encoding and SSL issues
                response = requests.get(url, timeout=10, verify=False, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                response.encoding = response.apparent_encoding # Assist with encoding
                
                clean_text = self._clean_xml(response.text)
                feed = feedparser.parse(clean_text)
                
                if feed.bozo:
                    logger.warning(f"{name} feed parsing uyarısı: {feed.bozo_exception}")

                for entry in feed.entries[:10]: # Her kaynaktan son 10 haber
                    item = {
                        "title": entry.get("title", ""),
                        "summary": entry.get("summary", ""),
                        "link": entry.get("link", ""),
                        "source": name,
                        "published": entry.get("published", ""),
                        "image": self._extract_image(entry)
                    }
                    if item["title"] and not db.is_news_shared(item["title"]):
                        news_items.append(item)
            except Exception as e:
                logger.error(f"{name} haber çekme hatası: {e}")

        # Karıştır ve dön
        random.shuffle(news_items)
        return news_items

    def _extract_image(self, entry):
        """Entry içinden görsel linkini bulur."""
        # 1. Media:content
        if 'media_content' in entry:
            for media in entry.media_content:
                if 'url' in media:
                    return media['url']
        
        # 2. Enclosure
        if 'enclosures' in entry:
            for enc in entry.enclosures:
                if 'type' in enc and 'image' in enc['type']:
                    return enc['url']
                elif 'url' in enc and ('.jpg' in enc['url'] or '.png' in enc['url']):
                    return enc['url']
        
        # 3. Summary/Description içindeki <img> tagi
        summary = entry.get('summary', '') or entry.get('description', '')
        img_match = re.search(r'<img[^>]+src="([^">]+)"', summary)
        if img_match:
            return img_match.group(1)
            
        return None

    def get_news_to_tweet(self):
        """Henüz paylaşılmamış bir haber seçer."""
        items = self.fetch_latest_news()
        if not items:
            return None
        
        for item in items:
            if not db.is_news_shared(item["title"]):
                return item
        return None

    def mark_as_seen(self, title, link=""):
        """Haberi paylaşıldı olarak işaretle."""
        db.save_shared_news(title, link)
