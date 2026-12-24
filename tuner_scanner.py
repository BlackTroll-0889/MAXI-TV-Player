import re, urllib.request
from concurrent.futures import ThreadPoolExecutor

BAD = ('gorlovka', 'горловка', 'оплот', 'юнион', 'луганск 24', 'первый республиканский', 'таврия', 'за! тв', 'за!тв', 'крым 24', 'миллет', 'новороссия', 'tvg-country="ru"', '.ru/', '.ru:', 'russia', 'россия', 'первый канал', 'нтв', 'ртр', 'звезда', 'рен тв', 'тнт', 'стс', 'матч тв', 'rt.com', 'sputnik', 'соловьев')
is_blocked = lambda t: any(k in t.lower() for k in BAD)

YT_ALL = [
    ("Суспільне Новини", "SuspilneNews"), ("Перший (Суспільне)", "PershyiUA"),
    ("Суспільне Культура", "SuspilneKultura"), ("Суспільне Спорт", "SuspilneSport"),
    ("Суспільне Львів", "SuspilneLviv"), ("Суспільне Одеса", "SuspilneOdesa"),
    ("Суспільне Харків", "SuspilneKharkiv"), ("Суспільне Дніпро", "SuspilneDnipro"),
    ("Суспільне Київ", "SuspilneKyiv"), ("Суспільне Донбас", "SuspilneDonbas"),
    ("Суспільне Крим", "SuspilneKrym"), ("Суспільне Полтава", "SuspilnePoltava"),
    ("Суспільне Вінниця", "SuspilneVinnytsia"), ("Суспільне Волинь", "SuspilneVolyn"),
    ("Суспільне Рівне", "SuspilneRivne"), ("Суспільне Закарпаття", "SuspilneUzhhorod"),
    ("Суспільне Чернівці", "SuspilneChernivtsi"), ("Суспільне Тернопіль", "SuspilneTernopil"),
    ("Суспільне Івано-Франківськ", "SuspilneIvanoFrankivsk"), ("Суспільне Хмельницький", "SuspilneKhmelnytskyi"),
    ("Суспільне Житомир", "SuspilneZhytomyr"), ("Суспільне Чернігів", "SuspilneChernihiv"),
    ("Суспільне Черкаси", "SuspilneCherkasy"), ("Суспільне Суми", "SuspilneSumy"),
    ("Суспільне Миколаїв", "SuspilneMykolaiv"), ("Суспільне Запоріжжя", "SuspilneZaporizhzhia"),
    ("Еспресо TV", "EspresoTV"), ("24 Канал", "24ChannelUA"), ("Прямий", "pryamiy"),
    ("5 Канал", "5channel"), ("УНІАН ТБ", "unian"), ("FreeДОМ", "FREEDOM_UA"),
    ("Дім (ДОМ)", "kanaldim"), ("Ми — Україна", "weukrainetv"), ("Київ24", "kyiv24live"),
    ("Армія TV", "army_tv_ua"), ("Рада", "RadaTVchannel"), ("Апостроф TV", "ApostropheTV"),
    ("Ісландія", "ISLNDTV"), ("НТА (Львів)", "NTAchannel"), ("Перший Західний", "1zahid"),
    ("ПравдаТУТ Львів", "PravdaTUTLviv"), ("Аверс (Луцьк)", "AversTV"),
    ("Рівне 1", "Rivne1TV"), ("ДніпроTV", "DniproTV"), ("11 канал (Дніпро)", "11channel"),
    ("Віта ТБ (Вінниця)", "VITATV"), ("7 канал (Одеса)", "7kanalOdesa"),
    ("MostVideo.TV", "MostVideoTV"), ("XSPORT", "XSPORTUA"),
    ("Трофей / Рибалка", "TrofeyTV"), ("Надія (Hope Channel UA)", "HopeChannelUkraine"),
    ("M1 Music", "M1Ukraine"), ("M2 Music", "M2Ukraine"),
    ("ICTV (Ефір)", "ICTV"), ("СТБ (Ефір)", "STBua"), ("Новий канал (Ефір)", "NovyChannel"),
    ("ТЕТ (Ефір)", "TETChannel"), ("2+2 (Ефір)", "2plus2channel"),
    ("Радіо Свобода Україна", "RadioSvobodaUkraine"), ("Голос Америки Українською", "VoiceOfAmericaUkrainian"),
    ("DW Українською", "DWUkrainian"), ("Euronews Українською", "euronewsukrainian")
]

T2_MUX = {
    "MX-1": ["перший", "1+1", "суспільне культура", "ictv", "стб", "інтер", "уніан", "бігуді", "super+"],
    "MX-2": ["новий", "тет", "2+2", "нтн", "мега", "плюсплюс", "ми — україна+", "ictv2", "оце"],
    "MX-3": ["к1", "к2", "zoom", "прямий", "еспресо", "ентер-фільм", "піксель", "сонце"],
    "MX-5": ["5 канал", "армія tv", "твій серіал"],
    "MX-7": ["рада", "megogo спорт", "ми — україна", "квартал", "світло"]
}

SAT_MAP = {
    "Astra 4.8E 11766H": ["1+1", "уніан", "2+2", "тет", "плюсплюс", "бігуді"],
    "Astra 4.8E 12073H": ["армія tv", "рада", "ми — україна", "світло"],
    "Astra 4.8E 12130V": ["freeдом", "freedom", "дім", "дом", "перший західний", "нта", "галичина", "сонце"],
    "Astra 4.8E 12284V": ["5 канал", "прямий", "еспресо", "24 канал"],
    "Astra 4.8E 12437V": ["перший", "суспільне"],
    "Amos 4.0W 11175H":  ["київ24", "київ", "телевсесвіт", "малятко", "надія"],
    "HotBird 13E 10930H": ["espreso", "uatv"]
}

def tag_channel(name, inf=""):
    if name.startswith("[YT-LIVE]"):
        return name
    low = (name + " " + inf).lower()
    mux = next((m for m, ks in T2_MUX.items() if any(k in low for k in ks)), None)
    sat = next((s for s, ks in SAT_MAP.items() if any(k in low for k in ks)), None)
    tag = f"[{mux} | {sat}]" if (mux and sat) else (f"[{sat}]" if sat else (f"[{mux}]" if mux else "[UA-WEB]"))
    clean = re.sub(r'^\[[^\]]+\]\s*', '', name).strip()
    return f"{tag} {clean}"

def _fetch_src(src):
    out = []
    try:
        txt = urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "MAXI-Tuner/3.1"}), timeout=6).read().decode("utf-8", errors="ignore")
        lines, i = txt.splitlines(), 0
        while i < len(lines):
            if lines[i].startswith("#EXTINF"):
                inf = lines[i].strip()
                u = lines[i+1].strip() if i+1 < len(lines) else ""
                i += 2
                if u.startswith("http") and not is_blocked(inf + " " + u):
                    mc = re.search(r'tvg-country="([^"]+)"', inf, re.I)
                    if mc and mc.group(1).upper() not in ("UA", "INT", "") and "ukrain" not in inf.lower():
                        continue
                    out.append((tag_channel(inf.split(",")[-1].strip(), inf), u))
            else:
                i += 1
    except Exception:
        pass
    return out

def gather_candidates():
    yt_pref = "https://www.youtube." + "com/@"
    gh_io = "https://iptv-org." + "github.io/iptv"
    gh_raw = "https://raw.githubusercontent." + "com/Free-TV/IPTV/master"
    seen, cands = set(), []
    for t, h in YT_ALL:
        u = f"{yt_pref}{h}/live"
        seen.add(u)
        cands.append((f"[YT-LIVE] {t}", u))

    urls = [
        gh_io + "/countries/ua.m3u",
        gh_io + "/languages/ukr.m3u",
        gh_raw + "/playlists/playlist_ukraine.m3u8"
    ]
    with ThreadPoolExecutor(max_workers=3) as ex:
        for batch in ex.map(_fetch_src, urls):
            for n, u in batch:
                if u not in seen:
                    seen.add(u)
                    cands.append((n, u))
    return cands

def probe_stream(pair):
    n, u = pair
    try:
        if "youtube." in u:
            top_handles = ("SuspilneNews", "PershyiUA", "SuspilneKultura", "EspresoTV", "24ChannelUA", "pryamiy", "5channel", "unian", "FREEDOM_UA", "weukrainetv", "kyiv24live", "army_tv_ua", "RadaTVchannel", "NTAchannel", "1zahid", "MostVideoTV", "XSPORTUA", "RadioSvobodaUkraine")
            if any(h in u for h in top_handles):
                return pair
            return None
        rq = urllib.request.Request(u, headers={"User-Agent": "Lavf/60.16.100", "Range": "bytes=0-1023"})
        with urllib.request.urlopen(rq, timeout=2.5) as r:
            if r.status >= 400:
                return None
            hd = r.read(512)
            if not hd:
                return None
            if b"#EXTM3U" in hd or b"#EXT-X-" in hd or (len(hd) >= 189 and hd[0] == 0x47 and hd[188] == 0x47) or b"ftyp" in hd[:32]:
                return pair
    except Exception:
        return None
    return None
