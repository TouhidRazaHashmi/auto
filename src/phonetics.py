import re

_ABBREVIATION_PATTERNS = [
    (re.compile(r"ﷺ"), "Sallallahu ta'ala alayhi wa sallam"),
    (re.compile(r"\(\s*(?:SAW|S\.A\.W\.?|PBUH|P\.B\.U\.H\.?)\s*\)|\b(?:SAW|PBUH)\b", re.I), "Sallallahu ta'ala alayhi wa sallam"),
    (re.compile(r"\(\s*(?:SWT|S\.W\.T\.?)\s*\)|\bSWT\b", re.I), "Subhanahu wa Ta'ala"),
    (re.compile(r"\(\s*(?:RA|R\.A\.?)\s*\)", re.I), "Radiyallahu ta'ala anhum"),
    (re.compile(r"\(\s*(?:AS|A\.S\.?)\s*\)", re.I), "Alayhis salam"),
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

# Native Arabic-script honorifics used for *MultilingualNeural voices so they
# pronounce Arabic pharyngeals/emphatics and vowel lengths authentically.
_ARABIC_HONORIFIC_PATTERNS = [
    (
        re.compile(
            r"\b(?:sall?all?a+hu|sallah)\s+(?:wa\s+)?(?:ta['’`]?a+la+|tala)\s+ala[yi]?hi\s+(?:wa\s*sall?am|wasall?am)\b",
            re.I,
        ),
        "صَلَّى اللَّهُ تَعَالَى عَلَيْهِ وَسَلَّمَ",
    ),
    (
        re.compile(r"\b(?:sall?all?a+hu|sallah)\s+ala[yi]?hi\s+(?:wa\s*sall?am|wasall?am)\b", re.I),
        "صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?\s+anhuma\b",
            re.I,
        ),
        "رَضِيَ اللَّهُ تَعَالَى عَنْهُمَا",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?\s+anhunna\b",
            re.I,
        ),
        "رَضِيَ اللَّهُ تَعَالَى عَنْهُنَّ",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?\s+anhum\b",
            re.I,
        ),
        "رَضِيَ اللَّهُ تَعَالَى عَنْهُمْ",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?\s+anha\b",
            re.I,
        ),
        "رَضِيَ اللَّهُ تَعَالَى عَنْهَا",
    ),
    (
        re.compile(
            r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)[-\s]+(?:ta['’`]?a+la+|tala)(?:\s+hu)?\s+(?:anhu|an)\b",
            re.I,
        ),
        "رَضِيَ اللَّهُ تَعَالَى عَنْهُ",
    ),
    (
        re.compile(r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)\s+anhuma\b", re.I),
        "رَضِيَ اللَّهُ عَنْهُمَا",
    ),
    (
        re.compile(r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)\s+anhunna\b", re.I),
        "رَضِيَ اللَّهُ عَنْهُنَّ",
    ),
    (
        re.compile(r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)\s+anhum\b", re.I),
        "رَضِيَ اللَّهُ عَنْهُمْ",
    ),
    (
        re.compile(r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)\s+anha\b", re.I),
        "رَضِيَ اللَّهُ عَنْهَا",
    ),
    (
        re.compile(r"\b(?:rad[hi]?iyall?a+hu|razi\s*all?a+hu)\s+anhu\b", re.I),
        "رَضِيَ اللَّهُ عَنْهُ",
    ),
    (
        re.compile(r"\bala[yi]?him(?:us)?\s+(?:as-)?sall?aa?m\b", re.I),
        "عَلَيْهِمُ السَّلَامُ",
    ),
    (
        re.compile(r"\bala[yi]?ha(?:s)?\s+(?:as-)?sall?aa?m\b", re.I),
        "عَلَيْهَا السَّلَامُ",
    ),
    (
        re.compile(r"\bala[yi]?hi(?:s)?\s+(?:as-)?sall?aa?m\b", re.I),
        "عَلَيْهِ السَّلَامُ",
    ),
    (
        re.compile(r"\bsubhanahu\s+wa\s+ta['’`]?a+la+\b", re.I),
        "سُبْحَانَهُ وَتَعَالَى",
    ),
    (
        re.compile(r"\bazza\s+wa\s+jall\b", re.I),
        "عَزَّ وَجَلَّ",
    ),
]

# 1-word-to-1-word phonetic spellings applied ONLY to TTS audio input so
# on-screen captions keep standard spelling and word timings stay aligned.
_TTS_PHONETIC_MAP = {
    # Honorifics & blessings (smooth fallback for non-multilingual TTS)
    "subhanahu": "Subhaanahoo",
    "taala": "ta-aalaa",
    "tala": "ta-aalaa",
    "sallallahu": "Sallallaahoo",
    "salallahu": "Sallallaahoo",
    "sallallaahu": "Sallallaahoo",
    "sallah": "Sallaa",
    "alayhi": "alaihee",
    "alaihi": "alaihee",
    "alayhis": "alaihis",
    "alaihis": "alaihis",
    "alayha": "alaihaa",
    "alaiha": "alaihaa",
    "alayhim": "alaihim",
    "alaihim": "alaihim",
    "wasallam": "wasallam",
    "wasalam": "wasallam",
    "sallam": "sallam",
    "salam": "salaam",
    "salaam": "salaam",
    "as-salam": "assalaam",
    "assalam": "assalaam",
    "assalamu": "assalaamoo",
    "alaykum": "alaikoom",
    "waalaykum": "wa-alaikoom",
    "rahmatullahi": "rahmatoollaahee",
    "barakatuh": "barakaatooh",
    "radiyallahu": "Radiyallaahoo",
    "radhiyallahu": "Radiyallaahoo",
    "raziallahu": "Raziyallaahoo",
    "razi": "Razee",
    "allahu": "Allaahoo",
    "allahu-tala": "Allaahoo-ta-aalaa",
    "allahu-taala": "Allaahoo-ta-aalaa",
    "anhu": "anhoo",
    "anha": "anhaa",
    "anhuma": "anhoomaa",
    "anhum": "anhoom",
    "anhunna": "anhoonnaa",
    "azza": "Azza",
    "jall": "Jall",
    "jalla": "Jalla",
    "jalaluhu": "jalaaloohoo",
    "subhanallah": "Soob-haan-Al-laah",
    "alhamdulillah": "Al-ham-doo-lil-laah",
    "bismillah": "Bis-mil-laah",
    "inshaallah": "In-shaa-Al-laah",
    "mashaallah": "Maa-shaa-Al-laah",
    "astaghfirullah": "As-tagh-fi-roo-llaah",
    "jazakallah": "Ja-zaa-kal-laah",
    "barakallahu": "Baa-ra-kal-laa-hoo",
    "feek": "feek",
    "fik": "feek",
    "ameen": "aa-meen",

    # Prophets & Messengers
    "adam": "Aa-dam",
    "idris": "Id-rees",
    "nuh": "Nooh",
    "hud": "Hood",
    "salih": "Saa-lih",
    "ibrahim": "Ee-braa-heem",
    "lut": "Loot",
    "ismail": "Is-maa-eel",
    "ishaq": "Is-haaq",
    "yaqub": "Ya-qoob",
    "yusuf": "Yoo-soof",
    "ayyub": "Ay-yoob",
    "shuayb": "Shoo-aib",
    "musa": "Moo-saa",
    "harun": "Haa-roon",
    "dhul-kifl": "Thool-Kifl",
    "dawud": "Daa-wood",
    "sulayman": "Soo-lai-maan",
    "ilyas": "Il-yaas",
    "alyasa": "Al-ya-sa",
    "yunus": "Yoo-noos",
    "zakariya": "Za-ka-riy-yaa",
    "yahya": "Yah-yaa",
    "isa": "Ee-saa",
    "luqman": "Loq-maan",
    "dhul-qarnayn": "Thool-Qar-nain",
    "khidr": "Khidr",
    "al-khidr": "Al-Khidr",

    # Companions, Mothers of the Believers & Angels
    "abu": "A-boo",
    "bakr": "Bakr",
    "ali": "A-lee",
    "umar": "Oo-mar",
    "uthman": "Ooth-maan",
    "khadijah": "Kha-dee-ja",
    "khadija": "Kha-dee-ja",
    "aisha": "Aa-ee-sha",
    "aishah": "Aa-ee-sha",
    "hafsah": "Haf-sa",
    "fatimah": "Faa-ti-ma",
    "fatima": "Faa-ti-ma",
    "zaynab": "Zai-nab",
    "ruqayyah": "Roo-qay-ya",
    "umm": "Oomm",
    "kulthum": "Kool-thoom",
    "bilal": "Bi-laal",
    "khalid": "Khaa-lid",
    "salman": "Sal-maan",
    "hasan": "Has-san",
    "husayn": "Hoos-sain",
    "hussein": "Hoos-sain",
    "zayd": "Zaid",
    "muadh": "Moo-aath",
    "anas": "A-nas",
    "hurayrah": "Hoo-rai-ra",
    "abbas": "Ab-baas",
    "masud": "Mas-ood",
    "talhah": "Tal-ha",
    "zubayr": "Zoo-bair",
    "az-zubayr": "Az-Zoo-bair",
    "saad": "Sa-ad",
    "abdullah": "Ab-dool-laah",
    "abdurrahman": "Ab-door-Rah-maan",
    "hamzah": "Ham-za",
    "jafar": "Ja-far",
    "musab": "Moos-ab",
    "hudhayfah": "Hoo-thai-fa",
    "suhayb": "Soo-haib",
    "ammar": "Am-maar",
    "yasir": "Yaa-sir",
    "sumayyah": "Soo-may-ya",
    "asiyah": "Aa-si-ya",
    "hajar": "Haa-jar",
    "safiyyah": "Sa-fiy-ya",
    "juwayriyah": "Joo-wai-ri-ya",
    "maymunah": "Mai-moo-na",
    "sawdah": "Saw-da",
    "maryam": "Mar-yam",
    "jibril": "Jib-reel",
    "mikail": "Mee-kaa-eel",
    "israfil": "Is-raa-feel",
    "malik": "Maa-lik",
    "ridwan": "Rid-waan",
    "al-khattab": "Al-Khat-taab",
    "al-walid": "Al-Wa-leed",
    "al-farisi": "Al-Faa-ri-see",
    "as-siddiq": "As-Sid-deeq",
    "al-faruq": "Al-Faa-rooq",
    "ibn": "ibn",
    "abi": "A-bee",
    "bint": "bint",

    # Hadith Collections & Scholars
    "sahih": "Sa-heeh",
    "al-bukhari": "Al-Boo-khaa-ree",
    "bukhari": "Boo-khaa-ree",
    "tirmidhi": "Tir-mi-thee",
    "al-tirmidhi": "At-Tir-mi-thee",
    "at-tirmidhi": "At-Tir-mi-thee",
    "an-nasai": "An-Na-saa-ee",
    "nasai": "Na-saa-ee",
    "majah": "Maa-ja",
    "sunan": "Soo-nan",
    "musnad": "Moos-nad",
    "muwatta": "Moo-wat-ta",
    "riyadh": "Ri-yaad",
    "as-salihin": "As-Saa-li-heen",
    "hisn": "Hisn",
    "al-muslim": "Al-Moos-lim",
    "nawawi": "Na-wa-wee",
    "an-nawawi": "An-Na-wa-wee",
    "qurtubi": "Qoor-too-bee",
    "al-qurtubi": "Al-Qoor-too-bee",
    "kathir": "Ka-theer",
    "as-sadi": "As-Sa-dee",
    "tabari": "Ta-ba-ree",
    "at-tabari": "At-Ta-ba-ree",
    "taymiyyah": "Tai-miy-ya",
    "al-qayyim": "Al-Qay-yim",
    "albani": "Al-baa-nee",
    "al-albani": "Al-Al-baa-nee",
    "shafii": "Shaa-fi-ee",
    "ash-shafii": "Ash-Shaa-fi-ee",
    "hanbal": "Han-bal",
    "hanifa": "Ha-nee-fa",
    "hanifah": "Ha-nee-fa",
    "al-ghazali": "Al-Gha-zaa-lee",
    "ghazali": "Gha-zaa-lee",

    # All 114 Surah Names (full titles & safe forms)
    "al-fatihah": "Al-Faa-ti-ha",
    "al-fatiha": "Al-Faa-ti-ha",
    "fatihah": "Faa-ti-ha",
    "al-baqarah": "Al-Ba-qa-ra",
    "al-baqara": "Al-Ba-qa-ra",
    "baqarah": "Ba-qa-ra",
    "imran": "Im-raan",
    "al-imran": "Aal-Im-raan",
    "an-nisa": "An-Ni-saa",
    "al-maidah": "Al-Maa-ee-da",
    "maidah": "Maa-ee-da",
    "al-anam": "Al-An-aam",
    "al-araf": "Al-A-raaf",
    "al-anfal": "Al-An-faal",
    "at-tawbah": "At-Taw-ba",
    "al-tawbah": "At-Taw-ba",
    "ar-rad": "Ar-Ra-ad",
    "al-hijr": "Al-Hijr",
    "an-nahl": "An-Nahl",
    "al-isra": "Al-Is-raa",
    "al-kahf": "Al-Kahf",
    "taha": "Taa-Haa",
    "ta-ha": "Taa-Haa",
    "al-anbiya": "Al-An-bi-yaa",
    "al-hajj": "Al-Hajj",
    "al-muminun": "Al-Moo-mi-noon",
    "an-nur": "An-Noor",
    "al-furqan": "Al-Foor-qaan",
    "furqan": "Foor-qaan",
    "ash-shuara": "Ash-Shoo-a-raa",
    "al-shuara": "Ash-Shoo-a-raa",
    "an-naml": "An-Naml",
    "al-qasas": "Al-Qa-sas",
    "al-ankabut": "Al-An-ka-boot",
    "ar-rum": "Ar-Room",
    "as-sajdah": "As-Saj-da",
    "sajdah": "Saj-da",
    "al-ahzab": "Al-Ah-zaab",
    "saba": "Sa-ba",
    "fatir": "Faa-tir",
    "yasin": "Yaa-Seen",
    "ya-sin": "Yaa-Seen",
    "as-saffat": "As-Saaf-faat",
    "az-zumar": "Az-Zoo-mar",
    "ghafir": "Ghaa-fir",
    "fussilat": "Foos-si-lat",
    "ash-shura": "Ash-Shoo-raa",
    "az-zukhruf": "Az-Zookh-roof",
    "ad-dukhan": "Ad-Doo-khaan",
    "al-jathiyah": "Al-Jaa-thi-ya",
    "al-ahqaf": "Al-Ah-qaaf",
    "al-fath": "Al-Fath",
    "al-hujurat": "Al-Hoo-joo-raat",
    "qaf": "Qaaf",
    "adh-dhariyat": "Ath-Thaa-ri-yaat",
    "at-tur": "At-Toor",
    "an-najm": "An-Najm",
    "al-qamar": "Al-Qa-mar",
    "ar-rahman": "Ar-Rah-maan",
    "al-waqiah": "Al-Waa-qi-a",
    "waqiah": "Waa-qi-a",
    "al-hadid": "Al-Ha-deed",
    "al-mujadila": "Al-Moo-jaa-di-la",
    "al-mujadilah": "Al-Moo-jaa-di-la",
    "al-hashr": "Al-Hashr",
    "al-mumtahanah": "Al-Moom-ta-ha-na",
    "as-saff": "As-Saff",
    "al-jumuah": "Al-Joo-moo-a",
    "jumuah": "Joo-moo-a",
    "al-munafiqun": "Al-Moo-naa-fi-qoon",
    "at-taghabun": "At-Ta-ghaa-boon",
    "at-talaq": "At-Ta-laaq",
    "talaq": "Ta-laaq",
    "at-tahrim": "At-Tah-reem",
    "al-mulk": "Al-Moolk",
    "mulk": "Moolk",
    "al-qalam": "Al-Qa-lam",
    "al-haqqah": "Al-Haaq-qa",
    "al-maarij": "Al-Ma-aa-rij",
    "al-jinn": "Al-Jinn",
    "al-muzzammil": "Al-Mooz-zam-mil",
    "al-muddaththir": "Al-Mood-dath-thir",
    "al-qiyamah": "Al-Qi-yaa-ma",
    "qiyamah": "Qi-yaa-ma",
    "al-insan": "Al-In-saan",
    "al-mursalat": "Al-Moor-sa-laat",
    "an-naba": "An-Na-ba",
    "an-naziat": "An-Naa-zi-aat",
    "abasa": "A-ba-sa",
    "at-takwir": "At-Tak-weer",
    "al-infitar": "Al-In-fi-taar",
    "al-mutaffifin": "Al-Moo-taf-fi-feen",
    "al-inshiqaq": "Al-In-shi-qaaq",
    "al-buruj": "Al-Boo-rooj",
    "at-tariq": "At-Taa-riq",
    "al-ala": "Al-A-laa",
    "al-ghashiyah": "Al-Ghaa-shi-ya",
    "al-fajr": "Al-Fajr",
    "al-balad": "Al-Ba-lad",
    "ash-shams": "Ash-Shams",
    "al-layl": "Al-Lail",
    "ad-duha": "Ad-Doo-haa",
    "ash-sharh": "Ash-Sharh",
    "al-inshirah": "Al-In-shi-raah",
    "at-tin": "At-Teen",
    "al-alaq": "Al-A-laq",
    "al-qadr": "Al-Qadr",
    "al-bayyinah": "Al-Bay-yi-na",
    "az-zalzalah": "Az-Zal-za-la",
    "al-adiyat": "Al-Aa-di-yaat",
    "al-qariah": "Al-Qaa-ri-a",
    "at-takathur": "At-Ta-kaa-thoor",
    "al-asr": "Al-Asr",
    "al-humazah": "Al-Hoo-ma-za",
    "al-fil": "Al-Feel",
    "quraysh": "Qoo-raish",
    "quraish": "Qoo-raish",
    "al-maun": "Al-Maa-oon",
    "al-kawthar": "Al-Kaw-thar",
    "kawthar": "Kaw-thar",
    "al-kafirun": "Al-Kaa-fi-roon",
    "an-nasr": "An-Nasr",
    "al-masad": "Al-Ma-sad",
    "al-lahab": "Al-La-hab",
    "al-ikhlas": "Al-Ikh-laas",
    "ikhlas": "Ikh-laas",
    "al-falaq": "Al-Fa-laq",
    "an-nas": "An-Naas",

    # Quranic, Islamic, Fiqh & Spiritual Vocabulary
    "quran": "Qoor-aan",
    "quranic": "Qoor-aa-nik",
    "surah": "Soo-ra",
    "surahs": "Soo-ras",
    "ayah": "aa-ya",
    "ayahs": "aa-yas",
    "ayat": "aa-yaat",
    "tafsir": "taf-seer",
    "tajweed": "taj-weed",
    "qari": "qaa-ree",
    "hafiz": "haa-fiz",
    "hadith": "ha-deeth",
    "hadiths": "ha-deeths",
    "ahadith": "a-haa-deeth",
    "sunnah": "soon-nah",
    "sahaba": "Sa-haa-ba",
    "sahabah": "Sa-haa-ba",
    "sahabi": "Sa-haa-bee",
    "sahabiyyah": "Sa-haa-biy-ya",
    "tabiun": "Taa-bi-oon",
    "ummah": "oom-ma",
    "iman": "ee-maan",
    "ihsan": "ih-saan",
    "islam": "Is-laam",
    "deen": "deen",
    "dua": "doo-aa",
    "duas": "doo-aas",
    "salah": "sa-laah",
    "salat": "sa-laat",
    "zakah": "za-kaah",
    "zakat": "za-kaat",
    "sadaqah": "sa-da-qa",
    "rizq": "rizk",
    "qadr": "qa-dar",
    "qadar": "qa-dar",
    "taqwa": "taq-waa",
    "tawakkul": "ta-wak-kool",
    "sabr": "sabr",
    "shukr": "shookr",
    "dhikr": "zikr",
    "zikr": "zikr",
    "adhkar": "ath-kaar",
    "tasbih": "tas-beeh",
    "tahmid": "tah-meed",
    "takbir": "tak-beer",
    "tahlil": "tah-leel",
    "istighfar": "is-tigh-faar",
    "tawbah": "taw-ba",
    "khushu": "khoo-shoo",
    "haya": "ha-yaa",
    "yaqin": "ya-qeen",
    "niyyah": "niy-ya",
    "qalb": "qalb",
    "qulub": "qoo-loob",
    "nafs": "nafs",
    "ruh": "rooh",
    "fitrah": "fit-ra",
    "barakah": "ba-ra-ka",
    "baraka": "ba-ra-ka",
    "jannah": "Jan-na",
    "firdaus": "Fir-daws",
    "firdaws": "Fir-daws",
    "jahannam": "Ja-han-nam",
    "dunya": "doon-yaa",
    "akhirah": "aa-khi-ra",
    "barzakh": "bar-zakh",
    "sirat": "si-raat",
    "mizan": "mee-zaan",
    "arsh": "Arsh",
    "kursi": "Koor-see",
    "mahfuz": "Mah-fooz",
    "tawhid": "taw-heed",
    "shirk": "shirk",
    "bidah": "bid-a",
    "aqidah": "a-qee-da",
    "shariah": "sha-ree-a",
    "fiqh": "fiqh",
    "halal": "ha-laal",
    "haram": "ha-raam",
    "makruh": "mak-rooh",
    "mustahabb": "moos-ta-habb",
    "fard": "fard",
    "wajib": "waa-jib",
    "wudu": "woo-doo",
    "ghusl": "ghoosl",
    "tayammum": "ta-yam-moom",
    "qiblah": "qib-la",
    "adhan": "a-thaan",
    "iqamah": "i-qaa-ma",
    "fajr": "Fajr",
    "dhuhr": "Thoor",
    "zuhr": "Zoor",
    "asr": "Asr",
    "maghrib": "Magh-rib",
    "isha": "I-shaa",
    "tahajjud": "ta-haj-jood",
    "witr": "witr",
    "taraweeh": "ta-raa-weeh",
    "suhoor": "soo-hoor",
    "iftar": "if-taar",
    "ramadan": "Ra-ma-daan",
    "shawwal": "Shaw-waal",
    "muharram": "Moo-har-ram",
    "ashura": "Aa-shoo-raa",
    "dhul-hijjah": "Thool-Hij-ja",
    "hajj": "Hajj",
    "umrah": "Oom-ra",
    "tawaf": "ta-waaf",
    "ihram": "ih-raam",
    "arafah": "A-ra-fa",
    "mina": "Mi-naa",
    "muzdalifah": "Mooz-da-li-fa",
    "kabah": "Ka-ba",
    "masjid": "mas-jid",
    "masajid": "ma-saa-jid",
    "mihrab": "mih-raab",
    "minbar": "min-bar",
    "imam": "i-maam",
    "khalifah": "kha-lee-fa",
    "khilafah": "khi-laa-fa",
    "muadhdhin": "moo-ath-thin",
    "shaytan": "Shay-taan",
    "iblis": "Ib-lees",
    "dajjal": "Daj-jaal",
    "mumin": "moo-min",
    "muminun": "moo-mi-noon",
    "muttaqin": "moot-ta-qeen",
    "sabirin": "saa-bi-reen",
    "salihin": "saa-li-heen",
    "dhakirin": "thaa-ki-reen",
    "muhsin": "mooh-sin",
    "munafiq": "moo-naa-fiq",
    "kafir": "kaa-fir",
    "kuffar": "koof-faar",
    "shafaah": "sha-faa-a",
    "shahid": "sha-heed",
    "shuhada": "shoo-ha-daa",
    "muhajirun": "moo-haa-ji-roon",
    "ansar": "An-saar",
    "dawah": "da-wa",
    "hijrah": "Hij-ra",
    "makkah": "Mak-ka",
    "madinah": "Ma-dee-na",
    "quds": "Qoods",
    "al-aqsa": "Al-Aq-saa",
    "badr": "Badr",
    "uhud": "Oo-hood",
    "khandaq": "Khan-daq",
    "hudaybiyyah": "Hoo-dai-biy-ya",
    "khaybar": "Khai-bar",
    "tabuk": "Ta-book",
    "israel": "Is-raa-eel",
    "israil": "Is-raa-eel",
    "bani": "Ba-nee",
    "banu": "Ba-noo",
    "rabb": "Rabb",
    "rabbana": "Rab-ba-naa",
    "ilah": "i-laah",
    "tawrat": "Taw-raat",
    "injil": "In-jeel",
    "zabur": "Za-boor",
    "salsabil": "Sal-sa-beel",
    "tasnim": "Tas-neem",
    "zaqqum": "Zaq-qoom",
    "al-rahman": "Ar-Rah-maan",
    "al-rahim": "Ar-Ra-heem",
    "al-malik": "Al-Ma-lik",
    "al-quddus": "Al-Qood-doos",
    "al-ghafur": "Al-Gha-foor",
    "al-wadud": "Al-Wa-dood",
    "al-razzaq": "Ar-Raz-zaaq",
    "al-hakim": "Al-Ha-keem",
    "al-alim": "Al-A-leem",
    "al-sami": "As-Sa-mee",
    "al-basir": "Al-Ba-seer",
    "al-wakil": "Al-Wa-keel",
    "al-hasib": "Al-Ha-seeb",
    "al-hayy": "Al-Hayy",
    "al-qayyum": "Al-Qay-yoom",
    "al-muawwidhat": "Al-Moo-aw-wi-thaat",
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


def prepare_tts_variants(
    text: str,
    extra_phonetics: dict[str, str] | None = None,
) -> tuple[str, str, str]:
    """Return (clean_display_text, multilingual_tts_text, fallback_tts_text)."""
    display_text = text.strip()
    for pattern, replacement in _ABBREVIATION_PATTERNS:
        display_text = pattern.sub(replacement, display_text)
    display_text = re.sub(r"\s+", " ", display_text).strip()

    dynamic_map = _build_dynamic_map(extra_phonetics)

    def _phoneticize(src: str) -> str:
        tokens = []
        for token in src.split():
            m = re.match(r"^([^\w'’‘`]*)(.*?)([^\w'’‘`]*)$", token)
            if not m:
                tokens.append(token)
                continue
            prefix, core, suffix = m.groups()
            if not core:
                tokens.append(token)
                continue
            mapped = _lookup_phonetic(core, dynamic_map)
            tokens.append(f"{prefix}{mapped if mapped else core}{suffix}")
        return " ".join(tokens)

    # For MultilingualNeural voices, swap honorific phrases into native diacriticized Arabic
    # first so Arabic words/vowels are spoken authentically, then phoneticize remaining terms.
    ar_honorifics_text = display_text
    for pattern, ar_phrase in _ARABIC_HONORIFIC_PATTERNS:
        ar_honorifics_text = pattern.sub(ar_phrase, ar_honorifics_text)

    multilingual_text = _phoneticize(ar_honorifics_text)
    fallback_text = _phoneticize(display_text)
    return display_text, multilingual_text, fallback_text


def prepare_tts_narration(
    text: str,
    extra_phonetics: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Backward-compatible wrapper returning (clean_display_text, fallback_tts_text)."""
    display_text, _, fallback_text = prepare_tts_variants(text, extra_phonetics)
    return display_text, fallback_text
