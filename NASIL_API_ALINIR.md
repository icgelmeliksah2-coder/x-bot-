# Twitter (X) API Anahtarı Nasıl Alınır? - Adım Adım Rehber

Kanaks Bot'un çalışması için bu anahtarlara ihtiyacın var. Sadece 5 dakikanı alır.

1.  **Hesap Oluştur:**
    *   [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard) sitesine git ve Twitter hesabınla giriş yap.
    *   Senden "Sign up" (Kayıt ol) isteyebilir. Formu doldur.
    *   **Kullanım amacı:** "Making a bot for fun" veya "Learning Python" yazabilirsin.

2.  **Proje ve Uygulama Oluştur:**
    *   Sol menüden **Projects & Apps** kısmına tıkla.
    *   **Create App** (veya Create Project) butonuna bas.
    *   Uygulamana bir isim ver (Örn: `Kanaks_Bot_SeninAdin`).

3.  **Yetkileri Ayarla (ÇOK ÖNEMLİ):**
    *   Uygulamanın ayarlarında **User authentication settings** kısmında **Set up** butonuna bas.
    *   **App permissions:** "Read and Write" (Okuma ve Yazma) seç. **Bunu seçmezsen bot çalışmaz!**
    *   **Type of App:** "Web App, Automated App or Bot" seç.
    *   **App Info:**
        *   **Callback URI / Redirect URL:** `http://localhost:3000` yaz.
        *   **Website URL:** `http://google.com` (veya kendi profil linkin) yaz.
    *   Kaydet (Save).

4.  **Anahtarları Al:**
    *   Şimdi **Keys and Tokens** sekmesine geç.
    *   **API Key and Secret:** "Regenerate" butonuna bas. Çıkan kodları `.env` dosyasına yapıştır.
    *   **Access Token and Secret:** "Generate" (veya Regenerate) butonuna bas. Çıkan kodları `.env` dosyasına yapıştır.
    *   **Bearer Token:** İstersen bunu da kopyala ama User authentication (kullanıcı girişi) için üsttekiler daha önemli.

**Bitti!** Şimdi `.env` dosyanı kaydet ve terminalden `python main.py` yazarak botu çalıştır.
