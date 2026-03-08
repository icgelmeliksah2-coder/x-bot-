"""
Kanaks X Bot - AI Engine Module
Google Gemini API entegrasyonu ile akıllı tweet ve yanıt üretimi.
"""
import os
import google.generativeai as genai
import logging

logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.enabled = False
        if api_key:
            try:
                genai.configure(api_key=api_key)
                # 'gemini-1.5-flash' bulunamadığı için 'gemini-2.0-flash' modeline geçildi.
                self.model = genai.GenerativeModel('gemini-2.0-flash')
                self.enabled = True
                logger.info("AI Motoru (Gemini 2.0-Flash) başarıyla başlatıldı.")
            except Exception as e:
                logger.error(f"AI Motoru başlatılamadı: {e}")

    def _validate_tweet(self, text: str) -> bool:
        """Tweet kalitesini kontrol eder. Çok kısa veya anlamsızsa False döner."""
        if not text or len(text.strip()) < 10:
            return False
        # Boş şablon kontrolü
        if "entry)" in text and "·" in text and len(text) < 40:
            return False
        return True

    def generate_reply(self, tweet_content: str, persona: str = "friendly growth hacker") -> str:
        """Tweet içeriğine uygun, etkileşim artırıcı bir yanıt üretir."""
        if not self.enabled:
            return ""
        
        prompt = (
            f"Sen bir Twitter (X) büyüme uzmanısın. Şu tweet'e çok kısa (en fazla 20 kelime), "
            f"doğal, ilgi çekici ve geri takip (#gt) sinyali veren bir yanıt yaz. "
            f"Yanıt Türkçe olsun. Hashtagleri abartma. \n\nTweet: {tweet_content}"
        )
        
        try:
            response = self.model.generate_content(prompt)
            res_text = response.text.strip().replace('"', '')
            return res_text if self._validate_tweet(res_text) else ""
        except Exception as e:
            logger.error(f"AI Yanıt üretme hatası: {e}")
            return ""

    def generate_viral_tweet(self, topic: str = "teknoloji ve büyüme") -> str:
        """Belirli bir konuda viral potansiyeli yüksek bir tweet üretir."""
        if not self.enabled:
            return ""

        prompt = (
            f"X (Twitter) için '{topic}' konusunda viral olabilecek, merak uyandıran bir tweet yaz. "
            f"Mutlaka geri takip (#gt #takip) çağrısı içersin ama çok doğal dursun. "
            f"Kısa ve öz olsun. Türkçe olsun."
        )

        try:
            response = self.model.generate_content(prompt)
            res_text = response.text.strip().replace('"', '')
            return res_text if self._validate_tweet(res_text) else ""
        except Exception as e:
            logger.error(f"AI Tweet üretme hatası: {e}")
            return ""

    def generate_eksi_tweet(self, baslik: str, entry_sayisi: int, link: str = "") -> str:
        """Ekşi Sözlük ruhuyla (alaycı, merak uyandırıcı) tweet üretir."""
        if not self.enabled:
            return f"Sözlükte bugün neler oluyor? 🔥 {baslik} ({entry_sayisi} entry) {link}"

        prompt = (
            "Sen profesyonel bir sosyal medya içerik üreticisisin ve 'Ekşi Sözlük Gündem Botu' için tweet metinleri hazırlıyorsun.\n\n"
            f"Girdi: Başlık: '{baslik}', Entry Sayısı: {entry_sayisi}\n"
            "Görev: Bu başlığı X (Twitter) kitlesinin ilgisini çekecek, hafif merak uyandıran, bazen hafif alaycı veya 'neler oluyor orada?' dedirten bir dille tweet'e dönüştür.\n\n"
            "Kurallar:\n"
            "1. Ekşi Sözlük jargonunu (debe, şükela, başlık, entry) yerinde kullan.\n"
            "2. Mutlaka uygun emoji kullan (🔥, 💬, 🧐).\n"
            f"3. Linki en sona ekle: {link}\n"
            "4. Karakter sınırını (280) asla aşma.\n\n"
            "Örnek Tarz: 'Sözlük ahalisi yine bir konuya kilitlenmiş durumda. 📌 {baslik} başlığına bugün tam {entry_sayisi} entry girildi. Bakalım ne fırtınalar kopuyor...'\n"
            "Yanıt sadece tweet metni olsun."
        )

        try:
            response = self.model.generate_content(prompt)
            res_text = response.text.strip().replace('"', '')
            if self._validate_tweet(res_text):
                return res_text
            return f"Sözlük ahalisi coşmuş durumda: '{baslik}' başlığı bugün {entry_sayisi} entry ile gündemde! 🚀 {link}"
        except Exception as e:
            logger.error(f"AI Ekşi Tweet üretme hatası: {e}")
            return f"Günün Ekşi Sözlük gündemi: {baslik} ({entry_sayisi} entry) {link}"

    def generate_quote_commentary(self, tweet_content: str) -> str:
        """Alıntı yapılacak tweet için akıllı ve etkileşim artırıcı yorum üretir."""
        if not self.enabled:
            return "Gerçekten çok doğru bir tespit. Katılıyorum! #gt #takip"

        prompt = (
            f"Şu tweet'i alıntılayarak (quote) paylaşacağız: '{tweet_content}'\n\n"
            "Sen bir Twitter büyüme uzmanısın. Bu tweet'e hem destek veren hem de merak uyandıran, "
            "insanların seni takip etmesini sağlayacak çok kısa ve etkileyici bir yorum yaz. "
            "Türkçe olsun, 15 kelimeyi geçme. Doğal durmalı, bot gibi görünmemeli."
        )

        try:
            response = self.model.generate_content(prompt)
            res_text = response.text.strip().replace('"', '')
            return res_text if self._validate_tweet(res_text) else "Kesinlikle katılıyorum, çok yerinde bir paylaşım. 👍 #gt #takip"
        except Exception as e:
            logger.error(f"AI Quote yorum üretme hatası: {e}")
            return "Gerçekten çok doğru bir tespit. Katılıyorum! #gt #takip"

    def generate_sports_tweet(self, news_item: dict) -> str:
        """Spor haberlerinden viral ve etkileşimli tweet üretir."""
        if not self.enabled:
            return f"Gündem: {news_item.get('title')} 🏆 {news_item.get('link')} #spor #haber"

        prompt = (
            f"Aşağıdaki spor haberini X (Twitter) için çok etkileyici, viral olmasi muhtemel ve merak uyandıran bir tweet haline getir.\n\n"
            f"Haber Başlığı: {news_item.get('title')}\n"
            f"Haber Özeti: {news_item.get('summary')}\n\n"
            "Kurallar:\n"
            "1. Spor severlerin ilgisini çekecek heyecanlı bir dil kullan.\n"
            "2. Mutlaka uygun spor emojileri kullan (⚽, 🏀, 🏆, 🔥).\n"
            "3. En sona haberi temsil eden 2-3 hashtag ve #gt ekle.\n"
            f"4. Linki mutlaka ekle: {news_item.get('link')}\n"
            "5. Karakter sınırını (280) asla aşma.\n"
            "Yanıt sadece tweet metni olsun."
        )

        try:
            response = self.model.generate_content(prompt)
            res_text = response.text.strip().replace('"', '')
            return res_text if self._validate_tweet(res_text) else f"Gündem: {news_item.get('title')} ⚽ {news_item.get('link')}"
        except Exception as e:
            logger.error(f"AI Spor Tweet üretme hatası: {e}")
            return f"Gündem: {news_item.get('title')} 🏆 {news_item.get('link')}"
