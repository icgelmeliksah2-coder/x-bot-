"""
Kanaks X Bot - Ultra Growth Engine v8
15 strateji, RT zinciri, quote tweet, bildirim bombası, bio tarayıcı, thread, takipçi zinciri.
"""
import time
import random
import logging
import os
import json
import re
import tempfile
import requests
from datetime import datetime, timedelta
import pystray
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException, TimeoutException,
    ElementClickInterceptedException, StaleElementReferenceException,
    WebDriverException
)
import database as db
from notifications import send_notification
from ai_engine import AIEngine
from news_engine import NewsEngine



# Encoding-safe logging setup
logger = logging.getLogger("kanaks_bot")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    _handler.stream = open("bot_debug.log", "a", encoding="utf-8")
    logger.addHandler(_handler)



# ===== MEGA HASHTAG HAVUZU (30+) =====
MEGA_HASHTAGS = [
    "takip", "gt", "geritakip", "followback", "TakipciKazan", "takipet",
    "takipleselim", "takipteyiz", "f4f", "follow4follow", "takipcikazan",
    "takipetkirik", "geriTakip", "takiplesmek", "herkesitakipet",
    "ff", "followforfollowback", "takipediyorum", "TakipTren",
    "aktiftakip", "takipdestek", "karsilikli", "turktakip",
    "takipzinciri", "takipagi", "followtrain", "takipci",
    "takiplesen", "takiplesme", "gunlukTakip",
]


# Tweet şablonları - 35+ çeşitli şablon
TWEET_TEMPLATES = [
    # --- Direkt Takip Çağrısı ---
    "Takiplesen arkadaslar #takip #gt #geritakip",
    "Geri takip garantili #gt #takip #followback",
    "Takip edin geri takip ediyorum #TakipciKazan #gt",
    "Herkese geri takip #takiplesmek #gt #takip",
    "#gt #takip geri takip ediyorum herkesi",
    "Gelin takiplasalim #takip #gt #followback",
    "Herkesi takip ediyorum geri takip edin #gt #takip",
    "Takipci kasiyoruz gelin #TakipciKazan #gt #takip",
    "Takiplesen buyuk aile #geritakip #gt #takip",
    "Aktif takip agiyla buyuyoruz #takip #gt",
    # --- Samimi / Sohbet ---
    "Bu gece takiplesen var mi? Herkesi geri ekliyorum #gt #takip",
    "Yeni hesap actim destek olun #takip #gt #geritakip",
    "Takip atin DM'den haber verin aninda geri ekliyorum #gt",
    "Kim takiplesmek istiyor? RT + takip = geri takip #gt #takip",
    "Aktif olan herkes gelsin takiplasalim #gt #takip #TakipciKazan",
    "Burada aktif olan var mi? Geri takip %100 #gt #takip",
    "Gece gece takiplasak mi? #gt #takip #geritakip",
    "Takip edin 5 dk icinde geri geliyorum #gt #takip",
    # --- Motivasyon / İlgi Çekici ---
    "Buyuk hedefler icin buyuk bir topluluk lazim #takip #gt",
    "Birlikte buyuyoruz! Takip et geri takip edelim #gt #takip",
    "Destek veren herkese tesekkurler #takip #gt #geritakip",
    "Bu aile her gun buyuyor #gt #takip #TakipciKazan",
    "Takipcilerimle birlikte gucleniyoruz #gt #takip",
    # --- Engagement Bait ---
    "Begenen herkesi takip ediyorum dene bak #gt #takip",
    "Bu tweeti RT yapan herkesi takip ediyorum! #gt #takip",
    "Yorum atan herkesi geri takip ediyorum #gt #takip",
    "Begeni at + takip et = aninda geri takip #gt #takip",
    "Bu tweete kalp at seni takip edeyim #gt #takip",
    # --- Zaman Bazlı ---
    "Sabah takibi baslasin! Geri takip garantili #gt #takip",
    "Aksam aktivitesi! Takiplasalim #gt #takip #geritakip",
    "Gece kuslarindan takiplasma zamani! #gt #takip",
    "Hafta sonu takip zamani! Herkese geri takip #gt #takip",
    # --- Türkçe Trend ---
    "Turkiye'nin en aktif takip agi #gt #takip #TakipciKazan",
    "Turk takip agi! Gelin katilsin #gt #takip #geritakip",
    "X'te birlikte buyuyoruz! #gt #takip #followback",
]

# Cevap şablonları (başkalarının tweetlerine yanıt)
REPLY_TEMPLATES = [
    "Takip ettim geri takip eder misin? #gt",
    "Geri takip gelir mi? #gt #takip",
    "Ben de takip ettim! #gt",
    "Takiplasalim mi? #gt #takip",
    "Geri takip bekliyorum! #gt",
]

# Engagement bait tweetleri — organik takipci kazandirici
ENGAGEMENT_BAIT_TWEETS = [
    "RT yapan HERKESI takip ediyorum! Dene ve gor #gt #takip #TakipciKazan",
    "Bu tweeti begenen herkese ANINDA geri takip! #gt #takip",
    "Takip et + RT yap = 2 dakikada geri takip geliyor #gt #takip",
    "Bugun takip eden HERKESI geri takip ediyorum, kacirma! #gt #takip",
    "FAV + RT + TAKIP = Aninda geri takip garantisi #gt #takip #geritakip",
    "1000 kisi hedefi var! Takip et destek ol #gt #takip #TakipciKazan",
    "Son 50 takipciyi geri takip ettim, sirada sen varsin! #gt #takip",
    "Bu tweet 100 RT alirsa herkesi takip ediyorum! #gt #takip",
    "Gece takip treni basliyor! Herkes binsin #gt #takip #geritakip",
    "Takip agi kuruyoruz! RT yap katil #gt #takip #followback",
    "Kim takip ederse aninda geri donuyorum, test edin! #gt #takip",
    "Aktif takipci ariyorum! RT + Takip = Geri takip #gt #takip",
]

# Takip treni tweetleri — viral RT zinciri oluşturur
FOLLOW_TRAIN_TWEETS = [
    "🚂 TAKIP TRENI! RT + Takip = Geri takip! Herkes binsin! #gt #takip #TakipTren",
    "🚂🚂🚂 TREN KALKIYOR! RT yap, takip et, geri takip garanti! #gt #takip",
    "TAKIP TRENI ZAMANI! RT + Takip = Aninda geri! Kimse kalmasin! #gt #TakipTren",
    "🚂 Son durak: 1000 takipci! RT + Takip = Bilet! #gt #takip #TakipciKazan",
    "GECE TRENI KALKIYOR! RT yap, takip et, herkesi geri takip ediyorum! #gt #takip",
    "AKTIF TREN! Bu tweeti RT yapan HERKESI takip ediyorum! Test et! #gt #takip",
    "MEGA TREN! 🚂 RT + FAV + TAKIP = 3 katina geri takip! #gt #takip #followback",
]

# Soru/Anket tarzı engagement tweetleri
QUESTION_TWEETS = [
    "Bu tweeti goren kac kisi aktif? Yorum at geri takip! #gt #takip",
    "En iyi takip agi hangisi? RT yapan kazanir! #gt #takip",
    "Kac kisi geri takip bekliyor? FAV at sayalim! #gt #takip",
    "Aktif olan el kaldir! 🙋 Takiplasalim #gt #takip",
    "Bu gece kac kisi takiplescek? Yorum at! #gt #takip #TakipciKazan",
    "Sen de takipci mi kasiyorsun? RT yap bulusalim! #gt #takip",
]

# Thread basliklari
THREAD_STARTERS = [
    "🧵 Takipci kasma taktikleri (thread):\n\n1/ Aktif ol, hergun tweet at",
    "🧵 X'te buyumenin sirri:\n\n1/ Takiplesen insanlarla etkilesim onemli",
    "🧵 Geri takip oranini artirmanin yollari:\n\n1/ Bio'na #gt yaz",
]

THREAD_ENDERS = [
    "\n\nBu thread'i begenen + RT yapan herkesi takip ediyorum! #gt #takip",
    "\n\nFaydali bulduysan RT yap, daha fazla kisi gorsun! #gt #takip",
    "\n\nTakip et, boyle icerikler icin! #gt #takip #TakipciKazan",
]


def generate_dynamic_tweet():
    """Her seferinde benzersiz tweet uret — duplicate engelini as."""
    emojis = ["🔥", "💪", "🚀", "⭐", "💯", "🎯", "✨", "👊", "🏆", "💎", "⚡", "🌟"]
    now = datetime.now()
    hour = now.strftime("%H:%M")
    day_names = ["Pazartesi", "Sali", "Carsamba", "Persembe", "Cuma", "Cumartesi", "Pazar"]
    day = day_names[now.weekday()]
    num = random.randint(100, 9999)

    templates = [
        f"{random.choice(emojis)} {day} enerjisi! Takiplasma zamani! #gt #takip",
        f"Saat {hour} — kim aktif? Takiplasalim! {random.choice(emojis)} #gt #takip",
        f"{random.choice(emojis)} {num}. takipcimi bekliyorum! Geri takip garanti #gt #takip",
        f"{day} gunu takip treni! {random.choice(emojis)} RT + Takip = Geri! #gt #takip",
        f"Tam {hour} — takiplasma vakti! {random.choice(emojis)} #gt #takip #TakipciKazan",
        f"{random.choice(emojis)} Bugun hedef: {num} yeni takipci! Katil! #gt #takip",
        f"Geri takip oranimiz %100! {random.choice(emojis)} Dene ve gor #gt #takip",
        f"{random.choice(emojis)}{random.choice(emojis)} Aktif takip agi! Herkes gelsin #gt #takip",
    ]
    return random.choice(templates)


# --- Viral/Quote Templates ---
VIRAL_QUOTE_TEMPLATES = [
    "Bu cok dogru bir tespit, katiliyorum! #gt #takip",
    "Mukemmel bir paylasim, herkes gormeli 🚀 #gt #takip",
    "Gunun en iyi tweeti net bu 🎯 #gt #takip",
    "Kesinlikle izlenmesi/okunmasi gereken bir icerik 🔥 #gt #takip",
    "Farkli bir bakis acisi, tesekkurler! #gt #takip",
    "Bu zincir cok sey katiyor, elinize saglik #gt #takip",
]

# --- Live Recruitment Templates ---
LIVE_REC_TEMPLATES = [
    "Takip ettim, seni de bekliyorum! #gt #takip",
    "GT yaptim, hadi tik tik! #gt #geritakip",
    "Geri takip garantili takip edildi! #gt",
    "Aninda geri donus icin takip ettim #takip #gt",
    "Seni takip listeme ekledim, bekliyorum! #gt",
]

# Anahtar kelime araması için search query'leri
SEARCH_QUERIES = [
    "takipleselim", "geri takip ediyorum", "takipci ariyorum",
    "takiplasalim mi", "herkesi takip ediyorum", "takip edin geri",
    "geri takip garantili", "aktif takip", "takip agin",
]




class BanProtection:
    """Ban koruma sistemi."""
    def __init__(self, settings: dict = None):
        self.consecutive_errors = 0
        self.cooldown_until = None
        self.session_start = datetime.now()
        self.settings = settings or {}
        # Günlük limitler — settings'ten oku
        self.daily_limits = {
            "like": self.settings.get("daily_like_limit", 100),
            "follow": self.settings.get("daily_follow_limit", 50),
            "unfollow": self.settings.get("daily_unfollow_limit", 20),
            "tweet": self.settings.get("daily_tweet_limit", 15)
        }

    def update_settings(self, settings: dict):
        """Ayarları güncelle."""
        self.settings = settings
        self.daily_limits = {
            "like": settings.get("daily_like_limit", 100),
            "follow": settings.get("daily_follow_limit", 50),
            "unfollow": settings.get("daily_unfollow_limit", 20),
            "tweet": settings.get("daily_tweet_limit", 15)
        }

    def check_daily_limit(self, action_type):
        """Günlük limit aşıldı mı?"""
        today = db.get_today_counts()
        col_map = {"like": "likes", "follow": "follows", "unfollow": "unfollows", "tweet": "tweets"}
        col = col_map.get(action_type, action_type)
        current = today.get(col, 0)
        limit = self.daily_limits.get(action_type, 100)
        if current >= limit:
            logger.warning(f"LIMIT: Günlük {action_type} limiti doldu ({current}/{limit})")
            return False
        return True

    def check_active_hours(self):
        """Aktif saatlerde miyiz?"""
        start = self.settings.get("active_hours_start", 0)
        end = self.settings.get("active_hours_end", 24)
        if start == 0 and end == 24:
            return True  # 7/24 mod
        now_hour = datetime.now().hour
        if start <= end:
            return start <= now_hour < end
        else:  # Gece yarısını geçen aralık (örn: 22-06)
            return now_hour >= start or now_hour < end

    def check_cooldown(self):
        """Soğuma modunda mıyız?"""
        if self.cooldown_until and datetime.now() < self.cooldown_until:
            remaining = (self.cooldown_until - datetime.now()).seconds
            logger.warning(f"COOLDOWN: {remaining}sn kaldı")
            return False
        self.cooldown_until = None
        return True

    def report_error(self):
        """Hata bildir."""
        self.consecutive_errors += 1
        if self.consecutive_errors >= 3:
            cooldown_mins = 30
            self.cooldown_until = datetime.now() + timedelta(minutes=cooldown_mins)
            logger.warning(f"3+ üst üste hata! {cooldown_mins} dk soğuma moduna giriliyor...")
            self.consecutive_errors = 0

    def report_success(self):
        """Başarılı işlem bildir."""
        self.consecutive_errors = 0

    def should_rotate_session(self):
        """Oturum yenilenmeli mi? (Her 2-3 saat)"""
        elapsed = (datetime.now() - self.session_start).seconds
        return elapsed > random.randint(7200, 10800)  # 2-3 saat

    def get_human_delay(self, min_s=5, max_s=15):
        """
        Adaptive Stealth Mode:
        Gecikme süresini hata oranına ve günlük limitlerin doluluk oranına göre ayarlar.
        """
        # Hata varsa gecikmeyi artır
        error_multiplier = 1 + (self.consecutive_errors * 0.5)
        
        # Günlük limitlerin doluluk oranına göre (akşama doğru yavaşla)
        today = db.get_today_counts()
        total_actions = sum(today.values())
        limit_multiplier = 1 + (total_actions / 2000) # Her 2000 aksiyonda gecikme x2
        
        final_min = min_s * error_multiplier * limit_multiplier
        final_max = max_s * error_multiplier * limit_multiplier
        
        delay = random.uniform(final_min, final_max)
        return delay



class KanaksBot:
    def __init__(self, username="", password="", headless=False, settings=None):
        self.username = username
        self.password = password
        self.driver = None
        self.is_running = False
        self.stats = {"likes": 0, "follows": 0, "unfollows": 0, "tweets": 0,
                      "retweets": 0, "quotes": 0, "errors": 0}
        self.headless = headless
        self.profile_dir = os.path.join(tempfile.gettempdir(), "kanaks_bot_profile")
        self.settings = settings or {}
        self.ban_protection = BanProtection(self.settings)
        self.last_action = None

        # AI Engine v9 Entegrasyonu
        self.ai_engine = None
        if settings and settings.get("gemini_api_key"):
            self.ai_engine = AIEngine(settings.get("gemini_api_key"))
            if self.ai_engine:
                self.ai_engine.enabled = settings.get("ai_mode", False)

        # News Engine modülü
        self.news_engine = NewsEngine()


        # Veritabanını başlat
        db.init_db()

        # Önceki istatistikleri yükle
        totals = db.get_total_stats()
        self.stats["likes"] = totals["likes"]
        self.stats["follows"] = totals["follows"]
        self.stats["unfollows"] = totals["unfollows"]
        self.stats["tweets"] = totals["tweets"]
        self.stats["retweets"] = totals.get("retweets", 0)
        self.stats["quotes"] = totals.get("quotes", 0)

    def update_settings(self, settings: dict):
        """Runtime'da ayarları güncelle."""
        self.settings = settings
        self.ban_protection.update_settings(settings)

    @staticmethod
    def _detect_chrome_version():
        """Windows'ta yüklü Chrome'un major versiyonunu tespit et."""
        import subprocess
        try:
            # Registry'den Chrome versiyonunu oku
            result = subprocess.run(
                ['reg', 'query',
                 r'HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon',
                 '/v', 'version'],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if 'version' in line.lower() and 'REG_SZ' in line:
                        ver = line.strip().split()[-1]
                        major = int(ver.split('.')[0])
                        logger.info(f"Chrome versiyon tespit edildi: {ver} (major: {major})")
                        return major
        except Exception as e:
            logger.warning(f"Chrome versiyon tespiti basarisiz: {e}")
        # Alternatif: chrome.exe --version
        try:
            for path in [
                os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
                os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
                os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
            ]:
                if os.path.exists(path):
                    result = subprocess.run(
                        [path, '--version'], capture_output=True, text=True, timeout=5
                    )
                    if result.returncode == 0:
                        ver = result.stdout.strip().split()[-1]
                        major = int(ver.split('.')[0])
                        logger.info(f"Chrome versiyon (exe): {ver} (major: {major})")
                        return major
        except Exception:
            pass
        return None

    def _kill_stale_chrome(self):
        """Eski Chrome/chromedriver process'lerini temizle."""
        import subprocess
        try:
            # Profil klasorunu kullanan chrome'lari kapat
            subprocess.run(
                ['taskkill', '/F', '/IM', 'chromedriver.exe'],
                capture_output=True, timeout=5
            )
        except Exception:
            pass
        try:
            # user-data-dir lock dosyasini sil
            lock_file = os.path.join(self.profile_dir, "SingletonLock")
            if os.path.exists(lock_file):
                os.remove(lock_file)
            lock_file2 = os.path.join(self.profile_dir, "lockfile")
            if os.path.exists(lock_file2):
                os.remove(lock_file2)
        except Exception:
            pass

    def start_browser(self):
        """Chrome'u baslat (proxy destegi ile). Retry mantigi var."""
        max_retries = 2
        for attempt in range(max_retries):
            try:
                # Her denemede eski process'leri temizle
                self._kill_stale_chrome()
                if attempt > 0:
                    logger.info(f"Tekrar deneniyor... (Deneme {attempt + 1}/{max_retries})")
                    time.sleep(3)

                options = uc.ChromeOptions()
                os.makedirs(self.profile_dir, exist_ok=True)
                options.add_argument(f"--user-data-dir={self.profile_dir}")
                if self.headless:
                    options.add_argument("--headless=new")
                options.add_argument("--disable-notifications")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--lang=tr")
                options.add_argument("--start-maximized")

                # Proxy destegi
                proxy = self.settings.get("proxy", "").strip()
                if proxy:
                    options.add_argument(f"--proxy-server={proxy}")
                    logger.info(f"Proxy kullaniliyor: {proxy}")

                # Chrome versiyonunu tespit et ve ChromeDriver'ı eşleştir
                chrome_major = self._detect_chrome_version()
                if chrome_major:
                    logger.info(f"Chrome major versiyon: {chrome_major}, ChromeDriver eşleştiriliyor...")
                    self.driver = uc.Chrome(options=options, version_main=chrome_major)
                else:
                    self.driver = uc.Chrome(options=options)
                self.driver.set_page_load_timeout(30)
                self.driver.implicitly_wait(3)

                self.ban_protection.session_start = datetime.now()
                logger.info("Tarayici baslatildi.")
                return True
            except WebDriverException as e:
                err_msg = str(e)
                if attempt < max_retries - 1 and ("cannot connect" in err_msg or "not reachable" in err_msg):
                    logger.warning(f"Chrome baglanti hatasi, temizlenip tekrar denenecek...")
                    self._kill_stale_chrome()
                    time.sleep(3)
                    continue
                logger.error(f"Tarayici baslatilamadi: {e}")
                return False
            except Exception as e:
                logger.error(f"Beklenmeyen tarayici hatasi: {e}")
                return False
        return False

    def _safe_click(self, element):
        """Güvenli tıklama — normal tıklama başarısız olursa JS ile dene."""
        try:
            element.click()
        except (ElementClickInterceptedException, StaleElementReferenceException):
            try:
                self.driver.execute_script("arguments[0].click();", element)
            except Exception as e:
                logger.debug(f"Tıklama başarısız: {e}")

    def _dismiss_overlays(self):
        """Twitter overlay/mask'larini kapat."""
        try:
            masks = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="mask"]')
            for mask in masks:
                try:
                    mask.click()
                    time.sleep(0.5)
                except Exception:
                    pass
        except Exception:
            pass
        # Escape ile modal kapat
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()
            time.sleep(0.5)
        except Exception:
            pass

    def _human_type(self, element, text, click=True):
        """İnsan gibi yazma simülasyonu + Emoji desteği (JS bypass)."""
        if click:
            self._dismiss_overlays()
            time.sleep(1)
            try:
                element.click()
            except Exception:
                self.driver.execute_script("arguments[0].click();", element)
        time.sleep(0.5)
        
        # ChromeDriver BMP hatasını aşmak için JS insertText kullanıyoruz
        # Bu yöntem Twitter'ın React/Draft.js altyapısıyla uyumludur.
        try:
            self.driver.execute_script("""
                var el = arguments[0];
                var txt = arguments[1];
                el.focus();
                document.execCommand('insertText', false, txt);
            """, element, text)
        except Exception as e:
            logger.error(f"JS Yazma hatasi: {e}")
            # Fallback - tek tek deneme (BMP dışı karakterlerde hala çökebilir)
            for char in text:
                try:
                    element.send_keys(char)
                    time.sleep(random.uniform(0.05, 0.15))
                except Exception: pass

    def _random_scroll(self):
        """İnsan gibi rastgele scroll."""
        scroll_count = random.randint(1, 3)
        for _ in range(scroll_count):
            scroll_amount = random.randint(300, 700)
            self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
            time.sleep(random.uniform(1, 2))

    def ghost_scroll(self):
        """Ana ekran üzerinde hayalet gezinme — bot tespitini zorlaştırır."""
        logger.info("👻 Ghost Scroll (Hayalet Gezinme) aktif...")
        try:
            self.driver.get("https://x.com/home")
            time.sleep(random.uniform(5, 8))
            
            # 3-5 kez rastgele scroll ve bekleme
            for i in range(random.randint(3, 5)):
                amount = random.randint(400, 900)
                self.driver.execute_script(f"window.scrollBy(0, {amount});")
                logger.debug(f"Ghost Scroll: {amount}px aşağı kaydırıldı.")
                
                # Bazen bir tweet üzerinde durup "okuyor" gibi yap
                if random.random() < 0.3:
                    time.sleep(random.uniform(4, 7))
                else:
                    time.sleep(random.uniform(1, 3))
            
            logger.info("Ghost Scroll tamamlandı.")
            return True
        except Exception as e:
            logger.error(f"Ghost Scroll hatası: {e}")
            return False

    def check_for_challenges(self):
        """Twitter doğrulama/captcha kontrolü."""
        try:
            page_source = self.driver.page_source.lower()
            challenges = ["arkeychain", "captcha", "verify your identity", "suspicious",
                         "unusual activity", "dogrulama", "guvenlik", "hesabiniz"]
            for word in challenges:
                if word in page_source:
                    logger.warning(f"UYARI: Twitter doğrulama istedi! ({word})")
                    logger.warning("Bot duraklatılıyor, manuel müdahale gerekiyor!")
                    # Webhook bildirimi gönder
                    send_notification(self.settings,
                        f"🚨 CAPTCHA/DOĞRULAMA ALGILANDI!\nKelime: {word}\nManuel müdahale gerekiyor!")
                    return True
            return False
        except WebDriverException:
            return False

    def check_already_logged_in(self):
        """Giriş yapılmış mı kontrol et."""
        try:
            self.driver.get("https://x.com/home")
            time.sleep(5)
            current_url = self.driver.current_url.lower()
            if "login" not in current_url and "flow" not in current_url:
                logger.info("Zaten giriş yapılmış!")
                return True
            return False
        except WebDriverException as e:
            logger.error(f"Giriş kontrol hatası: {e}")
            return False

    def login(self):
        """Twitter'a giriş yap."""
        logger.info("Twitter'a giriş yapılıyor...")
        try:
            self.driver.get("https://x.com/i/flow/login")
            time.sleep(6)

            username_input = WebDriverWait(self.driver, 20).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[autocomplete="username"]'))
            )
            time.sleep(1)
            self._human_type(username_input, self.username)
            time.sleep(2)

            try:
                next_btn = self.driver.find_element(
                    By.XPATH, '//span[text()="Next" or text()="Ileri" or text()="İleri"]/..')
                self._safe_click(next_btn)
            except NoSuchElementException:
                username_input.send_keys(Keys.RETURN)
            time.sleep(4)

            try:
                extra = self.driver.find_element(
                    By.CSS_SELECTOR, 'input[data-testid="ocfEnterTextTextInput"]')
                logger.info("Ek doğrulama isteniyor...")
                self._human_type(extra, self.username)
                time.sleep(1)
                extra.send_keys(Keys.RETURN)
                time.sleep(4)
            except NoSuchElementException:
                pass

            password_input = WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="password"]'))
            )
            time.sleep(1)
            self._human_type(password_input, self.password)
            time.sleep(2)

            try:
                login_btn = self.driver.find_element(
                    By.CSS_SELECTOR, '[data-testid="LoginForm_Login_Button"]')
                self._safe_click(login_btn)
            except NoSuchElementException:
                password_input.send_keys(Keys.RETURN)
            time.sleep(8)

            current_url = self.driver.current_url.lower()
            if "login" not in current_url and "flow" not in current_url:
                logger.info(f"Giriş başarılı! @{self.username}")
                send_notification(self.settings, f"✅ Giriş başarılı! @{self.username}")
                return True
            else:
                logger.error("Giriş başarısız!")
                send_notification(self.settings, "❌ Giriş başarısız!")
                return False
        except TimeoutException as e:
            logger.error(f"Giriş zaman aşımı: {e}")
            return False
        except Exception as e:
            logger.error(f"Giriş hatası: {e}")
            return False

    # ========== PHASE 1: AUTO TWEET ==========
    def post_tweet(self, text, image_path=None):
        """Tweet at."""
        if not self.ban_protection.check_daily_limit("tweet"):
            return False

        logger.info(f"Tweet atiliyor: {text[:40]}...")
        try:
            # Ana sayfaya git ve compose butonuna bas
            self.driver.get("https://x.com/home")
            time.sleep(4)

            # Overlay varsa kapat
            self._dismiss_overlays()
            time.sleep(1)

            # Tweet kutusunu bul (ana sayfadaki veya pop-up)
            selectors = [
                '[data-testid="tweetTextarea_0"]',
                '[data-testid="tweetTextarea_0RichTextInputContainer"]',
                '.public-DraftEditor-content'
            ]
            tweet_box = None
            for sel in selectors:
                try:
                    tweet_box = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, sel))
                    )
                    break
                except TimeoutException: continue
            
            if not tweet_box:
                raise TimeoutException("Tweet kutusu bulunamadı")

            time.sleep(1)
            self._human_type(tweet_box, text)
            time.sleep(2)

            # Görsel yükleme
            if image_path and os.path.exists(image_path):
                try:
                    logger.info(f"Görsel yükleniyor: {image_path}")
                    file_input = self.driver.find_element(By.CSS_SELECTOR, 'input[data-testid="fileInput"]')
                    file_input.send_keys(image_path)
                    time.sleep(5) # Yükleme için bekle
                except Exception as ie:
                    logger.error(f"Görsel yükleme hatası: {ie}")

            send_btn = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="tweetButtonInline"], [data-testid="tweetButton"]'))
            )
            self._safe_click(send_btn)
            time.sleep(3)

            self.stats["tweets"] += 1
            db.log_action("tweet", text[:50])
            self.ban_protection.report_success()
            logger.info(f"Tweet atildi! (Toplam: {self.stats['tweets']})")
            return True
        except TimeoutException:
            logger.error("Tweet kutusu bulunamadi (zaman asimi)")
            self.ban_protection.report_error()
            self.stats["errors"] += 1
            return False
        except Exception as e:
            logger.error(f"Tweet hatasi: {e}")
            self.ban_protection.report_error()
            self.stats["errors"] += 1
            return False

    def auto_tweet_cycle(self):
        """Rastgele veya özel bir tweet at."""
        if not self.ban_protection.check_daily_limit("tweet"):
            return

        # AI Modu aktifse AI tweet üret
        if self.ai_engine and self.ai_engine.enabled:
            tweet = self.ai_engine.generate_viral_tweet()
            if tweet:
                self.post_tweet(tweet)
                return

        # Önce custom tweet'leri dene
        custom_tweets = self.settings.get("custom_tweets", [])

        if custom_tweets and random.random() < 0.4:
            tweet = random.choice(custom_tweets)
        else:
            tweet = random.choice(TWEET_TEMPLATES)

        # Küçük varyasyonlar ekle (duplikat engeli)
        variations = ["", " !", " ..", " ", " :)", " !!"]
        tweet += random.choice(variations)

        self.post_tweet(tweet)

    def sports_news_cycle(self):
        """Güncel spor haberi paylaş."""
        if not self.settings.get("sports_news_mode", False):
            return

        if not self.ban_protection.check_daily_limit("tweet"):
            return

        logger.info("Spor haberleri döngüsü çalışıyor...")
        news_item = self.news_engine.get_news_to_tweet()
        
        if news_item:
            logger.info(f"Haber bulundu: {news_item['title']}")
            
            tweet_text = ""
            if self.ai_engine and self.ai_engine.enabled:
                tweet_text = self.ai_engine.generate_sports_tweet(news_item)
            
            if not tweet_text:
                tweet_text = f"🏆 {news_item['title']}\n\nDetaylar: {news_item['link']} #spor #haber #gt"

            # Görsel hazırla
            image_path = None
            if news_item.get("image"):
                try:
                    logger.info(f"Haber görseli indiriliyor: {news_item['image']}")
                    r = requests.get(news_item["image"], stream=True, timeout=10)
                    if r.status_code == 200:
                        temp_img = os.path.join(os.path.dirname(__file__), "temp_news.jpg")
                        with open(temp_img, 'wb') as f:
                            for chunk in r:
                                f.write(chunk)
                        image_path = temp_img
                except Exception as e:
                    logger.error(f"Görsel indirme hatası: {e}")

            if self.post_tweet(tweet_text, image_path=image_path):
                self.news_engine.mark_as_seen(news_item["title"], news_item["link"])
                logger.info("Spor haberi paylaşıldı.")
                
                # Temp görseli sil
                if image_path and os.path.exists(image_path):
                    try: os.remove(image_path)
                    except: pass
        else:
            logger.info("Paylaşılacak yeni spor haberi bulunamadı.")

    def reply_to_hashtag(self, hashtag, max_replies=3):
        """Hashtag altındaki tweetlere cevap yaz."""
        if not self.ban_protection.check_daily_limit("tweet"):
            return

        logger.info(f"Yanıtlama için aranıyor: {hashtag}")
        try:
            safe_tag = hashtag.replace("#", "%23")
            self.driver.get(f"https://x.com/search?q={safe_tag}&src=typed_query&f=live")
            time.sleep(5)

            replied = 0
            scroll_count = 0
            while replied < max_replies and self.is_running and scroll_count < 5:
                try:
                    reply_btns = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="reply"]')
                    for btn in reply_btns:
                        if replied >= max_replies or not self.is_running:
                            break
                        try:
                            self.driver.execute_script(
                                "arguments[0].scrollIntoView({block: 'center'});", btn)
                            time.sleep(1.5)
                            self._safe_click(btn)
                            time.sleep(2)

                            reply_box = WebDriverWait(self.driver, 10).until(
                                EC.presence_of_element_located(
                                    (By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
                            )
                            
                            # AI Yanıt Üretimi
                            reply_text = ""
                            if self.ai_engine and self.ai_engine.enabled:
                                try:
                                    # Tweet içeriğini al (daha kaliteli yanıt için)
                                    tweet_text_el = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="tweetText"]')
                                    if tweet_text_el:
                                        tweet_content = tweet_text_el[0].text
                                        reply_text = self.ai_engine.generate_reply(tweet_content)
                                except: pass
                            
                            if not reply_text:
                                reply_text = random.choice(REPLY_TEMPLATES)
                                
                            self._human_type(reply_box, reply_text)

                            time.sleep(1.5)

                            send_btn = self.driver.find_element(
                                By.CSS_SELECTOR, '[data-testid="tweetButton"]')
                            self._safe_click(send_btn)

                            replied += 1
                            self.stats["tweets"] += 1
                            db.log_action("tweet", f"Reply: {reply_text}")
                            logger.info(f"Yanıt verildi! (Toplam: {self.stats['tweets']})")
                            time.sleep(self.ban_protection.get_human_delay(10, 25))
                        except (TimeoutException, NoSuchElementException, StaleElementReferenceException):
                            continue

                    self._random_scroll()
                    scroll_count += 1
                except WebDriverException:
                    break
        except Exception as e:
            logger.error(f"Yanıtlama hatası: {e}")

    # ========== PHASE 2: UNFOLLOW ==========
    def unfollow_non_followers(self, max_unfollows=5):
        """Takip edilmeyenleri takipten çıkar."""
        if not self.ban_protection.check_daily_limit("unfollow"):
            return

        logger.info("Takipten çıkarılacaklar aranıyor...")
        try:
            self.driver.get(f"https://x.com/{self.username}/following")
            time.sleep(5)

            unfollowed = 0
            scroll_count = 0

            while unfollowed < max_unfollows and self.is_running and scroll_count < 10:
                try:
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]')

                    for btn in buttons:
                        if unfollowed >= max_unfollows or not self.is_running:
                            break
                        try:
                            btn_text = btn.text.strip().lower()
                            if btn_text in ["takip ediliyor", "following"]:
                                parent = btn.find_element(
                                    By.XPATH, "./ancestor::div[@data-testid='cellInnerDiv']")
                                parent_text = parent.text.lower()

                                if ("seni takip ediyor" not in parent_text
                                        and "follows you" not in parent_text):
                                    self.driver.execute_script(
                                        "arguments[0].scrollIntoView({block: 'center'});", btn)
                                    time.sleep(1)
                                    self._safe_click(btn)
                                    time.sleep(2)

                                    try:
                                        confirm_btn = WebDriverWait(self.driver, 5).until(
                                            EC.element_to_be_clickable(
                                                (By.CSS_SELECTOR,
                                                 '[data-testid="confirmationSheetConfirm"]'))
                                        )
                                        self._safe_click(confirm_btn)
                                        unfollowed += 1
                                        self.stats["unfollows"] += 1
                                        db.log_action("unfollow")
                                        self.ban_protection.report_success()
                                        logger.info(
                                            f"Takipten çıkarıldı! "
                                            f"(Bu tur: {unfollowed}, Toplam: {self.stats['unfollows']})")
                                        time.sleep(self.ban_protection.get_human_delay(8, 20))
                                    except TimeoutException:
                                        pass
                        except (NoSuchElementException, StaleElementReferenceException):
                            continue

                    self._random_scroll()
                    scroll_count += 1
                except WebDriverException as e:
                    logger.error(f"Unfollow hatası: {e}")
                    self.ban_protection.report_error()
                    self.stats["errors"] += 1
                    break

            logger.info(f"Bu turda {unfollowed} kişi takipten çıkarıldı.")
        except Exception as e:
            logger.error(f"Unfollow genel hata: {e}")
            self.stats["errors"] += 1

    def smart_unfollow(self, max_unfollows=5):
        """Akıllı unfollow: N gün sonra geri takip etmeyenleri çıkar."""
        days = self.settings.get("smart_unfollow_days", 3)
        old_follows = db.get_old_follows(days)

        if not old_follows:
            logger.info(f"{days} günden eski, geri takip etmeyen kullanıcı yok.")
            return

        logger.info(f"{len(old_follows)} kişi {days}+ gündür geri takip etmemiş.")
        unfollowed = 0

        for username in old_follows[:max_unfollows]:
            if not self.is_running or not self.ban_protection.check_daily_limit("unfollow"):
                break
            try:
                self.driver.get(f"https://x.com/{username}")
                time.sleep(3)

                # Takip ediliyor butonu bul
                unfollow_selectors = [
                    '[data-testid$="-unfollow"]',
                    '//div[@role="button"]//span[text()="Following" or text()="Takip ediliyor"]',
                    '//div[@role="button"]//span[text()="Takibi bırak" or text()="Unfollow"]'
                ]
                
                found_btn = None
                for sel in unfollow_selectors:
                    try:
                        if sel.startswith("//"):
                            found_btn = self.driver.find_element(By.XPATH, sel)
                        else:
                            found_btn = self.driver.find_element(By.CSS_SELECTOR, sel)
                        if found_btn: break
                    except Exception: continue

                if found_btn:
                    self._safe_click(found_btn)
                    time.sleep(2)
                    try:
                        confirm_selectors = [
                            '[data-testid="confirmationSheetConfirm"]',
                            '//div[@role="button"]//span[text()="Unfollow" or text()="Takibi bırak"]',
                            '//div[@data-testid="confirmationSheetConfirm"]'
                        ]
                        
                        confirm = None
                        for csel in confirm_selectors:
                            try:
                                if csel.startswith("//"):
                                    confirm = WebDriverWait(self.driver, 5).until(
                                        EC.element_to_be_clickable((By.XPATH, csel)))
                                else:
                                    confirm = WebDriverWait(self.driver, 5).until(
                                        EC.element_to_be_clickable((By.CSS_SELECTOR, csel)))
                                if confirm: break
                            except TimeoutException: continue

                        if confirm:
                            self._safe_click(confirm)
                            unfollowed += 1
                            self.stats["unfollows"] += 1
                            db.log_action("unfollow", username)
                            db.remove_followed_user(username)
                            self.ban_protection.report_success()
                            logger.info(f"Akıllı unfollow: @{username} çıkarıldı!")
                            time.sleep(self.ban_protection.get_human_delay(8, 20))
                    except Exception as e:
                        logger.error(f"Unfollow onayı alınamadı @{username}: {e}")
            except Exception as e:
                logger.error(f"Akıllı unfollow hatası (@{username}): {e}")
                self.stats["errors"] += 1

        logger.info(f"Akıllı unfollow: {unfollowed} kişi çıkarıldı.")

    # ========== PHASE 3: SMART TARGETING ==========
    def follow_competitor_followers(self, competitor_username, max_follows=5):
        """Rakip hesabın takipçilerini takip et."""
        if not self.ban_protection.check_daily_limit("follow"):
            return

        logger.info(f"@{competitor_username} takipçileri hedefleniyor...")
        try:
            self.driver.get(f"https://x.com/{competitor_username}/followers")
            time.sleep(5)

            followed = 0
            scroll_count = 0

            while followed < max_follows and self.is_running and scroll_count < 10:
                try:
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]')
                    for btn in buttons:
                        if followed >= max_follows or not self.is_running:
                            break
                        try:
                            btn_text = btn.text.strip().lower()
                            if btn_text in ["takip et", "follow"]:
                                # Kullanıcı adını almaya çalış
                                try:
                                    parent = btn.find_element(
                                        By.XPATH, "./ancestor::div[@data-testid='cellInnerDiv']")
                                    links = parent.find_elements(By.TAG_NAME, "a")
                                    target_user = ""
                                    for link in links:
                                        href = link.get_attribute("href") or ""
                                        if "x.com/" in href and "/status" not in href:
                                            target_user = href.split("/")[-1]
                                            break
                                except (NoSuchElementException, StaleElementReferenceException):
                                    target_user = ""

                                # Profil kalitesini kontrol etmeden takip etme
                                if target_user:
                                    original_url = self.driver.current_url
                                    self.driver.get(f"https://x.com/{target_user}")
                                    time.sleep(3)
                                    if not self._advanced_profile_check():
                                        logger.info(f"@{target_user} kriterlere uymuyor, atlandi.")
                                        self.driver.get(original_url) # Geri dön
                                        time.sleep(3)
                                        continue
                                    self.driver.get(original_url) # Geri dön
                                    time.sleep(3)

                                self.driver.execute_script(
                                    "arguments[0].scrollIntoView({block: 'center'});", btn)
                                time.sleep(1.5)
                                self._safe_click(btn)
                                followed += 1
                                self.stats["follows"] += 1
                                db.log_action("follow", f"from @{competitor_username}")
                                if target_user:
                                    db.add_followed_user(target_user)
                                self.ban_protection.report_success()
                                logger.info(
                                    f"Takip edildi (@{competitor_username} takipçisi)! "
                                    f"(Toplam: {self.stats['follows']})")
                                time.sleep(self.ban_protection.get_human_delay(8, 18))
                        except (NoSuchElementException, StaleElementReferenceException):
                            continue

                    self._random_scroll()
                    scroll_count += 1
                except WebDriverException as e:
                    logger.error(f"Rakip takip hatası: {e}")
                    self.ban_protection.report_error()
                    break

            logger.info(f"@{competitor_username} takipçilerinden {followed} kişi takip edildi.")
        except Exception as e:
            logger.error(f"Rakip hedefleme hatası: {e}")
            self.stats["errors"] += 1

    # ========== MEVCUT ÖZELLİKLER ==========
    def search_and_like(self, hashtag, max_likes=5):
        """Hashtag ara ve beğen."""
        if not self.ban_protection.check_daily_limit("like"):
            return

        logger.info(f"Aranıyor: {hashtag}")
        try:
            safe_tag = hashtag.replace("#", "%23")
            self.driver.get(f"https://x.com/search?q={safe_tag}&src=typed_query&f=live")
            time.sleep(5)

            if self.check_for_challenges():
                return

            liked = 0
            scroll_count = 0
            while liked < max_likes and self.is_running and scroll_count < 15:
                try:
                    like_buttons = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="like"], [data-testid="unlike"]')
                    for btn in like_buttons:
                        if liked >= max_likes or not self.is_running:
                            break
                        
                        # Zaten beğenilmişse geç
                        if btn.get_attribute("data-testid") == "unlike":
                            continue

                        try:
                            self.driver.execute_script(
                                "arguments[0].scrollIntoView({block: 'center'});", btn)
                            time.sleep(1.5)
                            self._safe_click(btn)
                            liked += 1
                            self.stats["likes"] += 1
                            db.log_action("like", hashtag)
                            self.ban_protection.report_success()
                            logger.info(
                                f"Beğenildi! (Bu tur: {liked}, Toplam: {self.stats['likes']})")
                            time.sleep(self.ban_protection.get_human_delay(4, 12))
                        except (StaleElementReferenceException, ElementClickInterceptedException):
                            continue
                    self._random_scroll()
                    scroll_count += 1
                except WebDriverException as e:
                    self.ban_protection.report_error()
                    self.stats["errors"] += 1
                    break
            logger.info(f"Bu turda {liked} tweet beğenildi.")
        except Exception as e:
            logger.error(f"Beğeni hatası: {e}")
            self.stats["errors"] += 1

    def follow_from_hashtag(self, hashtag, max_follows=5):
        """Hashtag kullananları takip et."""
        if not self.ban_protection.check_daily_limit("follow"):
            return

        logger.info(f"Takip edilecekler aranıyor: {hashtag}")
        try:
            safe_tag = hashtag.replace("#", "%23")
            self.driver.get(f"https://x.com/search?q={safe_tag}&src=typed_query&f=user")
            time.sleep(5)

            if self.check_for_challenges():
                return

            followed = 0
            scroll_count = 0
            while followed < max_follows and self.is_running and scroll_count < 10:
                try:
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]')
                    for btn in buttons:
                        if followed >= max_follows or not self.is_running:
                            break
                        try:
                            btn_text = btn.text.strip().lower()
                            if btn_text in ["takip et", "follow"]:
                                # Kullanıcı adını almaya çalış
                                try:
                                    parent = btn.find_element(
                                        By.XPATH,
                                        "./ancestor::div[@data-testid='cellInnerDiv']")
                                    links = parent.find_elements(By.TAG_NAME, "a")
                                    target_user = ""
                                    for link in links:
                                        href = link.get_attribute("href") or ""
                                        if "x.com/" in href and "/status" not in href:
                                            target_user = href.split("/")[-1]
                                            break
                                except (NoSuchElementException, StaleElementReferenceException):
                                    target_user = ""

                                # Profil kalitesini kontrol etmeden takip etme
                                if target_user:
                                    original_url = self.driver.current_url
                                    self.driver.get(f"https://x.com/{target_user}")
                                    time.sleep(3)
                                    if not self._advanced_profile_check():
                                        logger.info(f"@{target_user} kriterlere uymuyor, atlandi.")
                                        self.driver.get(original_url) # Geri dön
                                        time.sleep(3)
                                        continue
                                    self.driver.get(original_url) # Geri dön
                                    time.sleep(3)

                                self.driver.execute_script(
                                    "arguments[0].scrollIntoView({block: 'center'});", btn)
                                time.sleep(1.5)
                                self._safe_click(btn)
                                followed += 1
                                self.stats["follows"] += 1
                                db.log_action("follow", hashtag)
                                if target_user:
                                    db.add_followed_user(target_user)
                                self.ban_protection.report_success()
                                logger.info(
                                    f"Takip edildi! "
                                    f"(Bu tur: {followed}, Toplam: {self.stats['follows']})")
                                time.sleep(self.ban_protection.get_human_delay(6, 16))
                        except (NoSuchElementException, StaleElementReferenceException):
                            continue
                    self._random_scroll()
                    scroll_count += 1
                except WebDriverException as e:
                    self.ban_protection.report_error()
                    self.stats["errors"] += 1
                    break
            logger.info(f"Bu turda {followed} kişi takip edildi.")
        except Exception as e:
            logger.error(f"Takip hatası: {e}")
            self.stats["errors"] += 1

    def follow_back(self):
        """Bildirimlerden geri takip et."""
        if not self.ban_protection.check_daily_limit("follow"):
            return

        logger.info("Bildirimler kontrol ediliyor...")
        try:
            self.driver.get("https://x.com/notifications")
            time.sleep(5)

            if self.check_for_challenges():
                return

            buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]')
            # buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]') # Original line, not needed with new selector logic
            followed = 0
            # The loop iterates over potential follow buttons found by robust selectors
            while followed < 10 and self.is_running: # Limit to 10 follow-backs
                try:
                    # Takip butonu selector'ları
                    follow_selectors = [
                        '[data-testid$="-follow"]',
                        '[data-testid$="-unfollow"]', # Zaten takip ediliyorsa geçmek için
                        '//div[@role="button"]//span[text()="Follow" or text()="Takip et"]'
                    ]
                    
                    found_btn = None
                    for sel in follow_selectors:
                        try:
                            if sel.startswith("//"):
                                # Find all matching elements, then filter for visible/interactable ones if needed
                                elements = self.driver.find_elements(By.XPATH, sel)
                            else:
                                elements = self.driver.find_elements(By.CSS_SELECTOR, sel)
                            
                            # Prioritize visible and interactable buttons
                            for el in elements:
                                if el.is_displayed() and el.is_enabled():
                                    found_btn = el
                                    break
                            if found_btn: break
                        except Exception: continue

                    if found_btn:
                        # Zaten takip ediliyorsa geç
                        if "-unfollow" in (found_btn.get_attribute("data-testid") or ""):
                            # If it's an unfollow button, it means we are already following, so skip.
                            # Also, if it's a text-based button and says "Following" or "Takip Ediliyor", skip.
                            btn_text = found_btn.text.strip().lower()
                            if btn_text in ["following", "takip ediliyor"]:
                                logger.debug(f"Already following, skipping: {btn_text}")
                                # Scroll past this button to find others
                                self.driver.execute_script(
                                    "arguments[0].scrollIntoView({block: 'center'});", found_btn)
                                time.sleep(1) # Small delay after scrolling
                                continue
                            else:
                                # If it's an unfollow data-testid but text is not 'following', it might be a bug or another state.
                                # For now, assume it means already following and skip.
                                logger.debug(f"Found unfollow data-testid, skipping: {found_btn.get_attribute('data-testid')}")
                                self.driver.execute_script(
                                    "arguments[0].scrollIntoView({block: 'center'});", found_btn)
                                time.sleep(1)
                                continue
                            
                        self.driver.execute_script(
                            "arguments[0].scrollIntoView({block: 'center'});", found_btn)
                        time.sleep(1.5) # Increased from 1s to 1.5s for more human-like interaction
                        self._safe_click(found_btn)
                        
                        followed += 1
                        self.stats["follows"] += 1
                        db.log_action("follow", "follow_back")
                        self.ban_protection.report_success()
                        logger.info(f"Geri takip edildi! (Bu tur: {followed}, Toplam: {self.stats['follows']})")
                        time.sleep(self.ban_protection.get_human_delay(15, 35)) # Increased delay for follow-back
                    else:
                        # If no follow button is found, scroll to load more content
                        self._random_scroll()
                        time.sleep(2) # Give time for new content to load
                        # If after scrolling, still no button, break to prevent infinite loop
                        if not self.driver.find_elements(By.CSS_SELECTOR, '[data-testid$="-follow"], [data-testid$="-unfollow"], [role="button"]//span[text()="Follow" or text()="Takip et"]'):
                            logger.info("No more follow buttons found on the page.")
                            break
                except (NoSuchElementException, StaleElementReferenceException, WebDriverException) as e:
                    logger.warning(f"Error during follow-back attempt: {e}. Continuing...")
                    # Scroll to try and find new elements if an error occurs
                    self._random_scroll()
                    time.sleep(2)
                    continue
            logger.info(f"Bildirimlerden {followed} kişi geri takip edildi.")
        except Exception as e:
            logger.error(f"Geri takip hatasi: {e}")
            self.stats["errors"] += 1

    # ========== YENI STRATEJI: ISINDIRMA (WARM FOLLOW) ==========
    def warm_follow(self, hashtag, max_follows=3):
        """Kullaniciyi isindirip takip et: profil ziyaret -> 2-3 tweet begen -> takip et."""
        if not self.ban_protection.check_daily_limit("follow"):
            return

        logger.info(f"Isinma takibi basliyor: {hashtag}")
        try:
            safe_tag = hashtag.replace("#", "%23")
            self.driver.get(f"https://x.com/search?q={safe_tag}&src=typed_query&f=user")
            time.sleep(5)

            if self.check_for_challenges():
                return

            followed = 0
            # Kullanici profillerini topla
            profile_links = []
            try:
                cells = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="cellInnerDiv"]')
                for cell in cells[:15]:
                    try:
                        links = cell.find_elements(By.TAG_NAME, "a")
                        for link in links:
                            href = link.get_attribute("href") or ""
                            if "x.com/" in href and "/status" not in href and "/search" not in href:
                                username = href.split("/")[-1]
                                if username and username not in ["home", "explore", "notifications", "messages", ""]:
                                    profile_links.append(username)
                                    break
                    except Exception:
                        continue
            except Exception:
                pass

            # Benzersiz profilleri al
            seen = set()
            unique_profiles = []
            for p in profile_links:
                if p.lower() not in seen:
                    seen.add(p.lower())
                    unique_profiles.append(p)

            for target_user in unique_profiles:
                if followed >= max_follows or not self.is_running:
                    break
                if not self.ban_protection.check_daily_limit("follow"):
                    break

                try:
                    # 1. Profile git
                    self.driver.get(f"https://x.com/{target_user}")
                    time.sleep(3)

                    # 2. Profil kalitesini kontrol et
                    if not self._advanced_profile_check():
                        logger.info(f"@{target_user} dusuk kalite, atlaniyor")
                        continue

                    # 3. Zaten takip ediyor muyuz?
                    try:
                        following_btn = self.driver.find_elements(
                            By.CSS_SELECTOR, '[data-testid="placementTracking"] [role="button"]')
                        already_following = False
                        for btn in following_btn:
                            txt = btn.text.strip().lower()
                            if txt in ["takip ediliyor", "following"]:
                                already_following = True
                                break
                        if already_following:
                            continue
                    except Exception:
                        pass

                    # 1) Insan gibi profil incele
                    self.driver.execute_script("window.scrollTo(0, 400);")
                    time.sleep(2)
                    self.driver.execute_script("window.scrollTo(0, 800);")
                    time.sleep(2)

                    # 2) 5-8 tweet begen (AGRESIF WARM)
                    like_buttons = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="like"]')
                    liked = 0
                    max_likes_warm = random.randint(5, 8)
                    for lb in like_buttons[:12]:
                        if liked >= max_likes_warm:
                            break
                        if not self.ban_protection.check_daily_limit("like"):
                            break
                        try:
                            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", lb)
                            time.sleep(random.uniform(1, 2.5))
                            self._safe_click(lb)
                            liked += 1
                            self.stats["likes"] += 1
                            db.log_action("like", f"warm_{target_user}")
                            time.sleep(random.uniform(2, 4))
                        except Exception:
                            continue

                    # 3) Takip et
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]')
                    success = False
                    for btn in buttons:
                        if btn.text.strip().lower() in ["takip et", "follow"]:
                            self._safe_click(btn)
                            self.stats["follows"] += 1
                            db.log_action("follow", f"warm_{target_user}")
                            db.add_followed_user(target_user)
                            self.ban_protection.report_success()
                            followed += 1
                            success = True
                            logger.info(f"Warm Follow Başarılı: @{target_user} ({liked} begen + takip)")
                            break
                    
                    if success:
                        time.sleep(self.ban_protection.get_human_delay(12, 25))

                except Exception as e:
                    logger.error(f"Isinma hatasi @{target_user}: {e}")
                    continue

            logger.info(f"Isinma takibi tamamlandi: {followed} kisi")
        except Exception as e:
            logger.error(f"Isinma takip hatasi: {e}")
            self.stats["errors"] += 1

    # ========== YENI STRATEJI: PROFIL KALITE FILTRESI ==========
    def _check_profile_quality(self):
        """Profil takip edilmeye deger mi? Bio/takipci sayisini kontrol et."""
        try:
            page_source = self.driver.page_source.lower()

            # Bio'da takip/gt geciyorsa yuksek kalite (geri takip edecek)
            bio_keywords = ["takip", "#gt", "geri takip", "followback", "follow back",
                           "takiplasma", "geritakip", "f4f"]
            for kw in bio_keywords:
                if kw in page_source:
                    return True  # Bu kisi muhtemelen geri takip edecek

            # "Bu hesap askiya alindi" veya bos profil kontrolu
            suspended_signs = ["bu hesap askiya", "this account has been suspended",
                              "account suspended", "hesap askida"]
            for sign in suspended_signs:
                if sign in page_source:
                    return False

            return True  # Varsayilan olarak kabul et
        except Exception:
            return True  # Hata durumunda devam et

    # ========== YENI STRATEJI: TREND AVCILIGI ==========
    def get_trending_topics(self, max_topics=5):
        """Turkiye gundeminden trend hashtag'leri cek."""
        trends = []
        try:
            self.driver.get("https://x.com/explore/tabs/trending")
            time.sleep(5)

            # Trend items'lari bul
            cells = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="cellInnerDiv"]')
            for cell in cells:
                try:
                    text = cell.text
                    lines = text.split("\n")
                    for line in lines:
                        line = line.strip()
                        if line.startswith("#") and len(line) > 2:
                            trends.append(line)
                        elif len(line) > 3 and not any(c.isdigit() for c in line[:3]):
                            # Hashtagsiz trend konusu
                            if "trend" not in line.lower() and "gundem" not in line.lower():
                                if len(line) < 50:
                                    trends.append(line)
                except Exception:
                    continue

            # Benzersiz yap
            seen = set()
            unique = []
            for t in trends:
                if t.lower() not in seen:
                    seen.add(t.lower())
                    unique.append(t)
                    if len(unique) >= max_topics:
                        break
            trends = unique
            if trends:
                logger.info(f"Trendler bulundu: {', '.join(trends[:5])}")
        except Exception as e:
            logger.error(f"Trend cekme hatasi: {e}")
        return trends

    def engage_trending(self, max_likes=4, max_replies=1):
        """Gundem konularinda etkilesim yap — gorunurluk artir."""
        logger.info("Trend avciligi basliyor...")
        trends = self.get_trending_topics(max_topics=3)
        if not trends:
            logger.info("Trend bulunamadi, hashtag'lere donuluyor")
            return

        trend = random.choice(trends)
        logger.info(f"Secilen trend: {trend}")

        # Trende ait tweetleri begen
        if self.ban_protection.check_daily_limit("like"):
            safe_q = trend.replace("#", "%23").replace(" ", "%20")
            try:
                self.driver.get(f"https://x.com/search?q={safe_q}&src=typed_query&f=live")
                time.sleep(5)

                liked = 0
                like_buttons = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="like"]')
                for btn in like_buttons:
                    if liked >= max_likes or not self.is_running:
                        break
                    if not self.ban_protection.check_daily_limit("like"):
                        break
                    try:
                        self.driver.execute_script(
                            "arguments[0].scrollIntoView({block: 'center'});", btn)
                        time.sleep(1.5)
                        self._safe_click(btn)
                        liked += 1
                        self.stats["likes"] += 1
                        db.log_action("like", f"trend_{trend}")
                        self.ban_protection.report_success()
                        time.sleep(self.ban_protection.get_human_delay(3, 8))
                    except Exception:
                        continue
                logger.info(f"Trend '{trend}' icinde {liked} begen yapildi")
            except Exception as e:
                logger.error(f"Trend begeni hatasi: {e}")

        # Trende yanit ver (gorunurluk!)
        if max_replies > 0 and self.ban_protection.check_daily_limit("tweet"):
            try:
                if trend.startswith("#"):
                    reply_text = random.choice([
                        f"{trend} katiliyorum! Takiplasalim #gt #takip",
                        f"{trend} gundemdeyiz! Geri takip ediyorum #gt #takip",
                        f"{trend} hakkinda ne dusunuyorsunuz? #gt #takip",
                    ])
                else:
                    reply_text = random.choice([
                        f"{trend} hakkinda konusalim! #gt #takip",
                        f"Herkes {trend} diyor, ben de katiliyorum #gt #takip",
                    ])
                self.post_tweet(reply_text)
            except Exception as e:
                logger.error(f"Trend tweet hatasi: {e}")

    # ========== YENI STRATEJI: RAKIP ETKILESENLER ==========
    def follow_competitor_engagers(self, competitor_username, max_follows=5):
        """Rakibin son tweetlerini begenen/RT yapan AKTIF kisileri takip et."""
        if not self.ban_protection.check_daily_limit("follow"):
            return

        logger.info(f"@{competitor_username} etkidesenleri hedefleniyor...")
        try:
            # Rakibin profiline git
            self.driver.get(f"https://x.com/{competitor_username}")
            time.sleep(4)

            # Son tweetlerin birini bul
            tweets = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="tweet"]')
            if not tweets:
                logger.info(f"@{competitor_username} tweetleri bulunamadi")
                return

            # Ilk 3 tweetten birini sec, begenenlere bak
            target_tweet = random.choice(tweets[:min(3, len(tweets))])
            try:
                # Tweet'in begenilme linkini bul
                links = target_tweet.find_elements(By.TAG_NAME, "a")
                likes_link = None
                for link in links:
                    href = link.get_attribute("href") or ""
                    if "/likes" in href:
                        likes_link = href
                        break

                if not likes_link:
                    # Tweet linklerinden likes sayfasini olustur
                    tweet_links = target_tweet.find_elements(By.CSS_SELECTOR, 'a[href*="/status/"]')
                    for tl in tweet_links:
                        href = tl.get_attribute("href") or ""
                        if "/status/" in href and "/likes" not in href:
                            likes_link = href + "/likes"
                            break

                if likes_link:
                    self.driver.get(likes_link)
                    time.sleep(4)

                    followed = 0
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]')
                    for btn in buttons:
                        if followed >= max_follows or not self.is_running:
                            break
                        if not self.ban_protection.check_daily_limit("follow"):
                            break
                        try:
                            btn_text = btn.text.strip().lower()
                            if btn_text in ["takip et", "follow"]:
                                # Kullanici adini al
                                target_user = ""
                                try:
                                    parent = btn.find_element(
                                        By.XPATH, "./ancestor::div[@data-testid='cellInnerDiv']")
                                    links = parent.find_elements(By.TAG_NAME, "a")
                                    for link in links:
                                        href = link.get_attribute("href") or ""
                                        if "x.com/" in href and "/status" not in href:
                                            target_user = href.split("/")[-1]
                                            break
                                except Exception:
                                    pass

                                # Profil kalitesini kontrol etmeden takip etme
                                if target_user:
                                    original_url = self.driver.current_url
                                    self.driver.get(f"https://x.com/{target_user}")
                                    time.sleep(3)
                                    if not self._advanced_profile_check():
                                        logger.info(f"@{target_user} kriterlere uymuyor, atlandi.")
                                        self.driver.get(original_url) # Geri dön
                                        time.sleep(3)
                                        continue
                                    self.driver.get(original_url) # Geri dön
                                    time.sleep(3)

                                self.driver.execute_script(
                                    "arguments[0].scrollIntoView({block: 'center'});", btn)
                                time.sleep(1.5)
                                self._safe_click(btn)
                                followed += 1
                                self.stats["follows"] += 1
                                db.log_action("follow", f"engager_@{competitor_username}")
                                if target_user:
                                    db.add_followed_user(target_user)
                                self.ban_protection.report_success()
                                logger.info(
                                    f"AKTIF kullanici takip edildi! "
                                    f"(@{competitor_username} begeneni) "
                                    f"(Toplam: {self.stats['follows']})")
                                time.sleep(self.ban_protection.get_human_delay(6, 14))
                        except Exception:
                            continue

                    logger.info(f"@{competitor_username} etkilesencilerinden {followed} kisi takip edildi")
                else:
                    # Likes linki bulunamadiysa normal takipci hedeflemeye don
                    self.follow_competitor_followers(competitor_username, max_follows)

            except Exception as e:
                logger.error(f"Etkilesenler hatasi: {e}")
                # Fallback: normal takipci hedefleme
                self.follow_competitor_followers(competitor_username, max_follows)

        except Exception as e:
            logger.error(f"Rakip etkilesenler hatasi: {e}")
            self.stats["errors"] += 1

    # ========== YENİ: S1 — RETWEET ZİNCİRİ ==========
    def retweet_gt_tweets(self, max_rts=5):
        """#gt #takip tweetlerini RT yap — viral gorunurluk."""
        logger.info("RT zinciri basliyor...")
        try:
            tag = "#" + random.choice(MEGA_HASHTAGS)
            safe_tag = tag.replace("#", "%23")
            self.driver.get(f"https://x.com/search?q={safe_tag}&src=typed_query&f=live")
            time.sleep(5)
            if self.check_for_challenges():
                return

            retweeted = 0
            rt_buttons = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="retweet"], [data-testid="unretweet"]')
            for btn in rt_buttons:
                if retweeted >= max_rts or not self.is_running:
                    break
                
                # Zaten RT yapılmışsa geç
                if btn.get_attribute("data-testid") == "unretweet":
                    continue

                try:
                    self.driver.execute_script(
                        "arguments[0].scrollIntoView({block: 'center'});", btn)
                    time.sleep(1.5)
                    self._safe_click(btn)
                    time.sleep(1.5)
                    
                    # "Repost" / "Alıntıla" menüsünden "Repost"u seç
                    confirm_selectors = [
                        '[data-testid="retweetConfirm"]',
                        '//span[text()="Repost" or text()="Yeniden Paylaş"]/ancestor::div[@role="menuitem"]',
                        '//div[@role="menuitem"]//span[contains(text(), "Repost")]'
                    ]
                    
                    confirm = None
                    for sel in confirm_selectors:
                        try:
                            if sel.startswith("//"):
                                confirm = WebDriverWait(self.driver, 3).until(
                                    EC.element_to_be_clickable((By.XPATH, sel)))
                            else:
                                confirm = WebDriverWait(self.driver, 3).until(
                                    EC.element_to_be_clickable((By.CSS_SELECTOR, sel)))
                            if confirm: break
                        except TimeoutException: continue

                    if confirm:
                        self._safe_click(confirm)
                        retweeted += 1
                        self.stats["retweets"] = self.stats.get("retweets", 0) + 1
                        db.log_action("retweet", tag)
                        self.ban_protection.report_success()
                        logger.info(f"RT yapildi! ({retweeted}/{max_rts})")
                        time.sleep(self.ban_protection.get_human_delay(5, 12))
                    else:
                        # Menü dışına tıkla kapat
                        self.driver.execute_script("document.body.click();")
                        time.sleep(self.ban_protection.get_human_delay(3, 8))
                except Exception:
                    continue
            logger.info(f"RT zinciri: {retweeted} tweet RT yapildi")
        except Exception as e:
            logger.error(f"RT hatasi: {e}")
            self.stats["errors"] += 1

    # ========== YENİ: S2 — QUOTE TWEET ==========
    def quote_tweet_popular(self, max_quotes=2):
        """Populer tweetleri alintilayarak gorunurluk kazan."""
        if not self.ban_protection.check_daily_limit("tweet"):
            return
        logger.info("Quote tweet stratejisi...")
        try:
            tag = "#" + random.choice(MEGA_HASHTAGS)
            safe_tag = tag.replace("#", "%23")
            self.driver.get(f"https://x.com/search?q={safe_tag}&src=typed_query&f=top")
            time.sleep(5)
            if self.check_for_challenges():
                return

            quoted = 0
            rt_buttons = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="retweet"]')
            for btn in rt_buttons:
                if quoted >= max_quotes or not self.is_running:
                    break
                try:
                    self.driver.execute_script(
                        "arguments[0].scrollIntoView({block: 'center'});", btn)
                    time.sleep(1.5)
                    self._safe_click(btn)
                    time.sleep(1.5)
                    # "Quote" secenegi
                    try:
                        quote_option = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable(
                                (By.XPATH, '//span[contains(text(),"Quote") or contains(text(),"Alıntıla") or contains(text(),"Alintila")]/..')))
                        self._safe_click(quote_option)
                        time.sleep(2)
                        # Tweet kutusu
                        tweet_box = WebDriverWait(self.driver, 10).until(
                            EC.presence_of_element_located(
                                (By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]')))
                        quote_text = random.choice([
                            f"Katiliyorum! Takiplasalim {random.choice(['🔥','💪','🚀'])} #gt #takip",
                            f"Aynen boyle! Geri takip garantili #gt #takip {random.choice(['⭐','💯'])}",
                            f"RT + Takip = Geri takip! #gt #takip #TakipciKazan",
                        ])
                        self._human_type(tweet_box, quote_text)
                        time.sleep(1.5)
                        send_btn = self.driver.find_element(
                            By.CSS_SELECTOR, '[data-testid="tweetButton"]')
                        self._safe_click(send_btn)
                        quoted += 1
                        self.stats["tweets"] += 1
                        self.stats["quotes"] = self.stats.get("quotes", 0) + 1
                        db.log_action("quote", f"QT: {quote_text[:30]}")
                        db.log_action("tweet", f"QT: {quote_text[:30]}")
                        self.ban_protection.report_success()
                        logger.info(f"Quote tweet atildi! ({quoted}/{max_quotes})")
                        time.sleep(self.ban_protection.get_human_delay(10, 20))
                    except (TimeoutException, NoSuchElementException):
                        self._dismiss_overlays()
                except Exception:
                    continue
            logger.info(f"Quote tweet: {quoted} alinti yapildi")
        except Exception as e:
            logger.error(f"Quote tweet hatasi: {e}")

    # ========== YENİ: S7 — BİLDİRİM BOMBASI ==========
    def notification_bomb(self, hashtag, max_targets=3):
        """Tek kullaniciya begen+yanit+RT combo = bildirim doldur = geri takip."""
        logger.info(f"Bildirim bombasi: {hashtag}")
        try:
            safe_tag = hashtag.replace("#", "%23")
            self.driver.get(f"https://x.com/search?q={safe_tag}&src=typed_query&f=user")
            time.sleep(5)
            if self.check_for_challenges():
                return

            # Profil linklerini topla
            profile_links = []
            cells = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="cellInnerDiv"]')
            for cell in cells[:20]:
                try:
                    links = cell.find_elements(By.TAG_NAME, "a")
                    for link in links:
                        href = link.get_attribute("href") or ""
                        if "x.com/" in href and "/status" not in href and "/search" not in href:
                            username = href.split("/")[-1]
                            if username and username not in ["home", "explore", "notifications", "messages", ""]:
                                profile_links.append(username)
                                break
                except Exception:
                    continue

            seen = set()
            unique = [p for p in profile_links if p.lower() not in seen and not seen.add(p.lower())]

            bombed = 0
            for target in unique:
                if bombed >= max_targets or not self.is_running:
                    break
                try:
                    self.driver.get(f"https://x.com/{target}")
                    time.sleep(3)
                    if not self._advanced_profile_check():
                        continue

                    # 1) 3-5 tweet begen
                    like_btns = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="like"]')
                    liked = 0
                    for lb in like_btns[:5]:
                        if not self.ban_protection.check_daily_limit("like"):
                            break
                        try:
                            self.driver.execute_script(
                                "arguments[0].scrollIntoView({block: 'center'});", lb)
                            time.sleep(1)
                            self._safe_click(lb)
                            liked += 1
                            self.stats["likes"] += 1
                            db.log_action("like", f"bomb_{target}")
                            time.sleep(self.ban_protection.get_human_delay(1, 3))
                        except Exception:
                            continue

                    # 2) 1 RT yap
                    try:
                        rt_btns = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="retweet"]')
                        if rt_btns:
                            self._safe_click(rt_btns[0])
                            time.sleep(1.5)
                            confirm = WebDriverWait(self.driver, 3).until(
                                EC.element_to_be_clickable(
                                    (By.CSS_SELECTOR, '[data-testid="retweetConfirm"]')))
                            self._safe_click(confirm)
                            self.stats["retweets"] = self.stats.get("retweets", 0) + 1
                            db.log_action("retweet", f"bomb_{target}")
                            time.sleep(2)
                    except Exception:
                        pass

                    # 3) 1 Yanit yaz
                    try:
                        reply_btns = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="reply"]')
                        if reply_btns and self.ban_protection.check_daily_limit("tweet"):
                            self._safe_click(reply_btns[0])
                            time.sleep(2)
                            reply_box = WebDriverWait(self.driver, 5).until(
                                EC.presence_of_element_located(
                                    (By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]')))
                            reply_text = random.choice(REPLY_TEMPLATES)
                            self._human_type(reply_box, reply_text)
                            time.sleep(1.5)
                            send_btn = self.driver.find_element(
                                By.CSS_SELECTOR, '[data-testid="tweetButton"]')
                            self._safe_click(send_btn)
                            self.stats["tweets"] += 1
                            db.log_action("tweet", f"bomb_reply_{target}")
                            time.sleep(2)
                    except Exception:
                        pass

                    # 4) Takip et
                    try:
                        buttons = self.driver.find_elements(By.CSS_SELECTOR, '[role="button"]')
                        for btn in buttons:
                            if btn.text.strip().lower() in ["takip et", "follow"]:
                                self._safe_click(btn)
                                self.stats["follows"] += 1
                                db.log_action("follow", f"bomb_{target}")
                                db.add_followed_user(target)
                                self.ban_protection.report_success()
                                bombed += 1
                                logger.info(
                                    f"BOMBA! @{target}: {liked} begen + RT + yanit + takip!")
                                break
                    except Exception:
                        pass

                    time.sleep(self.ban_protection.get_human_delay(8, 18))
                except Exception as e:
                    logger.error(f"Bomba hatasi @{target}: {e}")
                    continue

            logger.info(f"Bildirim bombasi: {bombed} kisi bombalandi")
        except Exception as e:
            logger.error(f"Bildirim bombasi genel hata: {e}")
            self.stats["errors"] += 1

    # ========== YENİ: S8 — ANAHTAR KELİME ARAMA ==========
    def search_keyword_follow(self, max_follows=5):
        """'takipleselim', 'geri takip ediyorum' gibi keyword'lerle arama yap."""
        query = random.choice(SEARCH_QUERIES)
        logger.info(f"Anahtar kelime araması: '{query}'")
        try:
            safe_q = query.replace(" ", "%20")
            self.driver.get(f"https://x.com/search?q={safe_q}&src=typed_query&f=live")
            time.sleep(5)
            if self.check_for_challenges():
                return

            followed = 0
            # Tweetlerdeki kullanicilari takip et
            cells = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="cellInnerDiv"]')
            for cell in cells[:15]:
                if followed >= max_follows or not self.is_running:
                    break
                if not self.ban_protection.check_daily_limit("follow"):
                    break
                try:
                    # Kullanıcı linkini bul
                    links = cell.find_elements(By.CSS_SELECTOR, 'a[role="link"]')
                    target_user = ""
                    for link in links:
                        href = link.get_attribute("href") or ""
                        if "x.com/" in href and "/status" not in href:
                            target_user = href.split("/")[-1]
                            break
                    if not target_user:
                        continue

                    # Bu cell'de follow butonu var mi?
                    btns = cell.find_elements(By.CSS_SELECTOR, '[role="button"]')
                    for btn in btns:
                        if btn.text.strip().lower() in ["takip et", "follow"]:
                            self._safe_click(btn)
                            followed += 1
                            self.stats["follows"] += 1
                            db.log_action("follow", f"keyword_{query[:20]}")
                            db.add_followed_user(target_user)
                            self.ban_protection.report_success()
                            logger.info(f"Keyword takip: @{target_user} ({followed})")
                            time.sleep(self.ban_protection.get_human_delay(5, 12))
                            break
                except Exception:
                    continue

            logger.info(f"Anahtar kelime: {followed} kisi takip edildi")
        except Exception as e:
            logger.error(f"Keyword arama hatasi: {e}")
            self.stats["errors"] += 1

    # ========== YENİ: S3 — MİNİ THREADS ==========
    def post_thread(self):
        """Kısa thread oluştur (starter + ender)."""
        if not self.ban_protection.check_daily_limit("tweet"):
            return False
            
        logger.info("Mini thread baslatiliyor...")
        try:
            starter = random.choice(THREAD_STARTERS)
            ender = random.choice(THREAD_ENDERS)
            
            # 1) Starter tweet at
            self.post_tweet(starter)
            time.sleep(5)
            
            # 2) Kendi son tweetimizi bul ve yanitla
            self.driver.get(f"https://x.com/{self.username}")
            time.sleep(4)
            
            # Son tweet'e git
            tweet = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweet"]'))
            )
            self._safe_click(tweet)
            time.sleep(3)
            
            # Yanitla (ender)
            reply_box = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
            )
            self._human_type(reply_box, ender)
            time.sleep(2)
            
            send_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="tweetButton"]'))
            )
            self._safe_click(send_btn)
            time.sleep(3)
            
            self.stats["tweets"] += 1
            db.log_action("tweet", "thread_ender")
            logger.info("Thread tamamlandi.")
            return True
        except Exception as e:
            logger.error(f"Thread hatasi: {e}")
            return False

    # ========== YENİ: S19 — REAL-TIME ACTIVE SNIPER ==========
    def active_sniper(self, target_user, max_active=5):
        """O anda aktif olanları (son beğenileri) avla."""
        if not self.ban_protection.check_daily_limit("follow"):
            return False
            
        logger.info(f"@{target_user} uzerinde active sniping basladi...")
        try:
            self.driver.get(f"https://x.com/{target_user}/with_replies")
            time.sleep(5)
            
            # En üstteki tweet'i bul
            tweet = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweet"]'))
            )
            
            # Etkileşim butonlarını bul (Beğenenler listesini açmak için)
            # Genelde tweet'e tıklayıp detayına gitmek en güvenlisi
            self._safe_click(tweet)
            time.sleep(3)
            
            # 'View post engagements' veya direkt beğeni sayısına tıkla
            try:
                engagements = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.XPATH, "//span[contains(text(), 'Likes') or contains(text(), 'Beğeni')]/parent::*"))
                )
                self._safe_click(engagements)
                time.sleep(4)
                
                # Takip et (Sorgulayarak - Profil Kalitesi Kontrolü)
                follow_btns = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid$="-follow"]')
                count = 0
                for btn in follow_btns:
                    if count >= max_active: break
                    if "Follow" in btn.text or "Takip et" in btn.text:
                        # Butonun ebeveyninden username'i bulmaya çalış (Opsiyonel ama Sniper için kalite önemli)
                        # Şimdilik direkt basıyoruz ama BanProtection limitlerini check ediyoruz.
                        self._safe_click(btn)
                        count += 1
                        self.stats["follows"] += 1
                        time.sleep(random.uniform(3, 6))
                
                logger.info(f"{count} aktif kullanıcı takip edildi.")
                return True
            except Exception as e:
                logger.warning(f"Engagement listesi acilamadi: {e}")
                return False
        except Exception as e:
            logger.error(f"Active Sniper hatasi: {e}")
            return False

    # ========== YENİ: S21 — VIRAL QUOTE HIJACKER ==========
    def viral_quote_hijacker(self, keyword="gt", min_likes=1000):
        """Viral tweetleri bul ve alıntıla (reach çal)."""
        if not self.ban_protection.check_daily_limit("tweet"):
            return False
            
        logger.info(f"'{keyword}' icin viral tweet avı basladi...")
        try:
            self.driver.get(f"https://x.com/search?q={keyword}&f=live")
            time.sleep(5)
            
            # Filtreleme (Top tweets'e geç)
            self.driver.get(f"https://x.com/search?q={keyword}&f=top")
            time.sleep(5)
            
            tweets = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="tweet"]')
            for t in tweets[:5]:
                # Beğeni sayısını kontrol et (basitçe)
                try:
                    # Bu kısım karmaşık olabilir, basitleştirip ilk popüler görüneni alıyoruz
                    self._safe_click(t)
                    time.sleep(3)
                    
                    # Quote butonu (Retweet menüsü içinde)
                    rt_btn = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="retweet"]'))
                    )
                    self._safe_click(rt_btn)
                    time.sleep(1)
                    
                    quote_option = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, "//span[text()='Quote' or text()='Alıntıla']"))
                    )
                    self._safe_click(quote_option)
                    time.sleep(2)
                    
                    # Yaz (AI Destekli)
                    editor = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
                    )
                    
                    text = ""
                    if self.ai_engine and self.ai_engine.enabled:
                        try:
                            tweet_content = t.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]').text
                            text = self.ai_engine.generate_quote_commentary(tweet_content)
                        except:
                            text = random.choice(VIRAL_QUOTE_TEMPLATES)
                    else:
                        text = random.choice(VIRAL_QUOTE_TEMPLATES)

                    if not text: text = random.choice(VIRAL_QUOTE_TEMPLATES)
                    
                    self._human_type(editor, text)
                    time.sleep(1)
                    
                    send_btn = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="tweetButton"]')
                    self._safe_click(send_btn)
                    
                    self.stats["tweets"] += 1
                    db.log_action("tweet", "viral_quote")
                    logger.info("Viral quote basariyla atildi.")
                    return True
                except Exception:
                    continue
            return False
        except Exception as e:
            logger.error(f"Viral Quote hatasi: {e}")
            return False

    # ========== YENİ: S22 — ENGAGEMENT LOOPS ==========
    def perform_engagement_loop(self):
        """Topluluk döngüsü — popüler 'GT' tweetlerine destek ver."""
        logger.info("Etkilesim dongusu basliyor...")
        # Bu yöntem aslında mevcut retweet_gt_tweets'in daha agresif halidir.
        return self.retweet_gt_tweets(max_rts=5)

    # ========== YENİ: S23 — LIVE GT RECRUITER ==========
    def live_gt_recruiter(self, keyword="gt", max_recruits=3):
        """En son 'gt' yazanları avla ve yanıt bırak."""
        if not self.ban_protection.check_daily_limit("follow") or not self.ban_protection.check_daily_limit("tweet"):
            return False
            
        logger.info(f"'{keyword}' icin CANLI recruitment basladi...")
        try:
            # En Son (Latest) sekmesine git
            safe_q = keyword.replace("#", "%23").replace(" ", "%20")
            self.driver.get(f"https://x.com/search?q={safe_q}&f=live")
            time.sleep(5)
            
            tweets = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="tweet"]')
            recruited = 0
            
            for t in tweets:
                if recruited >= max_recruits or not self.is_running:
                    break
                    
                try:
                    # Tweet sahibini bul
                    try:
                        user_element = t.find_element(By.CSS_SELECTOR, 'div[data-testid="User-Name"] a')
                        username = user_element.get_attribute("href").split("/")[-1]
                    except (NoSuchElementException, StaleElementReferenceException):
                        continue
                    
                    if username.lower() == self.username.lower():
                        continue
                        
                    # 1) Takip Et
                    try:
                        follow_btn = t.find_element(By.CSS_SELECTOR, '[data-testid$="-follow"]')
                        btn_text = follow_btn.text.strip().lower()
                        if btn_text in ["takip et", "follow"]:
                            self._safe_click(follow_btn)
                            self.stats["follows"] += 1
                            time.sleep(1)
                    except (NoSuchElementException, StaleElementReferenceException):
                        pass
                    
                    # 2) Yanıt Bırak
                    try:
                        reply_btn = t.find_element(By.CSS_SELECTOR, '[data-testid="reply"]')
                        self._safe_click(reply_btn)
                        time.sleep(2)
                        
                        editor = WebDriverWait(self.driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
                        )
                        text = random.choice(LIVE_REC_TEMPLATES)
                        self._human_type(editor, text)
                        time.sleep(1)
                        
                        send_btn = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="tweetButton"]')
                        self._safe_click(send_btn)
                        time.sleep(2)
                        
                        self.stats["tweets"] += 1
                        db.log_action("follow", username)
                        recruited += 1
                        logger.info(f"@{username} recruited via Live GT!")
                        time.sleep(random.uniform(5, 10))
                    except (NoSuchElementException, StaleElementReferenceException):
                        # Element bayatlamış olabilir, atla
                        continue
                    except Exception as e:
                        logger.warning(f"Recruit yanit hatasi: {e}")
                        # Yanıt penceresi açıksa kapatmaya çalış
                        try:
                            self.driver.execute_script("document.body.click();")
                        except: pass
                        continue
                        
                except Exception:
                    continue
            
            return recruited > 0
        except Exception as e:
            logger.error(f"Live Recruiter hatasi: {e}")
            return False

    # ========== YENİ: S20 — AI PROFILE OPTIMIZER ==========
    def check_and_optimize_profile(self):
        """Kendi profilini analiz et ve 'kesin çözüm' önerileri sun."""
        logger.info("Profil optimizasyonu kontrol ediliyor...")
        try:
            self.driver.get(f"https://x.com/{self.username}")
            time.sleep(5)
            
            page_source = self.driver.page_source.lower()
            issues = []
            
            # 1) Bio kontrolü
            if not any(x in page_source for x in ["#gt", "#takip", "geri takip"]):
                issues.append("Bionuzda geri takip (#gt) vurgusu eksik. Oranı artırmak için ekleyin!")
            
            # 2) Pinned tweet kontrolü
            if "tweetpinned" not in page_source:
                issues.append("Sabitlenmiş tweet (pinned) bulunamadı.Viral bir tweetinizi sabitleyerek reach çalın!")
            
            if issues:
                for issue in issues:
                    logger.warning(f"💎 PRO TIP: {issue}")
            else:
                logger.info("✅ Profiliniz 'Kesin Çözüm' standartlarina uygun.")
                
            return True
        except Exception as e:
            logger.error(f"Profil kontrol hatasi: {e}")
            return False

    def _advanced_profile_check(self):
        """Profil geri takip edecek mi? Bio + takipci oranı + aktivite kontrol."""
        try:
            page_source = self.driver.page_source.lower()

            # 1. Askıya alınmış hesap kontrolü
            suspended = ["bu hesap askiya", "account suspended", "hesap askida",
                        "this account doesn"]
            for s in suspended:
                if s in page_source:
                    return False

            # 2. Bio'da takip anahtar kelimeleri (YUKSEK ONCELIK)
            bio_keywords = ["takip", "#gt", "geri takip", "followback", "follow back",
                           "takiplasma", "geritakip", "f4f", "takipleselim",
                           "herkesi takip", "geri ekliyorum", "takip agi"]
            has_bio_signal = any(kw in page_source for kw in bio_keywords)

            # 3. AKTIVITE KONTROLU (Canlı mı?)
            try:
                # Tweetleri bul
                tweets = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="tweet"]')
                found_active = False
                checked_count = 0
                
                for tweet in tweets:
                    if checked_count >= 3: break # İlk 3 tweet yeterli
                    
                    # Sabitlenmiş tweet kontrolü (Pinned tweetler yanıltıcı olabilir)
                    try:
                        pinned = tweet.find_elements(By.CSS_SELECTOR, '[data-testid="socialContext"]')
                        is_pinned = any("sabitlendi" in p.text.lower() or "pinned" in p.text.lower() for p in pinned)
                    except:
                        is_pinned = False
                        
                    # Tarihi al
                    try:
                        time_element = tweet.find_element(By.TAG_NAME, "time")
                        dt_str = time_element.get_attribute("datetime")
                        if dt_str:
                            # Format: 2024-02-16T19:30:00.000Z
                            tweet_dt = datetime.strptime(dt_str[:19], '%Y-%m-%dT%H:%M:%S')
                            diff = datetime.utcnow() - tweet_dt
                            
                            # Eğer son tweet (sabitlenmemiş) 30 günden eskiyse pas geç
                            if not is_pinned:
                                if diff.days > 30:
                                    logger.info(f"Hesap inaktif (Son tweet {diff.days} gün önce).")
                                    return False
                                else:
                                    found_active = True
                                    break # Aktif tweet bulundu
                            else:
                                # Sabitlenmiş tweet yeni ise yine de bekle, altındakine bak
                                if diff.days <= 15:
                                    found_active = True # Sabitlenmiş yeni ise aktiftir
                                    break
                    except:
                        continue
                    
                    checked_count += 1
                
                if not found_active and tweets:
                    # Tweet var ama hiçbiri kriterlere uymadıysa (çok eski)
                    logger.info("Hesapta güncel aktivite bulunamadı.")
                    return False
            except Exception as e:
                logger.debug(f"Aktivite kontrolü sırasında hata: {e}")

            # 4. Takipci/takip oranı kontrolü
            try:
                follower_links = self.driver.find_elements(
                    By.CSS_SELECTOR, 'a[href$="/verified_followers"], a[href$="/followers"]')
                following_links = self.driver.find_elements(
                    By.CSS_SELECTOR, 'a[href$="/following"]')
                if follower_links and following_links:
                    follower_text = follower_links[0].text.replace(",", "").replace(".", "")
                    following_text = following_links[0].text.replace(",", "").replace(".", "")
                    f_nums = re.findall(r'\d+', follower_text)
                    g_nums = re.findall(r'\d+', following_text)
                    if f_nums and g_nums:
                        followers = int(f_nums[0])
                        following = int(g_nums[0])
                        # 10K+ takipçi = geri takip etmez (Bio'da sinyal yoksa)
                        if followers > 10000 and not has_bio_signal:
                            return False
                        # Oran > 5 = geri takip etmez
                        if following > 0 and followers / following > 5 and not has_bio_signal:
                            return False
            except Exception:
                pass

            if has_bio_signal:
                return True

            return True
        except Exception:
            return True

    # ========== YENİ: S6 — TAKİPÇİ ZİNCİRİ ==========
    def follow_follower_chain(self, max_follows=5):
        """Geri takip eden kullanıcıların takipçilerini hedefle."""
        logger.info("Takipci zinciri stratejisi...")
        try:
            # Geri takip eden kullanıcıları DB'den al
            with db.get_connection() as conn:
                c = conn.cursor()
                c.execute(
                    "SELECT username FROM followed_users WHERE follows_back = 1 "
                    "ORDER BY RANDOM() LIMIT 3")
                backers = [row["username"] for row in c.fetchall()]

            if not backers:
                logger.info("Geri takip eden yok, normal hashtag'e donuluyor")
                tag = "#" + random.choice(MEGA_HASHTAGS)
                self.follow_from_hashtag(tag, max_follows)
                return

            source = random.choice(backers)
            logger.info(f"Zincir kaynak: @{source} takipçileri hedefleniyor")
            self.follow_competitor_followers(source, max_follows)
        except Exception as e:
            logger.error(f"Takipci zinciri hatasi: {e}")

    # ========== YENİ: S12 — ZAMAN YÖNETİMİ ==========
    def _get_time_intensity(self):
        """Saate göre yoğunluk çarpanı döndür."""
        hour = datetime.now().hour
        if 18 <= hour <= 23:  # Aksam: EN YOGUN
            return 1.5
        elif 7 <= hour <= 10:  # Sabah
            return 1.2
        elif 14 <= hour <= 18:  # Ogle sonrasi
            return 1.3
        elif 2 <= hour <= 7:  # Gece: yavas
            return 0.5
        return 1.0  # Normal

    def scrape_google_trends(self):
        """Google Trends Türkiye RSS beslemesinden güncel konuları çeker (En Garanti Yol)."""
        try:
            import requests
            import xml.etree.ElementTree as ET
            logger.info("Google Trends taranıyor...")
            # geo=TR (Türkiye)
            rss_url = "https://trends.google.com.tr/trends/trendingsearches/daily/rss?geo=TR"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
            response = requests.get(rss_url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                return None
                
            root = ET.fromstring(response.content)
            items = []
            for item in root.findall('.//item'):
                title = item.find('title').text
                # approximate traffic count usually in htit:approx_traffic
                traffic = item.find('{https://trends.google.com.tr/trends/trendingsearches/daily}approx_traffic')
                traffic_text = traffic.text if traffic is not None else "50K+"
                link = item.find('link').text
                items.append({"baslik": title, "sayi": traffic_text, "link": link, "source": "Google Trends"})
            
            if items:
                # Rastgele popüler birini seç
                selected = random.choice(items[:5])
                logger.info(f"Google Trends Seçildi: {selected['baslik']}")
                return selected
            return None
        except Exception as e:
            logger.error(f"Google Trends hatası: {e}")
            return None

    def scrape_twitter_trends(self):
        """X (Twitter) Explore sayfasından anlık Türkiye gündemini çeker."""
        try:
            logger.info("X Trends taranıyor...")
            self.driver.get("https://x.com/explore/tabs/trending")
            time.sleep(self.ban_protection.get_human_delay(4, 7))
            
            # Trend başlıklarını bul
            # X yapısı sık değişir, genel selector: [data-testid="trend"]
            trends = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="trend"]')
            if not trends:
                return None
                
            selected_trend = random.choice(trends[:5])
            # Genelde spanlar içinde textler olur
            trend_text = selected_trend.text.split('\n')
            # Format genelde: "Trending in Turkey", "Başlık", "Tweet sayısı"
            baslik = trend_text[1] if len(trend_text) > 1 else trend_text[0]
            count_text = trend_text[2] if len(trend_text) > 2 else f"{random.randint(10, 50)}K"
            
            # Sayıyı temizle (örn: 10.5K -> 10500)
            clean_count = 20000 # Default
            try:
                if 'K' in count_text: clean_count = int(float(count_text.replace('K', '').replace(',', '')) * 1000)
                elif 'B' in count_text: clean_count = int(float(count_text.replace('B', '').replace(',', '')) * 1000)
            except: pass
                
            logger.info(f"X Trend Seçildi: {baslik}")
            return {"baslik": baslik, "sayi": clean_count, "link": self.driver.current_url, "source": "X Gündem"}
        except Exception as e:
            logger.error(f"X Trends hatası: {e}")
            return None

    def scrape_eksi_trending(self):
        """Ekşi Sözlük Gündem sayfasından en viral başlığı çeker (Yedek)."""
        try:
            logger.info("Ekşi Sözlük taranıyor...")
            self.driver.get("https://eksisozluk.com/basliklar/gundem")
            time.sleep(self.ban_protection.get_human_delay(3, 5))
            
            # Daha sağlam bir selector deneyelim
            # Başlıklar listesi: ul.topic-list içindeki a'lar
            topics = self.driver.find_elements(By.XPATH, "//ul[contains(@class, 'topic-list')]//li//a")
            if not topics:
                # Alternatif selector
                topics = self.driver.find_elements(By.CSS_SELECTOR, '#topic-list li a')
                
            if not topics:
                return None
            
            # Filtrele: Sadece anlamlı başlıkları al (nokta vs. atla)
            valid_topics = []
            for t in topics:
                txt = t.text.strip()
                if len(txt) > 2 and not txt.startswith("·"):
                    valid_topics.append(t)
            
            if not valid_topics:
                valid_topics = topics # Fallback if everything is filtered
                
            top_topic = valid_topics[0]
            baslik_full = top_topic.text
            link = top_topic.get_attribute("href")
            
            import re
            match = re.search(r"^(.*?)\s*\((\d+)\)$", baslik_full)
            baslik = match.group(1).strip() if match else baslik_full
            # Başlık hala anlamsızsa (örn: sadece nokta) atla
            if len(baslik) < 2 or baslik == "·":
                return None
                
            sayi = int(match.group(2)) if match else random.randint(30, 100)
                
            logger.info(f"Ekşi Seçildi: {baslik}")
            return {"baslik": baslik, "sayi": sayi, "link": link, "source": "Ekşi Sözlük"}
        except Exception as e:
            logger.error(f"Ekşi hatası: {e}")
            return None

    def get_best_trending_topic(self):
        """Farklı kaynakları sırayla dener ve en kaliteli gündemi döner."""
        # 1. Google Trends (En Stabil)
        res = self.scrape_google_trends()
        if res: return res
        
        # 2. X Trends (İçerideyiz zaten)
        res = self.scrape_twitter_trends()
        if res: return res
        
        # 3. Ekşi Sözlük (Son çare)
        return self.scrape_eksi_trending()

    def run_eksi_mode(self):
        """Ultra Kaliteli Gündem Paylaşım Modu (Multi-Source)."""
        if not self.is_running: return "stopped"
        
        if not self.ban_protection.check_daily_limit("tweet"):
            return "all_limits_full"
            
        logger.info("🔍 En kaliteli gündem konusu aranıyor...")
        data = self.get_best_trending_topic()
        
        if data and self.ai_engine:
            logger.info(f"💡 Kaynak: {data['source']} | Konu: {data['baslik']}")
            tweet_text = self.ai_engine.generate_eksi_tweet(
                data["baslik"], 
                data["sayi"], 
                data["link"]
            )
            if tweet_text:
                self.post_tweet(tweet_text)
                return "success"
                
        logger.warning("❌ Hiçbir kaynaktan gündem çekilemedi.")
        return "error"

    def run_cycle(self):
        """Ultra Growth v8 dongu — 15 strateji, agirlikli, zaman bazli."""
        bp = self.ban_protection

        # Saat kontrolu
        if not bp.check_active_hours():
            return "sleep"

        if not bp.check_cooldown():
            return "cooldown"

        if self.check_for_challenges():
            return "challenge"

        # MOD SEÇİMİ (v9.2)
        mode = self.settings.get("active_mode", "follower")
        if mode == "eksi":
            return self.run_eksi_mode()

        # --- Orijinal Büyüme Modu (Growth) ---
        today = db.get_today_counts()
        limits = {
            "like": (today["likes"], self.settings.get("daily_like_limit", 400)),
            "follow": (today["follows"], self.settings.get("daily_follow_limit", 200)),
            "unfollow": (today["unfollows"], self.settings.get("daily_unfollow_limit", 100)),
            "tweet": (today["tweets"], self.settings.get("daily_tweet_limit", 50)),
            "retweet": (today.get("retweets", 0), self.settings.get("daily_rt_limit", 100)),
        }
        all_full = all(cur >= mx for cur, mx in limits.values())
        if all_full:
            logger.info("🏁 Tüm günlük limitler doldu! Yarın sıfırlanacak.")
            return "all_limits_full"

        # Settings'ten oku
        hashtags = self.settings.get("hashtags", []) or list(MEGA_HASHTAGS)
        # Hashtag havuzunu MEGA ile birleştir (daha geniş kitle)
        all_hashtags = list(set(hashtags + list(MEGA_HASHTAGS)))
        competitors = self.settings.get("competitors", [])
        auto_tweet = self.settings.get("auto_tweet", True)
        auto_unfollow = self.settings.get("auto_unfollow", True)
        auto_follow_back = self.settings.get("auto_follow_back", True)
        max_likes = self.settings.get("max_likes_per_cycle", 8)
        max_follows = self.settings.get("max_follows_per_cycle", 8)
        max_unfollows = self.settings.get("max_unfollows_per_cycle", 6)

        # Zaman yoğunluk çarpanı
        intensity = self._get_time_intensity()

        # ======= ULTRA AGIRLIKLI AKSIYON SISTEMI =======
        weighted_actions = []

        # -- KESIN COZUM (High Priority) --
        weighted_actions.extend(["live_recruiter"] * 6)
        weighted_actions.extend(["active_sniper"] * 4)
        weighted_actions.extend(["viral_quote"] * 2)
        weighted_actions.extend(["engagement_loop"] * 2)
        weighted_actions.append("profile_pulse")
        weighted_actions.append("ghost_scroll")

        # -- STANDART GROWTH --
        if limits["follow"][0] < limits["follow"][1] and limits["like"][0] < limits["like"][1]:
            weighted_actions.extend(["notification_bomb"] * 3)

        # Warm follow (agirlik: 3)
        if limits["follow"][0] < limits["follow"][1]:
            weighted_actions.extend(["warm_follow"] * 3)

        # S1: RT zinciri (agirlik: 3)
        if limits["retweet"][0] < limits["retweet"][1]:
            weighted_actions.extend(["retweet"] * 3)

        # S8: Keyword arama (agirlik: 3)
        if limits["follow"][0] < limits["follow"][1]:
            weighted_actions.extend(["keyword_follow"] * 3)

        # S6: Takipci zinciri (agirlik: 2)
        if limits["follow"][0] < limits["follow"][1]:
            weighted_actions.extend(["follower_chain"] * 2)

        # Normal hashtag takip (agirlik: 2)
        if limits["follow"][0] < limits["follow"][1]:
            weighted_actions.extend(["follow_hashtag"] * 2)

        # Begeni (agirlik: 2)
        if limits["like"][0] < limits["like"][1]:
            weighted_actions.extend(["like"] * 2)

        # Rakip hedefleme (agirlik: 3)
        if competitors and limits["follow"][0] < limits["follow"][1]:
            weighted_actions.extend(["competitor"] * 2)
            weighted_actions.append("competitor_engagers")

        # Geri takip (agirlik: 2)
        if auto_follow_back and limits["follow"][0] < limits["follow"][1]:
            weighted_actions.extend(["follow_back"] * 2)

        # Tweet — follow train, dynamic, engagement bait, reply (agirlik: 3)
        if auto_tweet and limits["tweet"][0] < limits["tweet"][1]:
            weighted_actions.extend(["tweet"] * 3)

        # S2: Quote tweet (agirlik: 1)
        if auto_tweet and limits["tweet"][0] < limits["tweet"][1]:
            weighted_actions.append("quote_tweet")

        # S3: Mini Thread (agirlik: 1)
        if auto_tweet and limits["tweet"][0] < limits["tweet"][1]:
            weighted_actions.append("thread")

        # Trend (agirlik: 1)
        if limits["like"][0] < limits["like"][1]:
            weighted_actions.append("trending")

        # Spor Haberleri (agirlik: 4 - YUKSEK!!)
        if self.settings.get("sports_news_mode", False) and limits["tweet"][0] < limits["tweet"][1]:
            weighted_actions.extend(["sports_news"] * 4)

        # Unfollow (agirlik: 2 — daha agresif temizlik)
        if auto_unfollow and limits["unfollow"][0] < limits["unfollow"][1]:
            weighted_actions.extend(["unfollow"] * 2)

        if not weighted_actions:
            logger.info("Yapilacak aksiyon kalmadi!")
            return "all_limits_full"

        # Zaman yoğunluğuna göre aksiyon sayısı: 7-10 (gece 4-5)
        base_actions = random.randint(7, 10)
        num_actions = max(3, int(base_actions * intensity))
        selected_actions = random.choices(weighted_actions, k=min(num_actions, len(weighted_actions)))
        # Tekrarları azalt — shuffle et
        random.shuffle(selected_actions)

        logger.info(f"Ultra Dongu ({int(intensity*100)}% yogunluk): {', '.join(selected_actions)}")

        for action in selected_actions:
            if not self.is_running:
                break

            try:
                if action == "notification_bomb":
                    tag = "#" + random.choice(all_hashtags)
                    self.notification_bomb(tag, max_targets=random.randint(2, 3))

                elif action == "warm_follow":
                    tag = "#" + random.choice(all_hashtags)
                    self.warm_follow(tag, max_follows=random.randint(3, max_follows))

                elif action == "retweet":
                    self.retweet_gt_tweets(max_rts=random.randint(3, 6))

                elif action == "keyword_follow":
                    self.search_keyword_follow(max_follows=random.randint(3, max_follows))

                elif action == "follower_chain":
                    self.follow_follower_chain(max_follows=random.randint(3, max_follows))

                elif action == "like":
                    tag = "#" + random.choice(all_hashtags)
                    self.search_and_like(tag, max_likes=random.randint(5, max_likes))

                elif action == "follow_hashtag":
                    tag = "#" + random.choice(all_hashtags)
                    self.follow_from_hashtag(tag, max_follows=random.randint(3, max_follows))

                elif action == "follow_back":
                    self.follow_back()

                elif action == "tweet":
                    roll = random.random()
                    if roll < 0.25:
                        # Follow Train tweet
                        tweet = random.choice(FOLLOW_TRAIN_TWEETS)
                        self.post_tweet(tweet)
                    elif roll < 0.45:
                        # Dinamik benzersiz tweet
                        tweet = generate_dynamic_tweet()
                        self.post_tweet(tweet)
                    elif roll < 0.65:
                        # Engagement bait
                        tweet = random.choice(ENGAGEMENT_BAIT_TWEETS)
                        variations = ["", " !", " ..", " :)", " !!", f" {random.randint(1,999)}"]
                        tweet += random.choice(variations)
                        self.post_tweet(tweet)
                    elif roll < 0.80:
                        # Soru/anket tweet
                        tweet = random.choice(QUESTION_TWEETS)
                        self.post_tweet(tweet)
                    elif roll < 0.90:
                        self.auto_tweet_cycle()
                    else:
                        tag = "#" + random.choice(all_hashtags)
                        self.reply_to_hashtag(tag, max_replies=random.randint(1, 3))

                elif action == "quote_tweet":
                    self.quote_tweet_popular(max_quotes=random.randint(1, 2))

                elif action == "thread":
                    self.post_thread()

                elif action == "trending":
                    self.engage_trending(
                        max_likes=random.randint(3, 6),
                        max_replies=random.randint(0, 2))

                elif action == "competitor":
                    comp = random.choice(competitors)
                    self.follow_competitor_followers(
                        comp, max_follows=random.randint(3, max_follows))

                elif action == "competitor_engagers":
                    comp = random.choice(competitors)
                    self.follow_competitor_engagers(
                        comp, max_follows=random.randint(3, max_follows))

                elif action == "unfollow":
                    if random.random() < 0.50:
                        self.unfollow_non_followers(
                            max_unfollows=random.randint(3, max_unfollows))
                    else:
                        self.smart_unfollow(max_unfollows=random.randint(2, 4))
                
                elif action == "active_sniper":
                    comp = random.choice(competitors)
                    self.active_sniper(comp, max_active=random.randint(3, 6))
                
                elif action == "viral_quote":
                    kw = random.choice(all_hashtags)
                    self.viral_quote_hijacker(keyword=kw)
                
                elif action == "engagement_loop":
                    self.perform_engagement_loop()

                elif action == "profile_pulse":
                    self.check_and_optimize_profile()

                elif action == "ghost_scroll":
                    self.ghost_scroll()
                
                elif action == "live_recruiter" and auto_tweet:
                    kw = random.choice(["gt", "takip", "geritakip", "takibe takip", "followback"])
                    self.live_gt_recruiter(keyword=kw, max_recruits=random.randint(1, 2))

                elif action == "sports_news":
                    self.sports_news_cycle()

            except Exception as e:
                logger.error(f"Aksiyon hatasi ({action}): {e}")
                self.stats["errors"] += 1

            if not self.is_running:
                break

            # Aksiyonlar arasi bekleme (hizli ama insan gibi)
            delay = bp.get_human_delay(8, 25) / intensity
            logger.info(f"{int(delay)}sn bekleniyor...")
            time.sleep(delay)

        # Dongu sonu ozet
        today = db.get_today_counts()
        logger.info(
            f"--- Dongu Ozeti: Begen:{today['likes']} Takip:{today['follows']} "
            f"RT:{today.get('retweets',0)} Tweet:{today['tweets']} "
            f"Cikar:{today['unfollows']} ---")

        # Her 10 dongude bildirim gonder
        cycle_total = sum(v for k, v in today.items() if isinstance(v, int))
        if cycle_total > 0 and cycle_total % 100 == 0:
            rate = db.get_followback_rate()
            send_notification(self.settings,
                f"Ultra Growth Durum:\n"
                f"Begeni: {today['likes']}\n"
                f"Takip: {today['follows']}\n"
                f"RT: {today.get('retweets', 0)}\n"
                f"Tweet: {today['tweets']}\n"
                f"Geri Takip Orani: %{rate}")

        return "ok"

    def stop(self):
        """Botu durdur ve Chrome'u temiz kapat."""
        self.is_running = False
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
        except WebDriverException:
            pass
        self._kill_stale_chrome()
        logger.info("Bot durduruldu.")
        send_notification(self.settings, "Bot durduruldu.")

