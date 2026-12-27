import os, sys

base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
os.environ["PATH"] = base + os.pathsep + os.environ.get("PATH", "")
if hasattr(os, "add_dll_directory") and os.path.isdir(base):
    os.add_dll_directory(base)
import sys, os, time, json, locale, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import tuner_scanner
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QListWidgetItem, QLineEdit, QLabel,
    QFileDialog, QMessageBox, QSlider, QSplitter, QComboBox, QFrame, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon, QKeySequence, QShortcut

try:
    locale.setlocale(locale.LC_NUMERIC, "C")
except Exception:
    pass
os.environ["LC_NUMERIC"] = "C"

if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    os.environ["PATH"] = sys._MEIPASS + os.pathsep + os.environ.get("PATH", "")

import mpv

BAD = ('gorlovka', 'горловка', 'оплот', 'юнион', 'луганск 24', 'первый республиканский', 'таврия', 'за! тв', 'за!тв', 'крым 24', 'миллет', 'новороссия', 'tvg-country="ru"', '.ru/', '.ru:', 'russia', 'россия', 'первый канал', 'нтв', 'ртр', 'звезда', 'рен тв', 'тнт', 'стс', 'матч тв', 'rt.com', 'sputnik', 'соловьев')
is_blocked = lambda t: any(k in t.lower() for k in BAD)

WALLPAPERS_40 = [
    ("01. Нічний Графіт", "#0d1117", "#161b22", "#ff8800", "#e6edf3"),
    ("02. Кіберпанк Неон", "#0b0618", "#170d33", "#ff007f", "#f3e8ff"),
    ("03. Смарагдова Ніч", "#061712", "#0d2b22", "#10b981", "#ecfdf5"),
    ("04. Королівський Синій", "#081226", "#102247", "#3b82f6", "#eff6ff"),
    ("05. Золотий Захід", "#1a1108", "#2e1e0e", "#f59e0b", "#fffbeb"),
    ("06. Рубіновий Оксамит", "#1a080c", "#300f17", "#f43f5e", "#fff1f2"),
    ("07. Північне Сяйво", "#07191d", "#0e3138", "#06b6d4", "#ecfeff"),
    ("08. Фіолетовий Космос", "#13091f", "#24123b", "#a855f7", "#faf5ff"),
    ("09. Сталевий Титан", "#121417", "#1e2227", "#94a3b8", "#f8fafc"),
    ("10. Українське Небо", "#08182e", "#102c54", "#ffd700", "#f0f9ff"),
    ("11. Вулканічний Попіл", "#171211", "#29201e", "#ea580c", "#fff7ed"),
    ("12. Глибокий Океан", "#051622", "#0b2c42", "#0ea5e9", "#f0f9ff"),
    ("13. Лісовий Мох", "#0c170b", "#172b15", "#84cc16", "#f7fee7"),
    ("14. Аметистовий Вечір", "#180b24", "#2b1440", "#c084fc", "#faf5ff"),
    ("15. Бурштиновий Мед", "#1c1406", "#33250b", "#eab308", "#fefce8"),
    ("16. Темний Шоколад", "#170f0b", "#291b14", "#d97706", "#fffbeb"),
    ("17. Арктичний Лід", "#0a191f", "#14303b", "#38bdf8", "#f0f9ff"),
    ("18. Матриця Код", "#041206", "#09240d", "#22c55e", "#dcfce7"),
    ("19. Сакура Ніч", "#1c0b15", "#331426", "#ec4899", "#fdf2f8"),
    ("20. Мідний Світанок", "#19100b", "#2e1d14", "#f97316", "#fff7ed"),
    ("21. Ультрамарин", "#090d26", "#121a4a", "#6366f1", "#eef2ff"),
    ("22. Бірюзова Лагуна", "#061a19", "#0c3331", "#14b8a6", "#f0fdfa"),
    ("23. Гранатовий Сік", "#1c070b", "#330d14", "#e11d48", "#fff1f2"),
    ("24. Срібний Місяць", "#14151a", "#23252e", "#cbd5e1", "#f8fafc"),
    ("25. Оливковий Сад", "#12170a", "#222b13", "#a3e635", "#f7fee7"),
    ("26. Індиго Шторм", "#0d0a24", "#191445", "#818cf8", "#eef2ff"),
    ("27. Кораловий Риф", "#1c0d0c", "#331816", "#fb7185", "#fff1f2"),
    ("28. Нефритовий Камінь", "#071a14", "#0e3327", "#34d399", "#ecfdf5"),
    ("29. Темна Лаванда", "#150e24", "#261a40", "#a78bfa", "#f5f3ff"),
    ("30. Піщана Буря", "#1a150b", "#2e2514", "#fbbf24", "#fffbeb"),
    ("31. Кавовий Еспресо", "#140e0a", "#241912", "#b45309", "#fef3c7"),
    ("32. Неоновий Лайм", "#0d1707", "#192b0e", "#a3e635", "#ecfccb"),
    ("33. Синій Сапфір", "#071124", "#0e2145", "#2563eb", "#dbeafe"),
    ("34. Фуксія Драйв", "#1c0819", "#330f2e", "#d946ef", "#fdf4ff"),
    ("35. Хвойний Ліс", "#08170e", "#102b1b", "#059669", "#d1fae5"),
    ("36. Бронзовий Вік", "#17120a", "#292012", "#d97706", "#fef3c7"),
    ("37. Грозова Хмара", "#0f131a", "#1c2430", "#64748b", "#f1f5f9"),
    ("38. Червоний Марс", "#1c0907", "#33110d", "#ef4444", "#fee2e2"),
    ("39. Аквамарин", "#07191c", "#0e3036", "#22d3ee", "#cffafe"),
    ("40. Класичний Обсидіан", "#09090b", "#18181b", "#ff8800", "#fafafa")
]

LANGS_7 = {
    "UA": {"src_ua": "Україна + 2027", "src_wd": "Світ (Без РФ)", "all_g": "Всі жанри", "search": "Пошук каналу...", "mag": "Магніт UA", "rev": "Ревізор", "open": ".m3u8", "shot": "Кадр", "fs": "Екран", "skin": "Шпалери", "ready": "Готовий до ефіру", "live": "В ефірі", "vol": "Гучність", "mute": "Звук вимкнено", "pause": "Пауза", "saved_shot": "Скріншот збережено"},
    "EN": {"src_ua": "Ukraine + 2027", "src_wd": "World (No RU)", "all_g": "All genres", "search": "Search channel...", "mag": "UA Magnet", "rev": "Auditor", "open": ".m3u8", "shot": "Snap", "fs": "Full", "skin": "Theme", "ready": "Ready to stream", "live": "Live", "vol": "Volume", "mute": "Muted", "pause": "Paused", "saved_shot": "Screenshot saved"},
    "RO": {"src_ua": "Ucraina + 2027", "src_wd": "Lume (Fără RU)", "all_g": "Toate genurile", "search": "Caută canal...", "mag": "Magnet UA", "rev": "Auditor", "open": ".m3u8", "shot": "Captură", "fs": "Ecran", "skin": "Tapet", "ready": "Gata de redare", "live": "În direct", "vol": "Volum", "mute": "Mut", "pause": "Pauză", "saved_shot": "Captură salvată"},
    "PL": {"src_ua": "Ukraina + 2027", "src_wd": "Świat (Bez RU)", "all_g": "Wszystkie gatunki", "search": "Szukaj kanału...", "mag": "Magnes UA", "rev": "Rewizor", "open": ".m3u8", "shot": "Zrzut", "fs": "Pełny", "skin": "Tapeta", "ready": "Gotowy do gry", "live": "Na żywo", "vol": "Głośność", "mute": "Wyciszony", "pause": "Pauza", "saved_shot": "Zrzut zapisany"},
    "DE": {"src_ua": "Ukraine + 2027", "src_wd": "Welt (Ohne RU)", "all_g": "Alle Genres", "search": "Kanal suchen...", "mag": "UA Magnet", "rev": "Prüfer", "open": ".m3u8", "shot": "Foto", "fs": "Vollbild", "skin": "Design", "ready": "Bereit", "live": "Live", "vol": "Lautstärke", "mute": "Stumm", "pause": "Pause", "saved_shot": "Screenshot gespeichert"},
    "ES": {"src_ua": "Ucrania + 2027", "src_wd": "Mundo (Sin RU)", "all_g": "Todos los géneros", "search": "Buscar canal...", "mag": "Imán UA", "rev": "Revisor", "open": ".m3u8", "shot": "Captura", "fs": "Pantalla", "skin": "Fondo", "ready": "Listo", "live": "En vivo", "vol": "Volumen", "mute": "Silenciado", "pause": "Pausa", "saved_shot": "Captura guardada"},
    "FR": {"src_ua": "Ukraine + 2027", "src_wd": "Monde (Sans RU)", "all_g": "Tous les genres", "search": "Chercher chaîne...", "mag": "Aimant UA", "rev": "Auditeur", "open": ".m3u8", "shot": "Capture", "fs": "Plein écran", "skin": "Thème", "ready": "Prêt", "live": "En direct", "vol": "Volume", "mute": "Muet", "pause": "Pause", "saved_shot": "Capture enregistrée"}
}

YT_HANDLES = [
    ("Суспільне Новини", "SuspilneNews"), ("Перший (Суспільне)", "PershyiUA"),
    ("Суспільне Культура", "SuspilneKultura"), ("Еспресо TV", "EspresoTV"),
    ("24 Канал", "24ChannelUA"), ("Прямий", "pryamiy"), ("5 Канал", "5channel"),
    ("УНІАН ТБ", "unian"), ("FreeДОМ", "FREEDOM_UA"), ("Ми — Україна", "weukrainetv"),
    ("Київ24", "kyiv24live"), ("Армія TV", "army_tv_ua"), ("Рада", "RadaTVchannel"),
    ("НТА (Львів)", "NTAchannel"), ("Перший Західний", "1zahid"),
    ("MostVideo.TV", "MostVideoTV"), ("XSPORT", "XSPORTUA"),
    ("Радіо Свобода Україна", "RadioSvobodaUkraine"), ("DW Українською", "DWUkrainian")
]

class VideoFrame(QFrame):
    def __init__(self, parent_win):
        super().__init__(parent_win)
        self.pw = parent_win
        self.setStyleSheet("background:#000; border-radius:6px;")
    def mouseDoubleClickEvent(self, e):
        self.pw.toggle_fs()

class MaxiTVPlayer(QMainWindow):
    sig_hit = pyqtSignal(object, int, int, int, int, bool)
    sig_tick = pyqtSignal(int, int, int, int, str)
    sig_done = pyqtSignal(int, int)

    def __init__(self):
        super().__init__()
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.expanduser("~/.local/share/maxi-tv")
        os.makedirs(self.data_dir, exist_ok=True)
        self.my_build = os.path.join(self.base_dir, "my_custom_build.m3u8")
        self.ua_2027 = os.path.join(self.base_dir, "ua playlist 2027.m3u8")
        self.wd_2026 = os.path.join(self.base_dir, "MAXI_TV_Ukraine_and_World_2026.m3u8")
        self.del_p = os.path.join(self.data_dir, "deleted_urls.json")
        try:
            self.deleted_urls = set(json.load(open(self.del_p, encoding="utf-8")))
        except Exception:
            self.deleted_urls = set()
        self.channels = []
        self.skin_idx = 0
        self.lang = "UA"

        self.setWindowTitle("MAXI TV Player — Ukraine + 2027 Edition")
        self.setWindowIcon(QIcon(os.path.expanduser("~/.local/share/icons/hicolor/scalable/apps/maxi-tv.svg")))
        self.resize(1040, 640)

        cw = QWidget()
        self.setCentralWidget(cw)
        ml = QVBoxLayout(cw)
        ml.setContentsMargins(6, 6, 6, 6)
        ml.setSpacing(5)

        top1 = QHBoxLayout()
        top1.setSpacing(4)
        self.lb_brand = QLabel("MAXI TV")
        top1.addWidget(self.lb_brand)

        self.cb_src = QComboBox()
        self.cb_src.addItems(["Моя Збірка (Головна)", "Україна + 2027", "Світ (Без РФ)"])
        self.cb_src.currentIndexChanged.connect(self.on_src)
        top1.addWidget(self.cb_src)

        self.cb_genre = QComboBox()
        self.cb_genre.addItems([
            "Всі жанри", "1. Суспільні", "2. Розважальні", "3. Новини",
            "4. Кіно", "5. Дитячі", "6. Музичні", "7. Спорт", "8. Регіональні", "[YT-LIVE]"
        ])
        self.cb_genre.currentIndexChanged.connect(self.filter_ch)
        top1.addWidget(self.cb_genre)

        self.cb_lang = QComboBox()
        self.cb_lang.addItems(["UA", "EN", "RO", "PL", "DE", "ES", "FR"])
        self.cb_lang.currentTextChanged.connect(self.set_lang)
        top1.addWidget(self.cb_lang)

        self.ed = QLineEdit()
        self.ed.setPlaceholderText("Пошук каналу...")
        self.ed.textChanged.connect(self.filter_ch)
        top1.addWidget(self.ed, 1)
        ml.addLayout(top1)

        top2 = QHBoxLayout()
        top2.setSpacing(4)
        self.b_prev = QPushButton("<<")
        self.b_prev.clicked.connect(lambda: self.step_channel(-1))
        top2.addWidget(self.b_prev)

        self.b_play = QPushButton("|| / >")
        self.b_play.clicked.connect(self.toggle_pause)
        top2.addWidget(self.b_play)

        self.b_next = QPushButton(">>")
        self.b_next.clicked.connect(lambda: self.step_channel(1))
        top2.addWidget(self.b_next)

        self.b_mag = QPushButton("Магніт UA")
        self.b_mag.clicked.connect(self.run_magnet)
        top2.addWidget(self.b_mag)

        self.b_rev = QPushButton("Ревізор")
        self.b_rev.clicked.connect(self.run_revizor)
        top2.addWidget(self.b_rev)

        self.b_skin = QPushButton("Шпалери 1/40")
        self.b_skin.clicked.connect(self.next_skin)
        top2.addWidget(self.b_skin)

        self.b_shot = QPushButton("Кадр")
        self.b_shot.clicked.connect(self.take_screenshot)
        top2.addWidget(self.b_shot)

        self.b_op = QPushButton(".m3u8")
        self.b_op.clicked.connect(self.open_m3u)
        top2.addWidget(self.b_op)

        self.b_add_my = QPushButton("+ В збірку"); self.b_add_my.clicked.connect(self.add_to_my_build); top2.addWidget(self.b_add_my)
        self.b_up = QPushButton("▲"); self.b_up.clicked.connect(lambda: self.move_my_item(-1)); top2.addWidget(self.b_up)
        self.b_dn = QPushButton("▼"); self.b_dn.clicked.connect(lambda: self.move_my_item(1)); top2.addWidget(self.b_dn)
        self.b_del = QPushButton("Видалити"); self.b_del.clicked.connect(self.delete_selected); top2.addWidget(self.b_del)
        self.b_list = QPushButton("Список"); self.b_list.clicked.connect(self.toggle_list); top2.addWidget(self.b_list)
        self.b_fs = QPushButton("Екран")
        self.b_fs.clicked.connect(self.toggle_fs)
        top2.addWidget(self.b_fs)

        top2.addStretch(1)
        ml.addLayout(top2)
        self.pbar = QProgressBar(); self.pbar.setFixedHeight(16); self.pbar.setTextVisible(True); self.pbar.setFormat('Автопошук ТБ: %p%'); self.pbar.hide(); ml.addWidget(self.pbar)

        sp = QSplitter(Qt.Orientation.Horizontal); self.sp = sp; sp.setChildrenCollapsible(False)
        self.vf = VideoFrame(self)
        sp.addWidget(self.vf)

        self.lw = QListWidget()
        self.lw.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.lw.setMinimumWidth(260)
        self.lw.itemDoubleClicked.connect(self.play_item); self.lw.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu); self.lw.customContextMenuRequested.connect(self.show_list_menu)
        sp.addWidget(self.lw)
        sp.setSizes([750, 270])
        ml.addWidget(sp, 1)

        bot = QHBoxLayout()
        bot.setSpacing(6)
        self.lbl = QLabel("Готовий до ефіру")
        bot.addWidget(self.lbl, 1)

        self.b_mute = QPushButton("Звук")
        self.b_mute.clicked.connect(self.toggle_mute)
        bot.addWidget(self.b_mute)

        self.sl_vol = QSlider(Qt.Orientation.Horizontal)
        self.sl_vol.setRange(0, 130)
        self.sl_vol.setValue(90)
        self.sl_vol.setFixedWidth(120)
        self.sl_vol.valueChanged.connect(self.set_vol)
        bot.addWidget(self.sl_vol)
        ml.addLayout(bot)

        import shutil; ytdl_bin = shutil.which("yt-dlp") or os.path.expanduser("~/.local/share/maxi-tv-venv/bin/yt-dlp")
        self.player = mpv.MPV(
            wid=str(int(self.vf.winId())),
            vo="gpu,x11",
            hwdec="auto",
            keep_open="yes",
            network_timeout=20,
            cache="yes",
            demuxer_max_bytes="48M",
            hls_bitrate=2400000,
            ytdl=True,
            script_opts=f"ytdl_hook-ytdl_path={ytdl_bin}"
        )
        self.player.volume = 90
        self.sig_hit.connect(self._on_tuner_hit)
        self.sig_tick.connect(self._on_tuner_tick)
        self.sig_done.connect(self._on_tuner_finish)
        self.apply_skin(0)
        self.on_src(0)
        QShortcut(QKeySequence(Qt.Key.Key_Delete), self).activated.connect(self.delete_selected)


    def apply_skin(self, idx):
        self.skin_idx = idx % len(WALLPAPERS_40)
        name, bg, panel, accent, fg = WALLPAPERS_40[self.skin_idx]
        self.lb_brand.setStyleSheet(f"font-size:15px;font-weight:bold;color:{accent};padding-right:4px;")
        self.setStyleSheet(f"QMainWindow, QWidget {{ background-color: {bg}; color: {fg}; font-family: sans-serif; font-size: 12px; }} QPushButton {{ background-color: {panel}; color: {fg}; border: 1px solid {accent}; border-radius: 5px; padding: 4px 8px; font-weight: bold; }} QPushButton:hover {{ background-color: {accent}; color: {bg}; }} QPushButton:pressed {{ padding-top: 6px; padding-bottom: 2px; }} QComboBox, QLineEdit {{ background-color: {panel}; color: {fg}; border: 1px solid {accent}; border-radius: 5px; padding: 4px 6px; }} QListWidget {{ background-color: {panel}; color: {fg}; border: 1px solid {accent}; border-radius: 6px; outline: none; }} QListWidget::item {{ padding: 6px; border-bottom: 1px solid {bg}; }} QListWidget::item:selected {{ background-color: {accent}; color: {bg}; font-weight: bold; }} QListWidget::item:hover {{ background-color: {bg}; }} QProgressBar {{ background-color: {panel}; border: 1px solid {accent}; border-radius: 4px; text-align: center; color: {fg}; font-weight: bold; }} QProgressBar::chunk {{ background-color: {accent}; }} QSlider::groove:horizontal {{ height: 6px; background: {panel}; border: 1px solid {accent}; border-radius: 3px; }} QSlider::sub-page:horizontal {{ background: {accent}; border-radius: 3px; }} QSlider::handle:horizontal {{ background: {fg}; border: 2px solid {accent}; width: 14px; height: 14px; margin: -5px 0; border-radius: 8px; }} QSlider::handle:horizontal:hover {{ background: {accent}; }}")
        t = LANGS_7[self.lang]
        self.b_skin.setText(f"{t['skin']} {self.skin_idx+1}/40")


    def next_skin(self):
        self.apply_skin(self.skin_idx + 1)
        self.lbl.setText(f"Тема: {WALLPAPERS_40[self.skin_idx][0]}")

    def set_lang(self, code):
        if code not in LANGS_7: return
        self.lang = code
        t = LANGS_7[code]
        self.cb_src.setItemText(1, t["src_ua"])
        self.cb_src.setItemText(2, t["src_wd"])
        self.cb_genre.setItemText(0, t["all_g"])
        self.ed.setPlaceholderText(t["search"])
        self.b_mag.setText(t["mag"])
        self.b_rev.setText(t["rev"])
        self.b_op.setText(t["open"])
        self.b_shot.setText(t["shot"])
        self.b_fs.setText(t["fs"])
        self.b_skin.setText(f"{t['skin']} {self.skin_idx+1}/40")
        self.lbl.setText(t["ready"])

    def on_src(self, idx):
        if idx == 0:
            if os.path.exists(self.my_build) and os.path.getsize(self.my_build) > 25:
                self.load_file(self.my_build)
                return
            else:
                self.cb_src.setCurrentIndex(1)
                return
        target = self.ua_2027 if idx == 1 else self.wd_2026
        if not os.path.exists(target):
            for alt in (self.ua_2027, self.wd_2026, os.path.join(self.base_dir, "channels_ukraine.m3u8")):
                if os.path.exists(alt):
                    target = alt
                    break
        self.load_file(target)

    def load_file(self, path):
        if not path or not os.path.exists(path): return
        items = []
        lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()
        i = 0
        while i < len(lines):
            if lines[i].startswith("#EXTINF"):
                inf = lines[i].strip()
                url = lines[i+1].strip() if i+1 < len(lines) else ""
                i += 2
                if url.startswith("http") and url not in self.deleted_urls and not is_blocked(inf + " " + url):
                    grp = inf.split('group-title="')[1].split('"')[0] if 'group-title="' in inf else ""
                    name = inf.split(",")[-1].strip()
                    label = f"[{grp}] {name}" if grp and grp not in name else name
                    items.append((label, url))
            else:
                i += 1
        self.channels = items
        self.filter_ch()
        if self.lw.count() > 0 and self.player.idle_active:
            self.lw.setCurrentRow(0)
            self.play_item(self.lw.item(0))

    def filter_ch(self):
        q = self.ed.text().strip().lower()
        g = self.cb_genre.currentText()
        all_g = LANGS_7[self.lang]["all_g"]
        self.lw.clear()
        for idx, (n, u) in enumerate(self.channels, 1):
            if (g == all_g or g.lower() in n.lower()) and (not q or q in n.lower()):
                it = QListWidgetItem(f"{idx:02d}. {n}")
                it.setData(Qt.ItemDataRole.UserRole, (n, u))
                self.lw.addItem(it)

    def play_item(self, it):
        if not it: return
        n, u = it.data(Qt.ItemDataRole.UserRole)
        if is_blocked(n + " " + u): return
        try:
            self.lbl.setText(f"{LANGS_7[self.lang]['live']}: {n}")
            self.player.pause = False
            self.player.play(u)
        except Exception:
            self.lbl.setText(f"Stream error: {n}")

    def step_channel(self, delta):
        cnt = self.lw.count()
        if cnt == 0: return
        cur = self.lw.currentRow()
        nxt = 0 if cur < 0 else (cur + delta) % cnt
        self.lw.setCurrentRow(nxt)
        self.play_item(self.lw.item(nxt))

    def step_volume(self, delta):
        v = max(0, min(130, int(getattr(self.player, "volume", 90)) + delta))
        self.player.volume = v
        self.sl_vol.setValue(v)
        self.lbl.setText(f"{LANGS_7[self.lang]['vol']}: {v}%")

    def set_vol(self, v):
        self.player.volume = v
        self.lbl.setText(f"{LANGS_7[self.lang]['vol']}: {v}%")

    def toggle_mute(self):
        m = not getattr(self.player, "mute", False)
        self.player.mute = m
        self.b_mute.setText("MUTE" if m else "Звук")
        self.lbl.setText(LANGS_7[self.lang]["mute"] if m else f"{LANGS_7[self.lang]['vol']}: {int(self.player.volume)}%")

    def toggle_pause(self):
        p = not getattr(self.player, "pause", False)
        self.player.pause = p
        if p: self.lbl.setText(LANGS_7[self.lang]["pause"])

    def take_screenshot(self):
        desk = os.path.expanduser("~/Desktop")
        if not os.path.isdir(desk): desk = os.path.expanduser("~")
        fn = os.path.join(desk, f"MAXI_TV_{int(time.time())}.png")
        try:
            self.player.screenshot_to_file(fn)
            self.lbl.setText(f"{LANGS_7[self.lang]['saved_shot']}: {os.path.basename(fn)}")
        except Exception:
            pass

    def toggle_list(self):
        if self.lw.isVisible():
            self.lw.hide()
        else:
            self.lw.show()
            self.sp.setSizes([720, 300])

    def toggle_fs(self):
        if self.isFullScreen(): self.showNormal()
        else: self.showFullScreen()

    def open_m3u(self):
        fn, _ = QFileDialog.getOpenFileName(self, "Open .m3u8", self.base_dir, "Playlists (*.m3u *.m3u8)")
        if fn: self.load_file(fn)

    def run_magnet(self):
        self.b_mag.setEnabled(False)
        self.b_rev.setEnabled(False)
        self.pbar.setValue(0)
        self.pbar.show()
        self.lbl.setText("Автопошук ТБ: скануємо YouTube Live, Т2 (MX-1..7) та супутники Astra/Amos/HotBird...")

        def _scan_tv():
            cands = tuner_scanner.gather_candidates()
            total = max(1, len(cands))
            alive = []
            first_played = False
            with ThreadPoolExecutor(max_workers=30) as ex:
                futs = {ex.submit(tuner_scanner.probe_stream, c): c for c in cands}
                done = 0
                for f in as_completed(futs):
                    done += 1
                    res = f.result()
                    pct = int((done / total) * 100)
                    if res:
                        alive.append(res)
                        play_now = not first_played
                        if play_now:
                            first_played = True
                        self.sig_hit.emit(res, pct, len(alive), done, total, play_now)
                    else:
                        cur_name = futs[f][0]
                        self.sig_tick.emit(pct, len(alive), done, total, cur_name)

            if alive:
                lines = ['#EXTM3U playlist-name="ua playlist 2027"\n']
                for n, u in alive:
                    lines.append(f"#EXTINF:-1,{n}\n{u}\n")
                open(self.ua_2027, "w", encoding="utf-8").writelines(lines)
            self.sig_done.emit(len(alive), total)

        threading.Thread(target=_scan_tv, daemon=True).start()

    def _on_tuner_hit(self, item, pct, cnt, dn, tot, play_now):
        self.pbar.setValue(pct)
        seen = {u for _, u in self.channels}
        if item[1] not in seen and item[1] not in self.deleted_urls:
            self.channels.append(item)
            self.filter_ch()
        self.lbl.setText(f"Автопошук ТБ [{pct}%]: знайдено {cnt} живих каналів ({dn}/{tot})...")
        if play_now and self.lw.count() > 0:
            self.lw.setCurrentRow(0)
            self.play_item(self.lw.item(0))

    def _on_tuner_tick(self, pct, cnt, dn, tot, cn=""):
        self.pbar.setValue(pct)
        self.lbl.setText(f"Сканування [{pct}%] ({dn}/{tot}) | Живих: {cnt} | Перевірка: {cn[:32]}")

    def _on_tuner_finish(self, cnt, tot):
        self.pbar.hide()
        self.b_mag.setEnabled(True)
        self.b_rev.setEnabled(True)
        self.lbl.setText(f"Автопошук ТБ завершено: знайдено {cnt} робочих каналів із {tot} (збережено в ua playlist 2027.m3u8)!")

    def run_revizor(self):
        if not self.channels: return
        self.b_rev.setEnabled(False)
        pool = list(self.channels)
        self.lbl.setText(f"Ревізор: перевірка {len(pool)} потоків...")
        def _chk(pair):
            n, u = pair
            try:
                if "youtube." in u:
                    rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(rq, timeout=4.5) as r:
                        h = r.read(80000).decode("utf-8", errors="ignore")
                        return pair if ('"isLive":true' in h or '"isLiveNow":true' in h) else None
                rq = urllib.request.Request(u, headers={"User-Agent": "Lavf/60.16.100", "Range": "bytes=0-1023"})
                with urllib.request.urlopen(rq, timeout=3.0) as r:
                    if r.status >= 400: return None
                    hd = r.read(512)
                    if not hd: return None
                    if b"#EXTM3U" in hd or b"#EXT-X-" in hd or (len(hd) >= 189 and hd[0] == 0x47 and hd[188] == 0x47) or b"ftyp" in hd[:32]:
                        return pair
            except Exception: return None
            return None
        def _job():
            with ThreadPoolExecutor(max_workers=25) as ex:
                alive = [x for x in ex.map(_chk, pool) if x]
            if alive:
                lines = ['#EXTM3U playlist-name="ua playlist 2027"\n']
                for n, u in alive: lines.append(f"#EXTINF:-1,{n}\n{u}\n")
                open(self.ua_2027, "w", encoding="utf-8").writelines(lines)
            QTimer.singleShot(0, lambda: self._on_rev(alive, len(pool)))
        threading.Thread(target=_job, daemon=True).start()

    def _on_rev(self, alive, total):
        self.b_rev.setEnabled(True)
        if alive:
            self.channels = alive; self.filter_ch()
        self.lbl.setText(f"Ревізор: робочих {len(alive)} із {total}!")

    def show_list_menu(self, pos):
        it = self.lw.itemAt(pos)
        if not it:
            return
        self.lw.setCurrentItem(it)
        from PyQt6.QtWidgets import QMenu
        m = QMenu(self)
        act_play = m.addAction("Увімкнути канал")
        act_add = m.addAction("+ Додати в Мою Збірку")
        act_del = m.addAction("Видалити зі списку назавжди")
        act = m.exec(self.lw.mapToGlobal(pos))
        if act == act_play:
            self.play_item(it)
        elif act == act_add:
            self.add_to_my_build()
        elif act == act_del:
            self.delete_selected()

    def _read_m3u_pairs(self, path):
        res = []
        if not os.path.exists(path): return res
        lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()
        i = 0
        while i < len(lines):
            if lines[i].startswith("#EXTINF"):
                n = lines[i].split(",")[-1].strip()
                u = lines[i+1].strip() if i+1 < len(lines) else ""
                i += 2
                if u.startswith("http"): res.append((n, u))
            else: i += 1
        return res

    def _save_m3u_pairs(self, path, pairs):
        lines = ['#EXTM3U playlist-name="My Custom Build"\n']
        for n, u in pairs:
            lines.append(f"#EXTINF:-1,{n}\n{u}\n")
        open(path, "w", encoding="utf-8").writelines(lines)

    def add_to_my_build(self):
        it = self.lw.currentItem()
        if not it:
            self.lbl.setText("Виділіть канал у списку, щоб додати у Мою Збірку")
            return
        n, u = it.data(Qt.ItemDataRole.UserRole)
        cur = self._read_m3u_pairs(self.my_build)
        if any(cu == u for _, cu in cur):
            self.lbl.setText(f"Вже є у Моїй Збірці: {n}")
            return
        cur.append((n, u))
        self._save_m3u_pairs(self.my_build, cur)
        self.lbl.setText(f"Додано у Мою Збірку ({len(cur)}): {n}")

    def move_my_item(self, delta):
        if self.cb_src.currentIndex() != 0:
            self.lbl.setText("Сортування (▲/▼) працює у вкладці 'Моя Збірка (Головна)'")
            return
        row = self.lw.currentRow()
        if row < 0: return
        nxt = row + delta
        if nxt < 0 or nxt >= len(self.channels): return
        self.channels[row], self.channels[nxt] = self.channels[nxt], self.channels[row]
        self._save_m3u_pairs(self.my_build, self.channels)
        self.filter_ch()
        self.lw.setCurrentRow(nxt)

    def delete_selected(self):
        it = self.lw.currentItem()
        if not it:
            self.lbl.setText("Виберіть канал у списку для видалення")
            return
        row = self.lw.currentRow()
        n, u = it.data(Qt.ItemDataRole.UserRole)
        self.deleted_urls.add(u)
        try:
            json.dump(list(self.deleted_urls), open(self.del_p, "w", encoding="utf-8"))
        except Exception:
            pass
        self.channels = [(cn, cu) for cn, cu in self.channels if cu != u]
        target = self.my_build if self.cb_src.currentIndex() == 0 else (self.ua_2027 if self.cb_src.currentIndex() == 1 else self.wd_2026)
        try:
            lines = ['#EXTM3U\n']
            for cn, cu in self.channels:
                lines.append(f"#EXTINF:-1,{cn}\n{cu}\n")
            open(target, "w", encoding="utf-8").writelines(lines)
        except Exception:
            pass
        self.filter_ch()
        if self.lw.count() > 0:
            self.lw.setCurrentRow(min(row, self.lw.count() - 1))
        self.lbl.setText(f"Видалено назавжди: {n}")

    def show_about(self):
        msg = (
            "MAXI TV Player — Black Troll AI Edition (v1.0)\n"
            "====================================================\n\n"
            "Про нас — Black Troll AI:\n"
            "Незалежна команда ентузіастів та ШІ-розробників Black Troll AI, "
            "яка створює швидкі та зручні нативні програми для Linux.\n\n"
            "Підтримка проєкту (Donations):\n"
            "Проєкт розвивається виключно за ваші донати.\n"
            "Пошта: bastionsecc@proton.me\n"
            "IBAN: UA653052990262066400945419489\n"
            "GitHub: https://github.com"
        )
        QMessageBox.information(self, "MAXI TV Player — Black Troll AI", msg)

    def keyPressEvent(self, e):
        k = e.key()
        if k == Qt.Key.Key_Right: self.step_channel(1)
        elif k == Qt.Key.Key_Left: self.step_channel(-1)
        elif k == Qt.Key.Key_Up: self.step_volume(5)
        elif k == Qt.Key.Key_Down: self.step_volume(-5)
        elif k == Qt.Key.Key_Space: self.toggle_pause()
        elif k == Qt.Key.Key_M: self.toggle_mute()
        elif k == Qt.Key.Key_S: self.take_screenshot()
        elif k == Qt.Key.Key_T: self.next_skin()
        elif k == Qt.Key.Key_F: self.toggle_fs()
        elif k == Qt.Key.Key_Escape and self.isFullScreen(): self.showNormal()
        elif Qt.Key.Key_1 <= k <= Qt.Key.Key_9:
            idx = k - Qt.Key.Key_1
            if idx < self.lw.count():
                self.lw.setCurrentRow(idx); self.play_item(self.lw.item(idx))
        else: super().keyPressEvent(e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MaxiTVPlayer()
    w.show()
    sys.exit(app.exec())
