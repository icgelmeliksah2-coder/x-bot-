<div align="center">

# 📊 SocialFlow — AI Content & Social Dashboard

### Python ile Geliştirilmiş Modüler Masaüstü Otomasyon ve İçerik Yönetim Aracı

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Tkinter](https://img.shields.io/badge/Tkinter-GUI-FF6F00?style=for-the-badge&logo=python&logoColor=white)](https://docs.python.org/3/library/tkinter.html)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Gemini AI](https://img.shields.io/badge/Gemini_AI-Content_Gen-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

<br/>

<p>
  <b>Tkinter tabanlı modern masaüstü uygulaması.</b><br/>
  RSS haber akışı işleme • AI metin üretimi • Bildirim entegrasyonu • Ayar yönetimi
</p>

---

</div>

## 🎯 Proje Hakkında

**SocialFlow**, Python ile geliştirilmiş modüler bir masaüstü uygulamasıdır. Sosyal medya içerik yönetimi, haber akışı takibi ve AI destekli metin üretimi gibi işlevleri tek bir arayüzde birleştirir.

Proje, aşağıdaki yazılım mühendisliği prensipleri üzerine inşa edilmiştir:

- **Modüler mimari** — Her bileşen bağımsız bir Python modülüdür
- **Katmanlı yapı** — UI, iş mantığı ve veri katmanları ayrılmıştır
- **Konfigürasyon yönetimi** — JSON tabanlı ayar sistemi + environment değişkenleri
- **Veritabanı soyutlama** — Context manager ile SQLite bağlantı yönetimi
- **Thread-safe GUI** — Arka plan işlemleri UI'ı bloklamaz

---

## ✨ Temel Özellikler

### 🖼️ Ekran Görüntüleri

| Ana Dashboard | Ayarlar Yönetimi | Log İzleme |
|:---:|:---:|:---:|
| <img src="screenshots/dashboard.png" width="250" alt="Ana Ekran"> | <img src="screenshots/settings.png" width="250" alt="Ayarlar Ekranı"> | <img src="screenshots/logs.png" width="250" alt="Log Ekranı"> |

### 🖥️ Modern Masaüstü Arayüzü (Tkinter)
- Sidebar navigasyonlu SaaS tarzı karanlık tema
- Dashboard, ayarlar, içerik editörü ve log ekranları
- Gerçek zamanlı istatistik kartları ve ilerleme barları
- Matplotlib ile haftalık veri görselleştirme
- System tray desteği (arka planda çalışma)

### 🧠 AI İçerik Üretim Motoru
- Google Gemini 2.0 Flash API entegrasyonu
- Bağlama duyarlı metin üretimi
- Farklı içerik tarzları (haber yorumu, soru-cevap, trend analizi)
- Üretilen içeriğin kalite doğrulaması

### 📰 RSS Haber İşleme Modülü
- Çoklu RSS kaynağından paralel veri çekme
- XML temizleme ve encoding yönetimi
- Medya içerik çıkarma (görsel URL parse)
- Duplikat tespiti ile akıllı içerik filtreleme

### 💾 Veri Katmanı (SQLite)
- Context manager tabanlı bağlantı yönetimi
- 5 tablo: eylem logları, günlük istatistik, kullanıcı takip, içerik geçmişi, haber kaydı
- Performans metrikleri ve oran hesaplama
- Otomatik eski veri temizleme (data retention)

### 🔔 Bildirim Sistemi
- Telegram Bot API entegrasyonu
- Discord Webhook desteği
- Konfigürasyon bazlı bildirim yönlendirme
- Zaman damgalı mesaj formatı

### ⚙️ Konfigürasyon Yönetimi
- JSON tabanlı kalıcı ayar saklama
- `.env` ile hassas bilgi yönetimi (API key'ler, credential'lar)
- Varsayılan değer sistemi (merge stratejisi)
- Runtime ayar güncelleme desteği

---

## 🏗️ Mimari

```
┌─────────────────────────────────────────────┐
│                  GUI Katmanı                │
│         (Tkinter + Matplotlib)              │
│   Dashboard │ Ayarlar │ Editör │ Loglar     │
├─────────────────────────────────────────────┤
│              İş Mantığı Katmanı             │
│  ┌──────────┐ ┌──────────┐ ┌─────────────┐ │
│  │ İçerik   │ │  Haber   │ │  Bildirim   │ │
│  │ Motoru   │ │  Motoru  │ │  Modülü     │ │
│  └──────────┘ └──────────┘ └─────────────┘ │
│  ┌──────────┐ ┌──────────────────────────┐  │
│  │ AI Motor │ │ Zamanlama & Koruma       │  │
│  │ (Gemini) │ │ (Rate Limit, Cooldown)   │  │
│  └──────────┘ └──────────────────────────┘  │
├─────────────────────────────────────────────┤
│               Veri Katmanı                  │
│     SQLite │ JSON Config │ .env             │
└─────────────────────────────────────────────┘
```

---

## 📁 Proje Yapısı

```
socialflow/
├── main.py              # Uygulama giriş noktası
├── gui_app.py           # Tkinter GUI (sidebar, dashboard, ayarlar, editör, loglar)
├── twitter_bot.py       # Ana iş mantığı motoru (içerik yönetimi, zamanlama)
├── ai_engine.py         # Google Gemini AI metin üretim modülü
├── news_engine.py       # RSS haber akışı işleme modülü
├── database.py          # SQLite veri erişim katmanı (DAO pattern)
├── notifications.py     # Telegram / Discord bildirim modülü
├── settings.json        # Kullanıcı ayarları (JSON)
├── requirements.txt     # Python bağımlılıkları
├── .env.example         # Environment değişkenleri şablonu
├── NASIL_API_ALINIR.md  # API key alma rehberi
├── LICENSE              # MIT Lisans
└── README.md            # Proje dokümantasyonu
```

---

## 📦 Kurulum

### Gereksinimler
- Python 3.8+
- Google Chrome
- (İsteğe bağlı) Google Gemini API Key

### Adımlar

```bash
# 1. Projeyi klonla
git clone https://github.com/icgelmeliksah2-coder/socialflow.git
cd socialflow

# 2. Bağımlılıkları yükle
pip install -r requirements.txt

# 3. Environment dosyasını oluştur
cp .env.example .env
# .env dosyasını düzenle ve gerekli alanları doldur

# 4. Uygulamayı başlat
python main.py
```

---

## 🛠️ Kullanılan Teknolojiler

| Teknoloji | Kullanım Alanı |
|-----------|----------------|
| **Python 3.8+** | Ana programlama dili |
| **Tkinter** | Masaüstü GUI framework |
| **SQLite** | Yerel veritabanı (istatistik, log, içerik geçmişi) |
| **Matplotlib** | Veri görselleştirme (haftalık grafik) |
| **Google Gemini API** | AI metin üretimi |
| **Feedparser** | RSS/Atom feed parsing |
| **Requests** | HTTP istemci |
| **Selenium** | Web otomasyon |
| **Pystray + Pillow** | System tray entegrasyonu |
| **python-dotenv** | Environment yönetimi |

---

## 📊 Teknik Detaylar

### Thread-Safe GUI Tasarımı
Arka plan işlemleri `threading.Thread` ile yürütülür. GUI güncellemeleri `root.after()` ile ana thread'e güvenli şekilde aktarılır. `TextRedirector` sınıfı, stdout/stderr çıktılarını GUI log paneline yönlendirir.

### Veritabanı Tasarımı
Context manager pattern (`@contextmanager`) ile bağlantı yönetimi yapılır. Otomatik commit/rollback, lazy initialization ve veri temizleme (7-30 gün retention) özellikleri mevcuttur.

### AI İçerik Pipeline
Gemini API'ye gönderilen prompt'lar bağlam-duyarlıdır. Üretilen metinler uzunluk, kalite ve format doğrulamasından geçer. Fallback mekanizması ile API hatalarında şablon bazlı içerik üretimi devreye girer.

### Konfigürasyon Stratejisi
İki katmanlı yapı: `.env` (hassas veriler) + `settings.json` (kullanıcı tercihleri). Default → saved merge stratejisi ile geriye uyumluluk sağlanır. Runtime güncelleme desteği ile ayar değişiklikleri yeniden başlatma gerektirmez.

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.

---

<div align="center">

**Geliştirici**: Melik | 2026

</div>
