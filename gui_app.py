"""
Kanaks X Bot - Premium GUI v7 (Full Featured Edition)
Proxy, zamanlama, tweet editörü, webhook, haftalık grafik, akıllı unfollow.
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import sys
import os
import time
import random
import logging
import json
from datetime import datetime
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item
from dotenv import load_dotenv
from twitter_bot import KanaksBot
import database as db

# Matplotlib — Tkinter backend
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

load_dotenv()

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

DEFAULT_SETTINGS = {
    "hashtags": ["takip", "gt", "geritakip", "followback", "takipet", "TakipciKazan", "TakipTren"],
    "competitors": [],
    "max_likes_per_cycle": 8,
    "max_follows_per_cycle": 8,
    "max_unfollows_per_cycle": 6,
    "cycle_delay_min": 60,
    "cycle_delay_max": 120,
    "daily_like_limit": 400,
    "daily_follow_limit": 200,
    "daily_unfollow_limit": 100,
    "daily_tweet_limit": 50,
    "daily_rt_limit": 100,
    "auto_tweet": True,
    "auto_unfollow": True,
    "auto_follow_back": True,
    "stealth_mode": False,
    "proxy": "",
    "active_hours_start": 0,
    "active_hours_end": 24,
    "webhook_type": "disabled",
    "webhook_url": "",
    "telegram_token": "",
    "telegram_chat_id": "",
    "custom_tweets": [],
    "smart_unfollow_days": 2,
    "ai_mode": False,
    "gemini_api_key": "",
    "active_mode": "follower", # "follower" veya "eksi"
    "sports_news_mode": False,
    "news_check_interval": 60
}


def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
            merged = DEFAULT_SETTINGS.copy()
            merged.update(saved)
            return merged
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)


# ===================== MODERN SAAS DESIGN TOKENS =====================
BG_DARK = "#0F1117"      # Deep Navy/Charcoal base
BG_SIDEBAR = "#161922"   # Sidebar surface
BG_CARD = "#1C212B"      # Card/Surface elevation
BG_INPUT = "#242B38"     # Input fields
STR_BORDER = "#2D3545"   # Subtle stroke

FG_CYAN = "#38BDF8"      # Primary Blue (SaaS style)
FG_PURPLE = "#8B5CF6"    # Royal Violet
FG_EMERALD = "#10B981"   # Success Green
FG_ROSE = "#F43F5E"      # Error/Rose
FG_AMBER = "#F59E0B"     # Warning
FG_WHITE = "#F8FAFC"     # High contrast (Slate 50)
FG_DIM = "#94A3B8"       # Deemphasized (Slate 400)
ACCENT = "#3B82F6"       # Hero Blue


class TextRedirector:
    """stdout/stderr'ı tkinter widget'ına yönlendir (thread-safe, encoding-safe)."""
    encoding = "utf-8"

    def __init__(self, widget, root):
        self.widget = widget
        self.root = root

    def write(self, text):
        if not text:
            return
        try:
            # Encoding-safe: replace problematic chars
            if isinstance(text, bytes):
                text = text.decode("utf-8", errors="replace")
            safe_text = text.encode("utf-8", errors="replace").decode("utf-8")
            self.root.after(0, self._do_write, safe_text)
        except Exception:
            pass

    def _do_write(self, text):
        try:
            self.widget.configure(state="normal")
            self.widget.insert("end", text)
            self.widget.see("end")
            self.widget.configure(state="disabled")
        except Exception:
            pass

    def flush(self):
        pass

    def fileno(self):
        raise OSError("TextRedirector does not use a file descriptor")

    def isatty(self):
        return False


class BotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("KANAKS X — ULTRA PREM v8")
        self.root.geometry("840x880")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        self.bot = None
        self.bot_thread = None
        self.settings = load_settings()
        self.tray_icon = None
        self._cycle_count = 0
        self._pulse_state = 0

        # Arka planda çalışma
        self.root.protocol('WM_DELETE_WINDOW', self.withdraw_window)

        # ===== MAIN ARCHITECTURE: SIDEBAR + CONTENT =====
        self.main_container = tk.Frame(root, bg=BG_DARK)
        self.main_container.pack(fill="both", expand=True)

        self._build_sidebar()
        self._build_main_content()

        # İlk sayfayı yükle
        self._switch_page("dashboard")

        # System Tray hazırla
        self.create_tray_icon()

    def _build_sidebar(self):
        """Profesyonel sol menü."""
        self.sidebar = tk.Frame(self.main_container, bg=BG_SIDEBAR, width=220, highlightthickness=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo/Başlık alanı
        logo_f = tk.Frame(self.sidebar, bg=BG_SIDEBAR, pady=30)
        logo_f.pack(fill="x")
        tk.Label(logo_f, text="KANAKS X", font=("Segoe UI Variable Display", 18, "bold"),
                 bg=BG_SIDEBAR, fg=FG_CYAN).pack()
        tk.Label(logo_f, text="AUTOMATION PRO", font=("Segoe UI", 7, "bold"),
                 bg=BG_SIDEBAR, fg=FG_DIM).pack()

        # Navigasyon butonları
        self.nav_btns = {}
        nav_items = [
            ("dashboard", "🏠  DASHBOARD"),
            ("settings", "⚙️  AYARLAR"),
            ("creator", "📝  CREATOR"),
            ("logs", "📜  LOGLAR")
        ]

        for page_id, label in nav_items:
            btn = tk.Button(self.sidebar, text=label, font=("Segoe UI", 9, "bold"),
                            bg=BG_SIDEBAR, fg=FG_DIM, relief="flat", activebackground=BG_CARD,
                            activeforeground=FG_WHITE, cursor="hand2", anchor="w", padx=25, pady=12,
                            command=lambda p=page_id: self._switch_page(p))
            btn.pack(fill="x")
            self.nav_btns[page_id] = btn

        # Alt kısım: Status & Indicator
        bottom_f = tk.Frame(self.sidebar, bg=BG_SIDEBAR, pady=20)
        bottom_f.pack(side="bottom", fill="x")
        
        self.active_indicator = tk.Label(bottom_f, text="● SYSTEM STANDBY",
                                          font=("Segoe UI", 7, "bold"), bg=BG_SIDEBAR, fg=FG_DIM)
        self.active_indicator.pack()
        self._animate_pulse()

    def _build_main_content(self):
        """Dinamik içerik alanı."""
        self.content_area = tk.Frame(self.main_container, bg=BG_DARK)
        self.content_area.pack(side="left", fill="both", expand=True)

        # Sayfa container'ları
        self.pages = {}
        for p in ["dashboard", "settings", "creator", "logs"]:
            page = tk.Frame(self.content_area, bg=BG_DARK)
            self.pages[p] = page

        self._build_dashboard()
        self._build_settings()
        self._build_tweet_editor() # creator tab
        self._build_log() # logs tab

    def _switch_page(self, page_id):
        """Sayfalar arası profesyonel geçiş."""
        for p in self.pages.values():
            p.pack_forget()
        
        self.pages[page_id].pack(fill="both", expand=True)

        # Buton stillerini güncelle
        for pid, btn in self.nav_btns.items():
            if pid == page_id:
                btn.config(bg=BG_CARD, fg=FG_WHITE)
            else:
                btn.config(bg=BG_SIDEBAR, fg=FG_DIM)

    # ===================== TRAY ICON =====================
    def create_tray_icon(self):
        image = Image.new('RGB', (64, 64), color=ACCENT)
        d = ImageDraw.Draw(image)
        d.rectangle((16, 16, 48, 48), fill=FG_WHITE)
        menu = (
            item('Göster', self.show_window, default=True),
            item('Çıkış', self.quit_app)
        )
        self.tray_icon = pystray.Icon("kanaks_bot", image, "Kanaks X Bot", menu)

    def withdraw_window(self):
        self.root.withdraw()
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def show_window(self):
        self.tray_icon.stop()
        self.root.after(0, self.root.deiconify)

    def quit_app(self):
        if self.bot:
            self.bot.stop()
        self.tray_icon.stop()
        self.root.quit()
        os._exit(0)

    # ===================== THREAD-SAFE GUI UPDATE =====================
    def _safe_status(self, text, color=FG_DIM):
        """Thread-safe indicator güncelleme."""
        self.root.after(0, lambda: self.active_indicator.config(text=f"● {text.upper()}", fg=color))

    def _animate_pulse(self):
        """Sistemin 'yaşadığını' hissettiren mikro-animasyon."""
        try:
            if self.bot and self.bot.is_running:
                status_text = "● SYSTEM ACTIVE"
                if self.bot.ai_engine and self.bot.ai_engine.enabled:
                    status_text = "● AI POWERED ACTIVE"
                
                self.active_indicator.config(text=status_text, fg=FG_EMERALD)
                glow = [FG_EMERALD, "#059669", FG_EMERALD]
                c = glow[self._pulse_state % len(glow)]
                self.active_indicator.config(fg=c)
            else:
                self.active_indicator.config(text="● SYSTEM STANDBY", fg=FG_DIM)
            
            self._pulse_state += 1
            self.root.after(800, self._animate_pulse)
        except Exception:
            pass

    def _safe_btn_state(self, start_state, stop_state):
        """Thread-safe buton durumu."""
        self.root.after(0, lambda: (
            self.start_btn.config(state=start_state),
            self.stop_btn.config(state=stop_state)
        ))

    # ===================== DASHBOARD TAB =====================
    def _build_dashboard(self):
        """Scrollable Pro Dashboard."""
        parent = self.pages["dashboard"]
        canvas = tk.Canvas(parent, bg=BG_DARK, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG_DARK)
        
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw", width=620) # Width adjusted for sidebar
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Mousewheel binding
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind("<Enter>", lambda _: canvas.bind_all("<MouseWheel>", _on_mousewheel))
        canvas.bind("<Leave>", lambda _: canvas.unbind_all("<MouseWheel>"))

        # --- Login Section (Premium Compact) ---
        login_wrapper = tk.Frame(inner, bg=BG_DARK, pady=10)
        login_wrapper.pack(fill="x", padx=15)
        
        login_f = tk.Frame(login_wrapper, bg=BG_CARD, highlightthickness=1, highlightbackground=STR_BORDER)
        login_f.pack(fill="x")

        # Username
        u_frame = tk.Frame(login_f, bg=BG_CARD)
        u_frame.pack(side="left", padx=15, pady=12)
        tk.Label(u_frame, text="X USERNAME", font=("Segoe UI", 7, "bold"), 
                 bg=BG_CARD, fg=FG_DIM).pack(anchor="w")
        self.username_entry = tk.Entry(u_frame, font=("Segoe UI", 10, "bold"), 
                                       bg=BG_INPUT, fg=FG_CYAN, relief="flat", width=18,
                                       insertbackground=FG_CYAN)
        self.username_entry.pack(pady=(2, 0))
        saved_user = os.getenv("TWITTER_USERNAME") or self.settings.get("username", "")
        if saved_user: self.username_entry.insert(0, saved_user)

        # Password
        p_frame = tk.Frame(login_f, bg=BG_CARD)
        p_frame.pack(side="left", padx=0, pady=12)
        tk.Label(p_frame, text="X PASSWORD", font=("Segoe UI", 7, "bold"), 
                 bg=BG_CARD, fg=FG_DIM).pack(anchor="w")
        self.password_entry = tk.Entry(p_frame, font=("Segoe UI", 10, "bold"), 
                                       bg=BG_INPUT, fg=FG_WHITE, show="*", relief="flat", width=18,
                                       insertbackground=FG_CYAN)
        self.password_entry.pack(pady=(2, 0))
        saved_pass = os.getenv("TWITTER_PASSWORD") or self.settings.get("password", "")
        if saved_pass: self.password_entry.insert(0, saved_pass)

        # --- Action Mode Selection (NEW v9.2) ---
        mode_wrapper = tk.Frame(inner, bg=BG_DARK, pady=5)
        mode_wrapper.pack(fill="x", padx=15)
        
        tk.Label(mode_wrapper, text="◣  ÇALIŞMA MODU SEÇİMİ", 
                 font=("Segoe UI", 9, "bold"), bg=BG_DARK, fg=FG_CYAN).pack(anchor="w", pady=(0, 5))
        
        mode_f = tk.Frame(mode_wrapper, bg=BG_CARD, highlightthickness=1, highlightbackground=STR_BORDER, pady=10)
        mode_f.pack(fill="x")
        
        self.mode_var = tk.StringVar(value=self.settings.get("active_mode", "follower"))
        
        self.follower_btn = tk.Radiobutton(
            mode_f, text="🚀 TAKİPÇİ KASMA (GROWTH)", variable=self.mode_var, value="follower",
            bg=BG_CARD, fg=FG_WHITE, selectcolor=BG_INPUT, activebackground=BG_CARD,
            activeforeground=FG_WHITE, font=("Segoe UI", 10, "bold"), indicatoron=0,
            padx=20, pady=10, relief="flat", cursor="hand2", command=self._on_mode_change
        )
        self.follower_btn.pack(side="left", fill="x", expand=True, padx=10)
        
        self.eksi_btn = tk.Radiobutton(
            mode_f, text="🔥 EKŞİ SÖZLÜK GÜNDEM", variable=self.mode_var, value="eksi",
            bg=BG_CARD, fg=FG_CYAN, selectcolor=BG_INPUT, activebackground=BG_CARD,
            activeforeground=FG_CYAN, font=("Segoe UI", 10, "bold"), indicatoron=0,
            padx=20, pady=10, relief="flat", cursor="hand2", command=self._on_mode_change
        )
        self.eksi_btn.pack(side="left", fill="x", expand=True, padx=10)
        
        self._update_mode_ui()

        # --- Stat Cards (Master Grid - High Density) ---
        stats_frame = tk.Frame(inner, bg=BG_DARK)
        stats_frame.pack(fill="x", padx=15, pady=10)
        
        # Row 0
        self.like_card = self._make_stat_card(stats_frame, "❤️ LIKES", "0", FG_ROSE, 0, 0)
        self.follow_card = self._make_stat_card(stats_frame, "👥 FOLLOWS", "0", FG_CYAN, 0, 1)
        
        # Row 1
        self.unfollow_card = self._make_stat_card(stats_frame, "🚪 UNFOLLOWS", "0", FG_AMBER, 1, 0)
        self.tweet_card = self._make_stat_card(stats_frame, "🐦 TWEETS", "0", FG_EMERALD, 1, 1)
        
        # Row 2
        self.rt_card = self._make_stat_card(stats_frame, "🔄 RETWEETS", "0", FG_PURPLE, 2, 0)
        self.quote_card = self._make_stat_card(stats_frame, "💬 QUOTES", "0", FG_AMBER, 2, 1)
        
        # Row 3
        self.fb_rate_card = self._make_stat_card(stats_frame, "🎯 WIN RATE", "0%", FG_WHITE, 3, 0)
        self.error_card = self._make_stat_card(stats_frame, "⚠️ ERRORS", "0", FG_ROSE, 3, 1)
        
        for i in range(2):
            stats_frame.columnconfigure(i, weight=1)

        # --- Limits Section ---
        limits_wrapper = tk.Frame(inner, bg=BG_DARK)
        limits_wrapper.pack(fill="x", padx=15, pady=10)
        
        limits_title = tk.Label(limits_wrapper, text="◣  DAILY PERFORMANCE QUOTAS", 
                                font=("Segoe UI", 9, "bold"), bg=BG_DARK, fg=FG_CYAN)
        limits_title.pack(anchor="w", pady=(0, 5))

        self.limits_frame = tk.Frame(limits_wrapper, bg=BG_CARD, pady=10, 
                                     highlightthickness=1, highlightbackground=STR_BORDER)
        self.limits_frame.pack(fill="x")
        
        # Limit barlarını bu frame içinde oluştur
        self.l_bar = self._make_limit_bar(self.limits_frame, "Likes", 0, 0, 0)
        self.f_bar = self._make_limit_bar(self.limits_frame, "Follows", 0, 0, 1)
        self.u_bar = self._make_limit_bar(self.limits_frame, "Unfollows", 0, 0, 2)
        self.t_bar = self._make_limit_bar(self.limits_frame, "Tweets", 0, 0, 3)
        self.rt_bar = self._make_limit_bar(self.limits_frame, "Retweets", 0, 0, 4)
        # --- Haftalık Grafik ---
        chart_frame = tk.Frame(inner, bg=BG_CARD, highlightbackground="#30363d",
                               highlightthickness=1)
        chart_frame.pack(fill="x", padx=10, pady=4)
        tk.Label(chart_frame, text="📈  Haftalık İstatistik",
                 font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=FG_WHITE).pack(
            anchor="w", padx=12, pady=(6, 0))

        self.fig = Figure(figsize=(7, 1.6), dpi=100, facecolor=BG_CARD)
        self.chart_ax = self.fig.add_subplot(111)
        self.chart_canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.chart_canvas.get_tk_widget().pack(fill="x", padx=8, pady=(0, 6))
        self._draw_chart()

        # --- Action Buttons (Sleek) ---
        btn_frame = tk.Frame(inner, bg=BG_DARK)
        btn_frame.pack(fill="x", padx=15, pady=15)
        
        self.start_btn = tk.Button(
            btn_frame, text="▶  BOTU BAŞLAT", command=self.start_bot,
            font=("Segoe UI", 11, "bold"), bg=FG_EMERALD, fg=BG_DARK,
            activebackground="#059669", relief="flat", cursor="hand2", 
            padx=20, pady=8)
        self.start_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.stop_btn = tk.Button(
            btn_frame, text="⏹  DURDUR", command=self.stop_bot,
            font=("Segoe UI", 11, "bold"), bg=FG_ROSE, fg=FG_WHITE,
            activebackground="#E11D48", relief="flat", cursor="hand2", 
            state=tk.DISABLED, padx=20, pady=8)
        self.stop_btn.pack(side="left", fill="x", expand=True)

    def _make_stat_card(self, parent, title, value, color, row, col):
        """Layered Frame Architecture with Glow Accent."""
        # Glow Wrapper (Simulated shadow/glow)
        glow_frame = tk.Frame(parent, bg="#1A1F26", padx=1, pady=1)
        glow_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        content_frame = tk.Frame(glow_frame, bg=BG_CARD, padx=10, pady=12)
        content_frame.pack(fill="both", expand=True)
        
        # Accent Strip
        accent = tk.Frame(content_frame, bg=color, height=2)
        accent.pack(fill="x", side="top", pady=(0, 10))

        tk.Label(content_frame, text=title.upper(), font=("Segoe UI", 8, "bold"), 
                 bg=BG_CARD, fg=FG_DIM).pack()
        
        lbl = tk.Label(content_frame, text=value, font=("Segoe UI Variable Display", 20, "bold"),
                       bg=BG_CARD, fg=FG_WHITE)
        lbl.pack(pady=(5, 0))
        
        # Dynamic glow label reference
        lbl.glow_color = color
        return lbl

    def _make_limit_bar(self, parent, title, current, max_val, row):
        """Sleek Premium Progress Bar."""
        frame = tk.Frame(parent, bg=BG_CARD)
        frame.grid(row=row, column=0, sticky="ew", pady=5)
        parent.columnconfigure(0, weight=1)
        
        tk.Label(frame, text=title.upper(), font=("Segoe UI", 8, "bold"), bg=BG_CARD,
                 fg=FG_DIM, width=12, anchor="w").pack(side="left")
        
        # Outer bar
        bar_bg = tk.Frame(frame, bg="#1D232D", height=10)
        bar_bg.pack(side="left", fill="x", expand=True, padx=(10, 15))
        
        pct = min(current / max(max_val, 1), 1.0)
        bar_fill = tk.Frame(bar_bg, bg=FG_CYAN, height=10)
        bar_fill.place(x=0, y=0, relheight=1, width=int(pct * 250)) # Width fixed in update_stats
        
        lbl = tk.Label(frame, text=f"{current} / {max_val}", font=("Consolas", 9, "bold"),
                       bg=BG_CARD, fg=FG_WHITE, width=12)
        lbl.pack(side="right")
        return {"fill": bar_fill, "label": lbl, "bg": bar_bg}

    def _draw_chart(self):
        """Haftalık istatistik grafiğini çiz."""
        ax = self.chart_ax
        ax.clear()
        ax.set_facecolor(BG_CARD)

        weekly = db.get_weekly_stats()
        if not weekly:
            ax.text(0.5, 0.5, "Henüz veri yok", ha="center", va="center",
                    color=FG_DIM, fontsize=10, transform=ax.transAxes)
            self.chart_canvas.draw()
            return

        dates = [d["date"][5:] for d in weekly]  # MM-DD
        likes = [d.get("likes", 0) for d in weekly]
        follows = [d.get("follows", 0) for d in weekly]
        tweets = [d.get("tweets", 0) for d in weekly]
        rts = [d.get("retweets", 0) for d in weekly]

        x = range(len(dates))
        bar_width = 0.15

        ax.bar([i - bar_width * 2 for i in x], likes, bar_width, color=FG_ROSE,
               label="LIKES")
        ax.bar([i - bar_width for i in x], follows, bar_width, color=FG_CYAN,
               label="FOLLOWS")
        ax.bar(list(x), tweets, bar_width, color=FG_PURPLE,
               label="TWEETS")
        ax.bar([i + bar_width for i in x], rts, bar_width, color=FG_EMERALD,
               label="RTs")

        ax.set_xticks(list(x))
        ax.set_xticklabels(dates, fontsize=7, color=FG_DIM)
        ax.tick_params(axis="y", labelsize=7, colors=FG_DIM)
        ax.legend(fontsize=7, loc="upper left", facecolor=BG_CARD,
                  edgecolor=STR_BORDER, labelcolor=FG_WHITE)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(STR_BORDER)
        ax.spines["bottom"].set_color(STR_BORDER)

        self.fig.tight_layout(pad=0.5)
        self.chart_canvas.draw()

    # ===================== SETTINGS PAGE =====================
    def _build_settings(self):
        parent = self.pages["settings"]

        # Scrollable canvas
        canvas = tk.Canvas(parent, bg=BG_DARK, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG_DARK)

        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw", width=620)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=8)
        scrollbar.pack(side="right", fill="y", pady=8)

        # Mousewheel scroll — Fix: bind only when cursor is inside
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        canvas.bind("<Enter>", lambda _: canvas.bind_all("<MouseWheel>", _on_mousewheel))
        canvas.bind("<Leave>", lambda _: canvas.unbind_all("<MouseWheel>"))

        # === Temel Ayarlar ===
        self._make_section_header(inner, "🏷️  CORE CONFIGURATION")
        self.hashtags_entry = self._make_setting_box(
            inner, "HASHTAGS (COMMA SEPARATED)",
            ", ".join(self.settings["hashtags"]))
        self.competitors_entry = self._make_setting_box(
            inner, "COMPETITOR ACCOUNTS",
            ", ".join(self.settings.get("competitors", [])))

        # === Toggles ===
        self._make_section_header(inner, "🔄  AUTOMATION ENGINE")
        
        toggle_frame = tk.Frame(inner, bg=BG_DARK)
        toggle_frame.pack(fill="x", pady=5)

        self.stealth_var = tk.BooleanVar(value=self.settings.get("stealth_mode", False))
        self._make_toggle(toggle_frame, "👻  STEALTH MODE (HEADLESS)",
                          self.stealth_var, FG_AMBER)

        self.toggle_vars = {}
        toggles = [
            ("auto_tweet", "🐦  Otomatik Tweet & Yanıt"),
            ("auto_unfollow", "🚪  Unfollow (Takip Etmeyenler)"),
            ("auto_follow_back", "🤝  Geri Takip (Bildirimler)"),
            ("sports_news_mode", "🏆  Spor Gündemi Paylaşımı"),
            ("ai_mode", "🧠  Gemini AI Akıllı Etkileşim")
        ]
        for key, label in toggles:
            v = tk.BooleanVar(value=self.settings.get(key, True))
            self._make_toggle(inner, label, v, FG_WHITE)
            self.toggle_vars[key] = v

        # === Zamanlama ===
        self._make_section_header(inner, "⏰  Zamanlama")
        schedule_frame = tk.Frame(inner, bg=BG_CARD, highlightbackground="#30363d",
                                  highlightthickness=1)
        schedule_frame.pack(fill="x", pady=4)

        sf_inner = tk.Frame(schedule_frame, bg=BG_CARD)
        sf_inner.pack(fill="x", padx=12, pady=8)
        tk.Label(sf_inner, text="Aktif Saatler:", font=("Segoe UI", 9),
                 bg=BG_CARD, fg=FG_DIM).pack(side="left")

        self.hour_start_var = tk.IntVar(value=self.settings.get("active_hours_start", 0))
        self.hour_end_var = tk.IntVar(value=self.settings.get("active_hours_end", 24))

        tk.Spinbox(sf_inner, from_=0, to=23, width=4, textvariable=self.hour_start_var,
                   font=("Segoe UI", 10), bg=BG_INPUT, fg=FG_WHITE,
                   buttonbackground=BG_CARD).pack(side="left", padx=(8, 2))
        tk.Label(sf_inner, text="—", bg=BG_CARD, fg=FG_DIM,
                 font=("Segoe UI", 10)).pack(side="left")
        tk.Spinbox(sf_inner, from_=0, to=24, width=4, textvariable=self.hour_end_var,
                   font=("Segoe UI", 10), bg=BG_INPUT, fg=FG_WHITE,
                   buttonbackground=BG_CARD).pack(side="left", padx=(2, 8))
        tk.Label(sf_inner, text="(0-24 = 7/24)", font=("Segoe UI", 8),
                 bg=BG_CARD, fg=FG_DIM).pack(side="left", padx=4)

        # Akıllı Unfollow Gün
        uf_frame = tk.Frame(schedule_frame, bg=BG_CARD)
        uf_frame.pack(fill="x", padx=12, pady=(0, 8))
        tk.Label(uf_frame, text="Akıllı Unfollow (gün):", font=("Segoe UI", 9),
                 bg=BG_CARD, fg=FG_DIM).pack(side="left")
        self.smart_unfollow_var = tk.IntVar(
            value=self.settings.get("smart_unfollow_days", 2))
        tk.Spinbox(uf_frame, from_=1, to=30, width=4,
                   textvariable=self.smart_unfollow_var,
                   font=("Segoe UI", 10), bg=BG_INPUT, fg=FG_WHITE,
                   buttonbackground=BG_CARD).pack(side="left", padx=(8, 4))
        tk.Label(uf_frame, text="gün sonra takipten çık",
                 font=("Segoe UI", 8), bg=BG_CARD, fg=FG_DIM).pack(side="left")

        # === Limitler ===
        self._make_section_header(inner, "📊  Günlük Limitler")
        limit_frame = tk.Frame(inner, bg=BG_CARD, highlightbackground="#30363d",
                               highlightthickness=1)
        limit_frame.pack(fill="x", pady=4)
        
        self.limit_vars = {}
        limits_data = [
            ("daily_like_limit", "❤️ Beğeni Limiti", 400),
            ("daily_follow_limit", "👥 Takip Limiti", 200),
            ("daily_unfollow_limit", "🚪 Unfollow Limiti", 100),
            ("daily_tweet_limit", "🐦 Tweet Limiti", 50),
            ("daily_rt_limit", "🔄 Retweet Limiti", 100)
        ]
        
        for i, (key, label, default) in enumerate(limits_data):
            row = tk.Frame(limit_frame, bg=BG_CARD)
            row.pack(fill="x", padx=12, pady=4)
            tk.Label(row, text=label, font=("Segoe UI", 9),
                     bg=BG_CARD, fg=FG_DIM, width=15, anchor="w").pack(side="left")
            v = tk.IntVar(value=self.settings.get(key, default))
            tk.Spinbox(row, from_=1, to=1000, width=6, textvariable=v,
                       font=("Segoe UI", 10), bg=BG_INPUT, fg=FG_WHITE,
                       buttonbackground=BG_CARD).pack(side="left", padx=8)
            self.limit_vars[key] = v

        # === Haber Ayarları ===
        self._make_section_header(inner, "📰  Haber Botu Ayarları")
        news_f = tk.Frame(inner, bg=BG_CARD, highlightbackground="#30363d", highlightthickness=1)
        news_f.pack(fill="x", pady=4)
        
        nf_inner = tk.Frame(news_f, bg=BG_CARD)
        nf_inner.pack(fill="x", padx=12, pady=8)
        tk.Label(nf_inner, text="Haber Kontrol Sıklığı (dk):", font=("Segoe UI", 9),
                 bg=BG_CARD, fg=FG_DIM).pack(side="left")

        self.news_interval_var = tk.IntVar(value=self.settings.get("news_check_interval", 60))
        tk.Spinbox(nf_inner, from_=10, to=1440, width=6, textvariable=self.news_interval_var,
                   font=("Segoe UI", 10), bg=BG_INPUT, fg=FG_WHITE,
                   buttonbackground=BG_CARD).pack(side="left", padx=8)

        # === Proxy ===
        self._make_section_header(inner, "🌐  Proxy")
        self.proxy_entry = self._make_setting_box(
            inner, "Proxy (örn: http://ip:port veya socks5://ip:port)",
            self.settings.get("proxy", ""))

        # === AI Configuration ===
        self._make_section_header(inner, "🧠  AI Engine (Gemini)")
        self.gemini_key_entry = self._make_setting_box(
            inner, "GOOGLE GEMINI API KEY",
            self.settings.get("gemini_api_key", ""))

        # === Webhook ===
        self._make_section_header(inner, "🔔  Bildirimler (Webhook)")

        wh_frame = tk.Frame(inner, bg=BG_CARD, highlightbackground="#30363d",
                            highlightthickness=1)
        wh_frame.pack(fill="x", pady=4)

        wh_inner = tk.Frame(wh_frame, bg=BG_CARD)
        wh_inner.pack(fill="x", padx=12, pady=8)
        tk.Label(wh_inner, text="Tür:", font=("Segoe UI", 9),
                 bg=BG_CARD, fg=FG_DIM).pack(side="left")

        self.webhook_type_var = tk.StringVar(
            value=self.settings.get("webhook_type", "disabled"))
        for val, txt in [("disabled", "Kapalı"), ("telegram", "Telegram"),
                         ("discord", "Discord")]:
            tk.Radiobutton(wh_inner, text=txt, variable=self.webhook_type_var,
                           value=val, bg=BG_CARD, fg=FG_WHITE,
                           selectcolor=BG_INPUT, activebackground=BG_CARD,
                           activeforeground=FG_WHITE,
                           font=("Segoe UI", 9)).pack(side="left", padx=6)

        self.webhook_url_entry = self._make_setting_box(
            inner, "Discord Webhook URL",
            self.settings.get("webhook_url", ""))
        self.telegram_token_entry = self._make_setting_box(
            inner, "Telegram Bot Token",
            self.settings.get("telegram_token", ""))
        self.telegram_chatid_entry = self._make_setting_box(
            inner, "Telegram Chat ID",
            self.settings.get("telegram_chat_id", ""))

        # === Kaydet Butonu ===
        tk.Button(inner, text="💾  AYARLARI KAYDET", command=self.save_settings_gui,
                  font=("Segoe UI", 11, "bold"), bg=ACCENT, fg=FG_WHITE,
                  relief="flat", padx=20, pady=8, cursor="hand2").pack(pady=15)

    def _make_section_header(self, parent, text):
        """Ayarlar bölüm başlığı."""
        f = tk.Frame(parent, bg=BG_DARK)
        f.pack(fill="x", pady=(20, 5))
        
        tk.Label(f, text="◣", font=("Segoe UI", 12), bg=BG_DARK, fg=FG_CYAN).pack(side="left")
        tk.Label(f, text=text, font=("Segoe UI", 10, "bold"),
                 bg=BG_DARK, fg=FG_CYAN).pack(side="left", padx=5)
        line = tk.Frame(f, bg=STR_BORDER, height=1)
        line.pack(side="left", fill="x", expand=True, padx=(10, 0))

    def _make_toggle(self, parent, label, var, color):
        """Checkbox toggle."""
        tk.Checkbutton(parent, text=label, variable=var, font=("Segoe UI", 9),
                       bg=BG_DARK, fg=color, selectcolor=BG_INPUT,
                       activebackground=BG_DARK, activeforeground=color).pack(anchor="w")

    def _make_setting_box(self, parent, label, value):
        f = tk.Frame(parent, bg=BG_CARD)
        f.pack(fill="x", pady=5)
        
        tk.Label(f, text=label, font=("Segoe UI", 8, "bold"), bg=BG_CARD,
                 fg=FG_DIM).pack(anchor="w", padx=15, pady=(10, 2))
        
        e_frame = tk.Frame(f, bg=BG_INPUT, highlightthickness=1, highlightbackground=STR_BORDER)
        e_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        e = tk.Entry(e_frame, font=("Segoe UI", 10), bg=BG_INPUT, fg=FG_WHITE,
                     relief="flat", insertbackground=FG_CYAN)
        e.insert(0, value)
        e.pack(fill="x", padx=10, pady=5)
        return e

    def save_settings_gui(self):
        self.settings["hashtags"] = [
            h.strip() for h in self.hashtags_entry.get().split(",") if h.strip()]
        self.settings["competitors"] = [
            c.strip() for c in self.competitors_entry.get().split(",") if c.strip()]
        self.settings["stealth_mode"] = self.stealth_var.get()
        for k, v in self.toggle_vars.items():
            self.settings[k] = v.get()

        # Yeni ayarlar
        self.settings["active_hours_start"] = self.hour_start_var.get()
        self.settings["active_hours_end"] = self.hour_end_var.get()
        self.settings["smart_unfollow_days"] = self.smart_unfollow_var.get()
        self.settings["proxy"] = self.proxy_entry.get().strip()
        self.settings["webhook_type"] = self.webhook_type_var.get()
        self.settings["webhook_url"] = self.webhook_url_entry.get().strip()
        self.settings["telegram_token"] = self.telegram_token_entry.get().strip()
        self.settings["telegram_chat_id"] = self.telegram_chatid_entry.get().strip()
        self.settings["gemini_api_key"] = self.gemini_key_entry.get().strip()
        self.settings["ai_mode"] = self.toggle_vars["ai_mode"].get()
        self.settings["sports_news_mode"] = self.toggle_vars.get("sports_news_mode", tk.BooleanVar(value=False)).get()
        self.settings["news_check_interval"] = self.news_interval_var.get()

        # Limitler
        for k, v in self.limit_vars.items():
            self.settings[k] = v.get()

        save_settings(self.settings)

        # Çalışan bota da güncelle
        if self.bot:
            self.bot.update_settings(self.settings)

        messagebox.showinfo("Başarılı", "Ayarlar kaydedildi!")

    # ===================== CREATOR PAGE =====================
    def _build_tweet_editor(self):
        parent = self.pages["creator"]
        container = tk.Frame(parent, bg=BG_DARK)
        container.pack(fill="both", expand=True, padx=20, pady=15)
        
        tk.Label(container, text="CUSTOM CONTENT STREAM", font=("Segoe UI", 10, "bold"),
                 bg=BG_DARK, fg=FG_CYAN).pack(anchor="w", pady=(0, 10))
        
        # Editor Wrapper
        editor_frame = tk.Frame(container, bg=BG_DARK, highlightthickness=1, 
                                highlightbackground=STR_BORDER)
        editor_frame.pack(fill="both", expand=True)

        self.tweet_text = tk.Text(
            editor_frame, font=("Segoe UI", 11), bg="#0D1117", fg=FG_WHITE,
            relief="flat", undo=True, insertbackground=FG_CYAN, padx=15, pady=15)
        self.tweet_text.pack(fill="both", expand=True)

        if self.settings.get("custom_tweets"):
            self.tweet_text.insert("1.0", "\n".join(self.settings["custom_tweets"]))

        # Action Bar
        action_bar = tk.Frame(container, bg=BG_DARK)
        action_bar.pack(fill="x", pady=(15, 0))
        
        tk.Label(action_bar, text="TIP: ONE TWEET PER LINE", font=("Segoe UI", 8, "bold"),
                 bg=BG_DARK, fg=FG_DIM).pack(side="left")
        
        tk.Button(action_bar, text="💾  SYNC CONTENT", command=self.save_custom_tweets,
                  font=("Segoe UI", 10, "bold"), bg=ACCENT, fg=FG_WHITE,
                  activebackground="#1E3CC3", relief="flat", padx=25, pady=8, 
                  cursor="hand2").pack(side="right")

    def save_custom_tweets(self):
        text = self.tweet_text.get("1.0", "end").strip()
        tweets = [t.strip() for t in text.split("\n") if t.strip()]
        self.settings["custom_tweets"] = tweets
        save_settings(self.settings)
        if self.bot:
            self.bot.update_settings(self.settings)
        messagebox.showinfo("Başarılı", f"{len(tweets)} tweet şablonu kaydedildi!")

    # ===================== LOGS PAGE =====================
    def _build_log(self):
        """High Contrast SaaS Terminal."""
        parent = self.pages["logs"]
        self.log_area = scrolledtext.ScrolledText(
            parent, font=("Consolas", 10), bg="#090C10", fg=FG_CYAN, 
            relief="flat", highlightthickness=1, highlightbackground=STR_BORDER)
        self.log_area.pack(fill="both", expand=True, padx=15, pady=15)
        self.log_area.configure(state="disabled")
        
        # Color tags for log levels
        self.log_area.tag_configure("info", foreground=FG_EMERALD)
        self.log_area.tag_configure("error", foreground=FG_ROSE)
        self.log_area.tag_configure("warn", foreground=FG_AMBER)

        # Thread-safe redirector
        redirector = TextRedirector(self.log_area, self.root)
        sys.stdout = redirector
        sys.stderr = redirector

        import logging
        bot_logger = logging.getLogger("kanaks_bot")
        bot_logger.handlers.clear()
        gui_handler = logging.StreamHandler(redirector)
        gui_handler.setFormatter(logging.Formatter('[%(asctime)s] %(message)s', datefmt='%H:%M:%S'))
        bot_logger.addHandler(gui_handler)

    # ===================== STATS UPDATE =====================
    def update_stats(self):
        """İstatistikleri güncelle (thread-safe, tüm barlar)."""
        if self.bot:
            stats = self.bot.stats
            # Sayısal kartları güncelle
            self.like_card.config(text=str(stats["likes"]))
            self.follow_card.config(text=str(stats["follows"]))
            self.unfollow_card.config(text=str(stats["unfollows"]))
            self.tweet_card.config(text=str(stats["tweets"]))
            self.rt_card.config(text=str(stats.get("retweets", 0)))
            self.quote_card.config(text=str(stats.get("quotes", 0)))
            self.error_card.config(text=str(stats["errors"]))

        today = db.get_today_counts()

        # Geri takip oranı
        fb_rate = db.get_followback_rate()
        self.fb_rate_card.config(text=f"{fb_rate}%")

        # Limit barlarını güncelle
        self._update_limit_bar(self.l_bar, today["likes"], self.settings.get("daily_like_limit", 400))
        self._update_limit_bar(self.f_bar, today["follows"], self.settings.get("daily_follow_limit", 200))
        self._update_limit_bar(self.u_bar, today["unfollows"], self.settings.get("daily_unfollow_limit", 100))
        self._update_limit_bar(self.t_bar, today["tweets"], self.settings.get("daily_tweet_limit", 50))
        self._update_limit_bar(self.rt_bar, today.get("retweets", 0), self.settings.get("daily_rt_limit", 100))

        # Grafiği güncelle (her 10. güncelleme)
        if hasattr(self, '_stats_update_count'):
            self._stats_update_count += 1
        else:
            self._stats_update_count = 0

        if self._stats_update_count % 10 == 0:
            self._draw_chart()

        if self.bot and self.bot.is_running:
            self.root.after(3000, self.update_stats)

    def _update_limit_bar(self, bar, cur, mx):
        pct = min(cur / max(mx, 1), 1.0)
        color = FG_CYAN if pct < 0.6 else (FG_AMBER if pct < 0.85 else FG_ROSE)
        
        # Calculate width relative to parent bar_bg
        parent_width = bar["bg"].winfo_width()
        if parent_width <= 1: parent_width = 300 # Fallback
        
        bar["fill"].config(bg=color)
        bar["fill"].place(width=int(pct * parent_width))
        bar["label"].config(text=f"{cur} / {mx}", fg=color if pct > 0.85 else FG_WHITE)

    # ===================== BOT CONTROL =====================
    def run_bot_logic(self):
        u = self.username_entry.get().strip()
        p = self.password_entry.get().strip()
        if not u or not p:
            self._safe_status("  ❌  Kullanıcı adı ve şifre gerekli!", FG_ROSE)
            self._safe_btn_state(tk.NORMAL, tk.DISABLED)
            return

        self.bot = KanaksBot(u, p, headless=self.settings.get("stealth_mode", False),
                             settings=self.settings)
        self.bot.is_running = True
        self._cycle_count = 0

        try:
            stealth = "AÇIK" if self.bot.headless else "KAPALI"
            print(f"Bot başlatıldı (Hayalet Modu: {stealth})")
            self._safe_status("  🌐  Tarayıcı açılıyor...", FG_CYAN)
            if not self.bot.start_browser():
                self._safe_status("  ❌  Tarayıcı açılamadı!", FG_ROSE)
                self._safe_btn_state(tk.NORMAL, tk.DISABLED)
                return

            if not self.bot.check_already_logged_in():
                self._safe_status("  🔑  Giriş yapılıyor...", FG_WHITE)
                if not self.bot.login():
                    self._safe_status("  ❌  Giriş başarısız!", FG_ROSE)
                    self._safe_btn_state(tk.NORMAL, tk.DISABLED)
                    return

            print("Bot aktif! Pencereyi kapatırsan arka planda çalışacak.")
            self._safe_status("  ✅  Çalışıyor!", FG_EMERALD)

            while self.bot.is_running:
                self._cycle_count += 1
                self._safe_status(
                    f"  🔄  Döngü #{self._cycle_count} aktif...", FG_CYAN)

                res = self.bot.run_cycle()

                if res == "challenge":
                    self._safe_status("  🚨  DOĞRULAMA GEREKİYOR - DURDURULDU", FG_ROSE)
                    print("🚨 Twitter doğrulama (Captcha/Challenge) istedi! Bot güvenliğiniz için durduruldu.")
                    self.bot.is_running = False
                    break

                if res == "all_limits_full":
                    self._safe_status("  🏁  GÜNLÜK LİMİTLER DOLDU", FG_EMERALD)
                    print("🏁 Tüm günlük limitler doldu. Yarın tekrar görüşmek üzere!")
                    self.bot.is_running = False
                    break

                if res == "sleep":
                    self._safe_status("  🌙  Aktif saat dışı — uyuyor...", FG_PURPLE)
                    for _ in range(600):
                        if not self.bot or not self.bot.is_running:
                            break
                        time.sleep(1)
                    continue

                if res == "cooldown":
                    self._safe_status("  ❄️  Soğuma modu — bekleniyor...", FG_PURPLE)
                    for _ in range(300):
                        if not self.bot.is_running:
                            break
                        time.sleep(1)
                    continue

                wait = random.randint(
                    self.settings.get("cycle_delay_min", 180),
                    self.settings.get("cycle_delay_max", 360))
                self._safe_status(
                    f"  ⏳  {wait}sn bekleniyor...", FG_AMBER)
                for _ in range(wait):
                    if not self.bot.is_running:
                        break
                    time.sleep(1)

        except Exception as e:
            logger.error(f"Kritik hata: {e}")
            self._safe_status(f"  ❌  Kritik hata: {str(e)[:50]}", FG_ROSE)
        finally:
            if self.bot:
                self.bot.stop()
            self._safe_status("  ⏹  Durduruldu", FG_ROSE)
            self._safe_btn_state(tk.NORMAL, tk.DISABLED)

    def start_bot(self):
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.bot_thread = threading.Thread(target=self.run_bot_logic, daemon=True)
        self.bot_thread.start()
        self.root.after(3000, self.update_stats)

    def stop_bot(self):
        if self.bot:
            self.bot.is_running = False
        self._safe_status("  ⏳  Durduruluyor...", FG_AMBER)
        print("Durduruluyor...")


    def _on_mode_change(self):
        self.settings["active_mode"] = self.mode_var.get()
        save_settings(self.settings)
        self._update_mode_ui()
        if self.bot:
            self.bot.update_settings(self.settings)
        print(f"Mod Değiştirildi: {self.settings['active_mode'].upper()}")

    def _update_mode_ui(self):
        if self.mode_var.get() == "follower":
            self.follower_btn.config(bg=BG_INPUT, fg=FG_EMERALD)
            self.eksi_btn.config(bg=BG_CARD, fg=FG_WHITE)
        else:
            self.eksi_btn.config(bg=BG_INPUT, fg=FG_CYAN)
            self.follower_btn.config(bg=BG_CARD, fg=FG_WHITE)

if __name__ == "__main__":
    root = tk.Tk()
    app = BotGUI(root)
    root.mainloop()
