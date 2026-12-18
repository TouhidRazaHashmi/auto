import re

# Convert honorific abbreviations or Arabic honorific phrases in narration to
# smooth, natural English so the English narrator speaks them cleanly.
_HONORIFIC_TO_ENGLISH_PATTERNS = [
    (re.compile(r"ﷺ"), "peace be upon him"),
    (re.compile(r"\(\s*(?:SAW|S\.A\.W\.?|PBUH|P\.B\.U\.H\.?)\s*\)|\b(?:SAW|PBUH)\b", re.I), "peace be upon him"),
    (re.compile(r"\(\s*(?:SWT|S\.W\.T\.?)\s*\)|\bSWT\b", re.I), "Subhanahu wa Ta'ala"),
    (re.compile(r"\(\s*(?:AS|A\.S\.?)\s*\)", re.I), "peace be upon him"),
    (re.compile(r"\(\s*(?:RA|R\.A\.?)\s*\)", re.I), "may Allah be pleased with them"),
    (
        re.compile(
            r"\b(?:sall?all?a+hu|sallah)(?:\s+(?:wa\s+)?(?:ta['’`]?a+la+|tala))?\s+ala[yi]?hi\s+(?:wa\s*sall?am|wasall?am)\b",
            re.I,
        ),
        "peace be upon him",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)(?:[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?)?\s+anhuma\b",
            re.I,
        ),
        "may Allah be pleased with both of them",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)(?:[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?)?\s+(?:anhum|anhunna)\b",
            re.I,
        ),
        "may Allah be pleased with them",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)(?:[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?)?\s+anha\b",
            re.I,
        ),
        "may Allah be pleased with her",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)(?:[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?)?\s+(?:anhu|an)\b",
            re.I,
        ),
        "may Allah be pleased with him",
    ),
    (re.compile(r"\bala[yi]?him(?:us)?\s+(?:as-)?sall?aa?m\b", re.I), "peace be upon them"),
    (re.compile(r"\bala[yi]?ha(?:s)?\s+(?:as-)?sall?aa?m\b", re.I), "peace be upon her"),
    (re.compile(r"\bala[yi]?hi(?:s)?\s+(?:as-)?sall?aa?m\b", re.I), "peace be upon him"),
]

# Common English words that must never be overridden by dynamic or bare phonetic keys.
_ENGLISH_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "did", "do",
    "for", "from", "had", "has", "have", "he", "her", "him", "his", "how", "i",
    "if", "in", "into", "is", "it", "its", "may", "me", "my", "no", "not", "now",
    "of", "on", "one", "or", "our", "out", "sad", "say", "she", "so", "than",
    "that", "the", "their", "them", "then", "there", "these", "they", "this",
    "those", "to", "too", "two", "up", "us", "was", "we", "were", "what",
    "when", "where", "which", "who", "why", "will", "with", "you", "your",
    "sin", "tin", "nun", "din", "man", "men", "son", "sun", "war", "way",
}

# Smooth 1-word-to-1-word phonetic spellings applied ONLY to TTS audio input
# (avoiding choppy multi-hyphen splits and false "oo" for short Arabic 'u').
_TTS_PHONETIC_MAP = {
    # Common Arabic phrases & blessings
    "subhanahu": "Subhaanahu",
    "taala": "ta-aalaa",
    "tala": "ta-aalaa",
    "subhanallah": "Subhaan-Allah",
    "alhamdulillah": "Alhamdulillaah",
    "bismillah": "Bismillaah",
    "inshaallah": "Inshaa-Allah",
    "mashaallah": "Maashaa-Allah",
    "astaghfirullah": "Astaghfirullaah",
    "jazakallah": "Jazaakallah",
    "barakallahu": "Baarakallaahu",
    "assalamu": "Assalaamu",
    "alaykum": "alaikum",
    "ameen": "Aa-meen",

    # Prophets & Messengers
    "adam": "Aadam",
    "idris": "Idrees",
    "nuh": "Nooh",
    "hud": "Hood",
    "salih": "Saalih",
    "ibrahim": "Ibraaheem",
    "lut": "Loot",
    "ismail": "Ismaa-eel",
    "ishaq": "Is-haaq",
    "yaqub": "Yaqoob",
    "yusuf": "Yoosuf",
    "ayyub": "Ayyoob",
    "shuayb": "Shu-aib",
    "musa": "Moosaa",
    "harun": "Haaroon",
    "dhul-kifl": "Dhul-Kifl",
    "dawud": "Daawood",
    "sulayman": "Sulaimaan",
    "ilyas": "Ilyaas",
    "alyasa": "Alyasa",
    "yunus": "Yoonus",
    "zakariya": "Zakariyyaa",
    "yahya": "Yahyaa",
    "isa": "Eesaa",
    "luqman": "Luqmaan",
    "dhul-qarnayn": "Dhul-Qarnain",

    # Companions, Mothers of the Believers & Angels
    "abu": "Aboo",
    "ali": "Alee",
    "umar": "Omar",
    "uthman": "Othmaan",
    "khadijah": "Khadeeja",
    "khadija": "Khadeeja",
    "aisha": "Aayesha",
    "aishah": "Aayesha",
    "hafsah": "Hafsa",
    "fatimah": "Faatima",
    "fatima": "Faatima",
    "zaynab": "Zainab",
    "ruqayyah": "Ruqayyah",
    "kulthum": "Kulthoom",
    "bilal": "Bilaal",
    "khalid": "Khaalid",
    "salman": "Salmaan",
    "husayn": "Hussain",
    "hussein": "Hussain",
    "zayd": "Zaid",
    "muadh": "Mu-aadh",
    "hurayrah": "Hurairah",
    "abbas": "Abbaas",
    "masud": "Mas-ood",
    "talhah": "Talha",
    "zubayr": "Zubair",
    "az-zubayr": "Az-Zubair",
    "saad": "Sa-ad",
    "abdullah": "Abdullaah",
    "abdurrahman": "Abdur-Rahmaan",
    "hamzah": "Hamza",
    "jafar": "Jafar",
    "hudhayfah": "Hudhaifa",
    "suhayb": "Suhaib",
    "ammar": "Ammaar",
    "yasir": "Yaasir",
    "sumayyah": "Sumayyah",
    "asiyah": "Aasiya",
    "hajar": "Haajar",
    "safiyyah": "Safiyyah",
    "juwayriyah": "Juwairiyah",
    "maymunah": "Maimoonah",
    "sawdah": "Sawda",
    "jibril": "Jibreel",
    "mikail": "Meekaa-eel",
    "israfil": "Israafeel",
    "malik": "Maalik",
    "ridwan": "Ridwaan",
    "al-khattab": "Al-Khattaab",
    "al-walid": "Al-Waleed",
    "al-farisi": "Al-Faarisee",
    "as-siddiq": "As-Siddeeq",
    "al-faruq": "Al-Faarooq",
    "abi": "Abee",

    # Hadith Collections & Scholars
    "sahih": "Saheeh",
    "al-bukhari": "Al-Bukhaaree",
    "bukhari": "Bukhaaree",
    "tirmidhi": "Tirmithee",
    "al-tirmidhi": "At-Tirmithee",
    "at-tirmidhi": "At-Tirmithee",
    "an-nasai": "An-Nasaa-ee",
    "nasai": "Nasaa-ee",
    "majah": "Maajah",
    "sunan": "Sunan",
    "musnad": "Musnad",
    "muwatta": "Muwatta",
    "riyadh": "Riyaad",
    "as-salihin": "As-Saaliheen",
    "nawawi": "Nawawee",
    "an-nawawi": "An-Nawawee",
    "qurtubi": "Qurtubee",
    "al-qurtubi": "Al-Qurtubee",
    "kathir": "Katheer",
    "as-sadi": "As-Sa-dee",
    "tabari": "Tabaree",
    "at-tabari": "At-Tabaree",
    "taymiyyah": "Taymiyya",
    "al-qayyim": "Al-Qayyim",
    "albani": "Albaanee",
    "al-albani": "Al-Albaanee",
    "shafii": "Shaafi-ee",
    "ash-shafii": "Ash-Shaafi-ee",
    "hanifah": "Haneefa",
    "hanifa": "Haneefa",
    "al-ghazali": "Al-Ghazaalee",
    "ghazali": "Ghazaalee",

    # All 114 Surah Names (smooth syllable hints)
    "al-fatihah": "Al-Faatihah",
    "al-fatiha": "Al-Faatihah",
    "fatihah": "Faatihah",
    "al-baqarah": "Al-Baqarah",
    "al-baqara": "Al-Baqarah",
    "baqarah": "Baqarah",
    "imran": "Imraan",
    "al-imran": "Aali-Imraan",
    "an-nisa": "An-Nisaa",
    "al-maidah": "Al-Maa-idah",
    "maidah": "Maa-idah",
    "al-anam": "Al-An-aam",
    "al-araf": "Al-A-raaf",
    "al-anfal": "Al-Anfaal",
    "at-tawbah": "At-Tawbah",
    "al-tawbah": "At-Tawbah",
    "ar-rad": "Ar-Ra-ad",
    "al-hijr": "Al-Hijr",
    "an-nahl": "An-Nahl",
    "al-isra": "Al-Israa",
    "al-kahf": "Al-Kahf",
    "taha": "Taa-Haa",
    "ta-ha": "Taa-Haa",
    "al-anbiya": "Al-Anbiyaa",
    "al-hajj": "Al-Hajj",
    "al-muminun": "Al-Muminoon",
    "an-nur": "An-Noor",
    "al-furqan": "Al-Furqaan",
    "furqan": "Furqaan",
    "ash-shuara": "Ash-Shu-araa",
    "al-shuara": "Ash-Shu-araa",
    "an-naml": "An-Naml",
    "al-qasas": "Al-Qasas",
    "al-ankabut": "Al-Ankaboot",
    "ar-rum": "Ar-Room",
    "as-sajdah": "As-Sajdah",
    "sajdah": "Sajdah",
    "al-ahzab": "Al-Ahzaab",
    "saba": "Saba",
    "fatir": "Faatir",
    "yasin": "Yaa-Seen",
    "ya-sin": "Yaa-Seen",
    "as-saffat": "As-Saaffaat",
    "az-zumar": "Az-Zumar",
    "ghafir": "Ghaafir",
    "fussilat": "Fussilat",
    "ash-shura": "Ash-Shooraa",
    "az-zukhruf": "Az-Zukhruf",
    "ad-dukhan": "Ad-Dukhaan",
    "al-jathiyah": "Al-Jaathiyah",
    "al-ahqaf": "Al-Ahqaaf",
    "al-fath": "Al-Fath",
    "al-hujurat": "Al-Hujuraat",
    "qaf": "Qaaf",
    "adh-dhariyat": "Adh-Dhaariyaat",
    "at-tur": "At-Toor",
    "an-najm": "An-Najm",
    "al-qamar": "Al-Qamar",
    "ar-rahman": "Ar-Rahmaan",
    "al-waqiah": "Al-Waaqi-ah",
    "waqiah": "Waaqi-ah",
    "al-hadid": "Al-Hadeed",
    "al-mujadila": "Al-Mujaadilah",
    "al-mujadilah": "Al-Mujaadilah",
    "al-hashr": "Al-Hashr",
    "al-mumtahanah": "Al-Mumtahanah",
    "as-saff": "As-Saff",
    "al-jumuah": "Al-Jumu-ah",
    "jumuah": "Jumu-ah",
    "al-munafiqun": "Al-Munaafiqoon",
    "at-taghabun": "At-Taghaabun",
    "at-talaq": "At-Talaaq",
    "talaq": "Talaaq",
    "at-tahrim": "At-Tahreem",
    "al-mulk": "Al-Mulk",
    "al-qalam": "Al-Qalam",
    "al-haqqah": "Al-Haaqqah",
    "al-maarij": "Al-Ma-aarij",
    "al-jinn": "Al-Jinn",
    "al-muzzammil": "Al-Muzzammil",
    "al-muddaththir": "Al-Muddath-thir",
    "al-qiyamah": "Al-Qiyaamah",
    "qiyamah": "Qiyaamah",
    "al-insan": "Al-Insaan",
    "al-mursalat": "Al-Mursalaat",
    "an-naba": "An-Naba",
    "an-naziat": "An-Naazi-aat",
    "abasa": "Abasa",
    "at-takwir": "At-Takweer",
    "al-infitar": "Al-Infitaar",
    "al-mutaffifin": "Al-Mutaffifeen",
    "al-inshiqaq": "Al-Inshiqaaq",
    "al-buruj": "Al-Burooj",
    "at-tariq": "At-Taariq",
    "al-ala": "Al-A-laa",
    "al-ghashiyah": "Al-Ghaashiyah",
    "al-fajr": "Al-Fajr",
    "al-balad": "Al-Balad",
    "ash-shams": "Ash-Shams",
    "al-layl": "Al-Lail",
    "ad-duha": "Ad-Duhaa",
    "ash-sharh": "Ash-Sharh",
    "al-inshirah": "Al-Inshiraah",
    "at-tin": "At-Teen",
    "al-alaq": "Al-Alaq",
    "al-qadr": "Al-Qadr",
    "al-bayyinah": "Al-Bayyinah",
    "az-zalzalah": "Az-Zalzalah",
    "al-adiyat": "Al-Aadiyaat",
    "al-qariah": "Al-Qaari-ah",
    "at-takathur": "At-Takaathur",
    "al-asr": "Al-Asr",
    "al-humazah": "Al-Humazah",
    "al-fil": "Al-Feel",
    "quraysh": "Quraish",
    "al-maun": "Al-Maa-oon",
    "al-kawthar": "Al-Kawthar",
    "al-kafirun": "Al-Kaafiroon",
    "an-nasr": "An-Nasr",
    "al-masad": "Al-Masad",
    "al-lahab": "Al-Lahab",
    "al-ikhlas": "Al-Ikhlaas",
    "ikhlas": "Ikhlaas",
    "al-falaq": "Al-Falaq",
    "an-nas": "An-Naas",

    # Quranic, Islamic, Fiqh & Spiritual Vocabulary
    "quran": "Qur-aan",
    "quranic": "Qur-aanic",
    "surah": "Soorah",
    "surahs": "Soorahs",
    "ayah": "Aayah",
    "ayahs": "Aayahs",
    "ayat": "Aayaat",
    "tafsir": "tafseer",
    "tajweed": "tajweed",
    "qari": "qaaree",
    "hafiz": "haafiz",
    "hadith": "hadeeth",
    "hadiths": "hadeeths",
    "ahadith": "ahaadeeth",
    "sahaba": "Sahaaba",
    "sahabah": "Sahaaba",
    "sahabi": "Sahaabee",
    "sahabiyyah": "Sahaabiyyah",
    "tabiun": "Taabi-oon",
    "iman": "eemaan",
    "ihsan": "ihsaan",
    "islam": "Islaam",
    "dua": "du-aa",
    "duas": "du-aas",
    "salah": "salaah",
    "salat": "salaat",
    "zakah": "zakaah",
    "zakat": "zakaat",
    "sadaqah": "sadaqa",
    "rizq": "rizk",
    "qadr": "qadar",
    "qadar": "qadar",
    "taqwa": "taqwaa",
    "shukr": "shukur",
    "dhikr": "zikr",
    "adhkar": "azkaar",
    "tasbih": "tasbeeh",
    "tahmid": "tahmeed",
    "takbir": "takbeer",
    "tahlil": "tahleel",
    "istighfar": "istighfaar",
    "tawbah": "tawba",
    "khushu": "khu-shoo",
    "haya": "hayaa",
    "yaqin": "yaqeen",
    "niyyah": "niyyah",
    "qulub": "quloob",
    "fitrah": "fitrah",
    "barakah": "baraka",
    "firdaus": "Firdaws",
    "dunya": "dun-yaa",
    "akhirah": "aakhirah",
    "sirat": "siraat",
    "mizan": "meezaan",
    "kursi": "kursee",
    "mahfuz": "Mahfooz",
    "tawhid": "tawheed",
    "bidah": "bid-ah",
    "aqidah": "aqeedah",
    "shariah": "sharee-ah",
    "halal": "halaal",
    "haram": "haraam",
    "makruh": "makrooh",
    "wajib": "waajib",
    "wudu": "wudoo",
    "tayammum": "tayammum",
    "qiblah": "qibla",
    "adhan": "azaan",
    "iqamah": "iqaamah",
    "dhuhr": "Zuhur",
    "zuhr": "Zuhur",
    "isha": "Ishaa",
    "tahajjud": "tahajjud",
    "taraweeh": "taraaweeh",
    "suhoor": "suhoor",
    "iftar": "iftaar",
    "ramadan": "Ramadaan",
    "shawwal": "Shawwaal",
    "ashura": "Aashooraa",
    "dhul-hijjah": "Dhul-Hijjah",
    "tawaf": "tawaaf",
    "ihram": "ihraam",
    "arafah": "Arafa",
    "mina": "Minaa",
    "muzdalifah": "Muzdalifah",
    "kabah": "Ka-ba",
    "masajid": "masaajid",
    "mihrab": "mihraab",
    "imam": "imaam",
    "khalifah": "khaleefa",
    "khilafah": "khilaafa",
    "muadhdhin": "mu-azzin",
    "shaytan": "Shaytaan",
    "iblis": "Iblees",
    "dajjal": "Dajjaal",
    "mumin": "mumin",
    "muminun": "muminoon",
    "muttaqin": "muttaqeen",
    "sabirin": "saabireen",
    "salihin": "saaliheen",
    "dhakirin": "zaakireen",
    "munafiq": "munaafiq",
    "kafir": "kaafir",
    "kuffar": "kuffaar",
    "shafaah": "shafaa-ah",
    "shahid": "shaheed",
    "shuhada": "shuhadaa",
    "muhajirun": "muhaajiroon",
    "ansar": "Ansaar",
    "dawah": "da-wah",
    "hijrah": "Hijra",
    "madinah": "Madeenah",
    "al-aqsa": "Al-Aqsaa",
    "hudaybiyyah": "Hudaibiyah",
    "khaybar": "Khaibar",
    "tabuk": "Tabook",
    "israel": "Israa-eel",
    "israil": "Israa-eel",
    "bani": "Banee",
    "banu": "Banoo",
    "rabbana": "Rabbanaa",
    "ilah": "ilaah",
    "tawrat": "Tawraat",
    "injil": "Injeel",
    "zabur": "Zaboor",
    "salsabil": "Salsabeel",
    "tasnim": "Tasneem",
    "zaqqum": "Zaqqoom",
    "al-rahman": "Ar-Rahmaan",
    "al-rahim": "Ar-Raheem",
    "al-malik": "Al-Maalik",
    "al-quddus": "Al-Quddoos",
    "al-ghafur": "Al-Ghafoor",
    "al-wadud": "Al-Wadood",
    "al-razzaq": "Ar-Razzaaq",
    "al-hakim": "Al-Hakeem",
    "al-alim": "Al-Aleem",
    "al-sami": "As-Samee",
    "al-basir": "Al-Baseer",
    "al-wakil": "Al-Wakeel",
    "al-hasib": "Al-Haseeb",
    "al-qayyum": "Al-Qayyoom",
    "al-muawwidhat": "Al-Mu-awwidhaat",
}


def _normalize_lookup_key(word: str) -> str:
    """Lowercase and strip Arabic transliteration apostrophes for reliable lookup."""
    return word.lower().replace("’", "").replace("‘", "").replace("'", "").replace("`", "")


def _build_dynamic_map(extra_phonetics: dict[str, str] | None) -> dict[str, str]:
    """Sanitize optional Gemini-supplied phonetics into 1-token-safe lookup keys."""
    if not isinstance(extra_phonetics, dict):
        return {}
    cleaned = {}
    for raw_key, raw_val in extra_phonetics.items():
        if not isinstance(raw_key, str) or not isinstance(raw_val, str):
            continue
        key = _normalize_lookup_key(raw_key.strip())
        if not key or len(key) <= 2 or key in _ENGLISH_STOPWORDS or key in _TTS_PHONETIC_MAP:
            continue
        val = re.sub(r"\s+", "-", raw_val.strip())
        if val:
            cleaned[key] = val
    return cleaned


def _lookup_phonetic(core: str, dynamic_map: dict[str, str]) -> str | None:
    """Look up exact core, possessive ('s), or hyphen-delimited compound components."""
    key = _normalize_lookup_key(core)
    if key in _ENGLISH_STOPWORDS:
        return None

    for source in (_TTS_PHONETIC_MAP, dynamic_map):
        if key in source:
            return source[key]

    # Possessive form (e.g., Ibrahim's, Allah's, Umar's)
    if re.search(r"['’]s$", core, re.I):
        base_key = _normalize_lookup_key(core[:-2])
        if base_key and base_key not in _ENGLISH_STOPWORDS:
            for source in (_TTS_PHONETIC_MAP, dynamic_map):
                if base_key in source:
                    return f"{source[base_key]}'s"

    # Hyphenated compound (e.g., Al-Mu'minun, Ibn-Kathir)
    if "-" in core:
        parts = core.split("-")
        mapped_parts = []
        changed = False
        for part in parts:
            part_key = _normalize_lookup_key(part)
            hit = _TTS_PHONETIC_MAP.get(part_key) or dynamic_map.get(part_key)
            if hit:
                mapped_parts.append(hit)
                changed = True
            else:
                mapped_parts.append(part)
        if changed:
            return "-".join(mapped_parts)

    return None


def prepare_tts_narration(
    text: str,
    extra_phonetics: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Return (clean_display_text, tts_spoken_text) with 1-to-1 aligned words."""
    display_text = text.strip()
    for pattern, replacement in _HONORIFIC_TO_ENGLISH_PATTERNS:
        display_text = pattern.sub(replacement, display_text)
    display_text = re.sub(r"\s+", " ", display_text).strip()

    dynamic_map = _build_dynamic_map(extra_phonetics)
    spoken_tokens = []
    for token in display_text.split():
        m = re.match(r"^([^\w'’‘`]*)(.*?)([^\w'’‘`]*)$", token)
        if not m:
            spoken_tokens.append(token)
            continue
        prefix, core, suffix = m.groups()
        if not core:
            spoken_tokens.append(token)
            continue
        mapped = _lookup_phonetic(core, dynamic_map)
        spoken_tokens.append(f"{prefix}{mapped if mapped else core}{suffix}")

    return display_text, " ".join(spoken_tokens)


def prepare_tts_variants(
    text: str,
    extra_phonetics: dict[str, str] | None = None,
) -> tuple[str, str, str]:
    """Backward-compatible helper returning (display_text, spoken_text, spoken_text)."""
    display_text, spoken_text = prepare_tts_narration(text, extra_phonetics)
    return display_text, spoken_text, spoken_text
