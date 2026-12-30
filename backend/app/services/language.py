"""Multilingual detection and semantic normalization for English, Tamil, and Tanglish.

Key design rule:
- Preserve technical terms (API, login, React, Razorpay, dashboard, e-commerce, etc.) intact.
- Detect Tamil script (Unicode range U+0B80..U+0BFF), Tanglish markers, mixed Tamil-English, and English.
- Normalize Tamil and Tanglish concepts into semantic cues so requirement extraction is
  semantically consistent across all three languages while preserving verbatim user quotes.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

TAMIL_UNICODE_RE = re.compile(r"[\u0B80-\u0BFF]")

TANGLISH_MARKERS = {
    "panna", "pannanum", "pannu", "pannunga", "venum", "vendum", "irukku", "irukkanum",
    "iruku", "oru", "enakku", "enaku", "namma", "unga", "athu", "ithu", "idhu", "adhu",
    "la", "kku", "kaga", "ku", "mudiyum", "mudiyuma", "podanum", "serkanum", "vaikanum",
    "vaikkanum", "kudukka", "kodukkanum", "paaka", "paakkanum", "seiyanum", "senju",
    "uruvakkanum", "seekiram", "sekiram", "nalla", "romba", "konjam", "ella", "ellam",
    "mattrum", "illama", "illai", "illa", "thevai", "theva", "solla", "sollunga",
    "epdi", "eppadi", "enna", "enga", "eppo", "yaaru", "yaru", "veetla", "kadai",
    "vivasayi", "vivasayigal", "vyabari", "viyabari", "vyabarigal", "maanavar", "manavar",
    "panam", "selavu", "kalam", "neram", "vela", "velai", "porul", "vaanga", "vikka",
    "thittam", "thiram", "payan", "payanalar", "kootu", "mathiri", "maathiri",
    "add pannu", "build pannanum", "create pannanum", "use panna", "set pannanum",
    "ready pannanum", "complete pannanum", "fast ah", "quick ah", "modern ah", "simple ah",
    "nalla design", "online la", "mobile la", "app la", "site la", "website la",
}

# Semantic bridge from Tamil / Tanglish terms to canonical English analysis concepts.
# NOTE: Original user sentences are ALWAYS quoted verbatim for traceability.
SEMANTIC_SYNONYMS: List[Tuple[str, str]] = [
    # Agriculture / Farmers
    ("விவசாயிகள்", "farmers"),
    ("விவசாயி", "farmer"),
    ("விவசாய", "agriculture"),
    ("பயிர்", "crop"),
    ("பயிர்கள்", "crops"),
    ("மண்", "soil"),
    ("வியாபாரிகள்", "retailers traders"),
    ("வியாபாரி", "retailer trader"),
    ("சந்தையை", "marketplace"),
    ("சந்தை", "marketplace"),
    ("ஆன்லைன் சந்தை", "online marketplace"),
    ("உருவாக்க வேண்டும்", "build create"),
    ("உருவாக்கணும்", "build create"),
    ("வேண்டும்", "need required"),
    ("பரிந்துரை", "recommendation"),
    ("விற்பனை", "sales selling"),
    ("வாங்க", "buy purchase"),
    # E-commerce / Payments
    ("பணம் செலுத்தும்", "online payment"),
    ("ஆன்லைன் பேமெண்ட்", "online payment"),
    ("ஆன்லைன் கட்டணம்", "online payment"),
    ("கட்டணம்", "payment"),
    ("பேமெண்ட்", "payment"),
    ("உள்நுழைவு", "login authentication"),
    ("லாகின்", "login authentication"),
    ("கணக்கு", "account"),
    ("பொருட்கள்", "products"),
    ("பொருள்", "product"),
    ("வண்டி", "cart"),
    ("ஆர்டர்", "order"),
    ("டெலிவரி", "delivery"),
    ("வாடிக்கையாளர்", "customer"),
    ("விற்பனையாளர்", "seller vendor"),
    # General project words
    ("வலைத்தளம்", "website"),
    ("இணையதளம்", "website"),
    ("ஆப்", "app"),
    ("செயலி", "app application"),
    ("மொபைல்", "mobile"),
    ("டாஷ்போர்டு", "dashboard"),
    ("நிர்வாகி", "admin"),
    ("நிர்வாகம்", "admin management"),
    ("மாணவர்கள்", "students"),
    ("மாணவர்", "student"),
    ("ஆசிரியர்", "teacher"),
    ("மருத்துவமனை", "hospital"),
    ("நோயாளி", "patient"),
    ("மருத்துவர்", "doctor"),
    ("முன்பதிவு", "booking appointment"),
    ("அறிவிப்பு", "notification"),
    ("பாதுகாப்பு", "security"),
    ("விரைவாக", "quickly"),
    ("வேகமாக", "quickly"),
    ("சீக்கிரம்", "quickly"),
    ("நவீன", "modern"),
    ("அழகான", "attractive modern"),
    ("எளிமையான", "simple"),
    ("பட்ஜெட்", "budget"),
    ("காலக்கெடு", "deadline"),
    ("தேவை", "requirement needed"),
    ("சேர்க்க", "add"),
    ("மற்றும்", "and"),
    ("அல்லது", "or"),
    ("மட்டும்", "only"),
    ("இல்லாமல்", "without"),
    ("பதிவு செய்த", "registered"),
    ("பார்வையாளர்கள்", "visitors guests"),
    ("இலவசமாக", "free"),
    ("அனுமதி", "allow"),
    # Tanglish phrases
    ("vivasayigal", "farmers"),
    ("vivasayi", "farmer"),
    ("viyabari", "retailers"),
    ("vyabari", "retailers"),
    ("vyabarigal", "retailers"),
    ("vivasayam", "agriculture"),
    ("sandhai", "marketplace"),
    ("payir", "crop"),
    ("panam", "payment"),
    ("seekiram", "quickly"),
    ("sekiram", "quickly"),
    ("uruvakkanum", "build create"),
    ("pannanum", "build need"),
    ("venum", "need required"),
    ("vendum", "need required"),
    ("serkanum", "add"),
    ("podanum", "add include"),
    ("maathiri", "like"),
    ("nalla", "good modern"),
    ("azhagana", "attractive modern"),
    ("simple ah", "simple"),
    ("modern ah", "modern"),
    ("fast ah", "quickly"),
    ("quick ah", "quickly"),
    ("seekiram ah", "quickly"),
    ("illama", "without"),
    ("matum", "only"),
    ("mattum", "only"),
    ("manavargal", "students"),
    ("maanavar", "student"),
    ("maruthuvamanai", "hospital"),
    ("kadai", "shop store e-commerce"),
    ("porul", "product"),
    ("vaanga", "buy"),
    ("vikka", "sell"),
]


def detect_language(text: str) -> str:
    """Detect input language: 'ta', 'tanglish', 'mixed', or 'en'."""
    if not text or not text.strip():
        return "en"

    tamil_chars = len(TAMIL_UNICODE_RE.findall(text))
    latin_words = re.findall(r"[A-Za-z]+", text)
    lower = text.lower()

    if tamil_chars >= 4:
        # Mixed if substantial English technical/non-trivial words coexist
        if len(latin_words) >= 3:
            return "mixed"
        return "ta"

    # Check Tanglish markers (word-boundary and phrase matching)
    hits = 0
    for marker in TANGLISH_MARKERS:
        if " " in marker:
            if marker in lower:
                hits += 2
        else:
            if re.search(rf"\b{re.escape(marker)}\b", lower):
                hits += 1

    if hits >= 2:
        return "tanglish"
    if hits == 1 and len(latin_words) <= 8:
        return "tanglish"

    return "en"


def normalize_for_analysis(text: str) -> str:
    """Create a semantically enriched lowercase shadow copy for cross-lingual matching.

    Original text is NEVER overwritten — this copy is used purely for concept extraction.
    """
    enriched = text
    lower = text.lower()
    additions: List[str] = []

    for src, target in SEMANTIC_SYNONYMS:
        if TAMIL_UNICODE_RE.search(src):
            if src in enriched:
                additions.append(target)
        else:
            if re.search(rf"\b{re.escape(src)}\b", lower):
                additions.append(target)

    if additions:
        return f"{lower} " + " ".join(dict.fromkeys(additions))
    return lower


def language_label(code: str) -> str:
    return {
        "en": "English",
        "ta": "தமிழ் (Tamil)",
        "tanglish": "Tanglish",
        "mixed": "Tamil + English (Mixed)",
    }.get(code, "English")


def localize_question(key: str, default_en: str, lang: str) -> str:
    """Return high-quality natural phrasing in English, Tamil, or Tanglish."""
    templates: Dict[str, Dict[str, str]] = {
        "website_purpose": {
            "ta": "உங்கள் வலைத்தளத்தின் முக்கிய நோக்கம் என்ன?",
            "tanglish": "Unga website-oda main purpose enna?",
        },
        "specific_functionality": {
            "ta": "பயனர்கள் இந்த அமைப்பில் கட்டாயம் செய்ய வேண்டிய முக்கிய செயல்பாடுகள் (features) என்ன?",
            "tanglish": "Users indha platform-la compulsory ah panna vendiya main features / actions enna?",
        },
        "target_audience": {
            "ta": "இந்த திட்டத்தின் முக்கிய இலக்கு பயனர்கள் (target audience) யார்?",
            "tanglish": "Indha project-oda main target audience / users yaaru?",
        },
        "payment_gateway": {
            "ta": "எந்த கட்டண நுழைவாயிலை (Payment Gateway) ஒருங்கிணைக்க வேண்டும்?",
            "tanglish": "Endha payment gateway integrate pannanum? (e.g., Razorpay, Stripe, UPI, illa Cash on Delivery)",
        },
        "exact_deadline": {
            "ta": "உங்கள் திட்டத்திற்கான எதிர்பார்க்கப்படும் நிறைவுத் தேதி (deadline) என்ன?",
            "tanglish": "Indha project-oda expected completion date / exact deadline enna?",
        },
        "required_pages": {
            "ta": "எந்தெந்த பக்கங்கள் அல்லது திரைகள் கட்டாயம் தேவை?",
            "tanglish": "Endha pages / screens compulsory ah venum?",
        },
        "acceptance_criteria": {
            "ta": "திட்டம் வெற்றிகரமாக முடிந்துவிட்டது என்பதை எவ்வாறு சரிபார்க்க வேண்டும்?",
            "tanglish": "Project complete aagiduchu nu eppadi verify pannuvom (acceptance criteria enna)?",
        },
        "design_style": {
            "ta": "நீங்கள் எந்த வடிவமைப்பு பாணியை (design style) விரும்புகிறீர்கள்?",
            "tanglish": "Neenga endha design style prefer panreenga?",
        },
        "budget": {
            "ta": "இந்த திட்டத்திற்கான தோராயமான பட்ஜெட் அல்லது ஹோஸ்டிங் செலவு வரம்பு என்ன?",
            "tanglish": "Indha project-ku rough budget / hosting cost limit enna?",
        },
        "user_roles": {
            "ta": "எந்தெந்த பயனர் வகைகளும் அனுமதிகளும் (user roles & permissions) தேவை?",
            "tanglish": "Yaaru yaaru indha app use pannuvanga (user roles & permissions enna)?",
        },
        "tech_stack": {
            "ta": "பயன்படுத்த வேண்டிய தொழில்நுட்பம் குறித்து ஏதேனும் கட்டாயம் உள்ளதா?",
            "tanglish": "Specific tech stack (frontend/backend/DB) edhavadhu compulsory ah venuma?",
        },
        "auth_method": {
            "ta": "பயனர் உள்நுழைவுக்கு (login) எந்த அங்கீகார முறை தேவை?",
            "tanglish": "Login / authentication-ku endha method venum?",
        },
        "platform_target": {
            "ta": "இதை வலைத்தளமாக உருவாக்க வேண்டுமா, மொபைல் செயலியாகவா, அல்லது இரண்டாகவுமா?",
            "tanglish": "Idhu Web app ah, Mobile app ah, illa rendum ah create pannanum?",
        },
        "data_source": {
            "ta": "இந்த திட்டத்திற்கான தரவுகள் (datasets/data) எங்கிருந்து பெறப்படும்?",
            "tanglish": "Data / dataset enga irundhu varum? Ungakitta existing data irukka?",
        },
        "deployment_target": {
            "ta": "இந்த திட்டத்தை எங்கு வெளியிடத் (deploy/host) திட்டமிடுகிறீர்கள்?",
            "tanglish": "Indha project ah enga deploy/host panna plan irukku?",
        },
        "offline_low_bandwidth": {
            "ta": "குறைந்த இணைய வேகப் பகுதிகளில் செயல்பட வேண்டுமா?",
            "tanglish": "Low internet / rural areas la work aagura maathiri offline support venuma?",
        },
        "logistics_delivery": {
            "ta": "பொருள் விநியோகம் மற்றும் விலை நிர்ணயம் எவ்வாறு செயல்படும்?",
            "tanglish": "Delivery / logistics and pricing negotiation eppadi handle pannanum?",
        },
        "ml_scope": {
            "ta": "பரிந்துரை அல்லது கணிப்பு அம்சத்திற்கு ஏற்கனவே தரவுத்தொகுப்பு உள்ளதா?",
            "tanglish": "Recommendation / prediction feature-ku ungakitta dataset already irukka?",
        },
        "scale_nfr": {
            "ta": "ஆரம்பத்தில் எவ்வளவு பயனர்கள் எதிர்பார்க்கப்படுகிறார்கள்?",
            "tanglish": "Start la evlo users / traffic expect panreenga?",
        },
        "language_support": {
            "ta": "பயனர் இடைமுகம் எந்தெந்த மொழிகளில் இருக்க வேண்டும்?",
            "tanglish": "App UI endha languages la irukkanum?",
        },
        "notifications_channel": {
            "ta": "அறிவிப்புகள் மின்னஞ்சல், குறுஞ்செய்தி, WhatsApp அல்லது Push மூலம் செல்ல வேண்டுமா?",
            "tanglish": "Notifications Email, SMS, WhatsApp illa Push notification la poganuma?",
        },
    }
    if lang in ("ta", "tanglish") and key in templates and lang in templates[key]:
        return templates[key][lang]
    return default_en


def localize_options(key: str, default_en: List[str], lang: str) -> List[str]:
    """Provide natural Tamil/Tanglish multiple-choice options when available."""
    opts: Dict[str, Dict[str, List[str]]] = {
        "website_purpose": {
            "ta": ["வணிக வலைத்தளம்", "மின்-வணிக வலைத்தளம் (E-commerce)", "சுயவிவர வலைத்தளம் (Portfolio)", "கல்வி வலைத்தளம்", "மற்றவை"],
            "tanglish": ["Business website", "E-commerce website", "Portfolio website", "Educational website", "Other"],
        },
        "design_style": {
            "ta": ["எளிமையான மற்றும் நவீன வடிவமைப்பு", "தொழில்முறை நிறுவனப் பாணி", "படைப்பாற்றல் மற்றும் வண்ணமயமானது", "தனிப்பட்ட விருப்பம்"],
            "tanglish": ["Minimal & modern", "Professional corporate", "Creative & colourful", "Custom preference"],
        },
        "auth_method": {
            "ta": ["மின்னஞ்சல் + கடவுச்சொல்", "மொபைல் OTP", "Google உள்நுழைவு (OAuth)", "இரண்டு-நிலை பாதுகாப்பு (2FA) உடன்"],
            "tanglish": ["Email + Password", "Mobile OTP", "Google Sign-In (OAuth)", "Email + 2FA"],
        },
        "payment_gateway": {
            "ta": ["Razorpay (UPI / அட்டைகள்)", "Stripe (சர்வதேசம்)", "PayU / Cashfree", "நேரடி கட்டணம் (Cash on Delivery)"],
            "tanglish": ["Razorpay (India/UPI)", "Stripe (Global)", "PayU / Cashfree", "Cash on Delivery only"],
        },
    }
    if lang in ("ta", "tanglish") and key in opts and lang in opts[key]:
        return opts[key][lang]
    return default_en


def detect_uncertain_translation_note(text: str, lang: str) -> str:
    """Return a gentle clarification hint if mixed/Tanglish wording contains ambiguous colloquial terms."""
    if lang not in ("ta", "tanglish", "mixed"):
        return ""
    ambiguous = []
    lower = text.lower()
    if re.search(r"\b(nalla|super|semma|best|mass)\b", lower):
        ambiguous.append("qualitative terms (e.g. 'nalla' / 'best') were treated as unclear design/quality goals")
    if re.search(r"\b(seekiram|sekiram|fast ah|quick ah)\b", lower) or "விரைவாக" in text or "சீக்கிரம்" in text:
        ambiguous.append("urgency phrase ('seekiram' / 'விரைவாக') was NOT converted into a guessed deadline")
    if re.search(r"\b(mathiri|maathiri)\b", lower):
        ambiguous.append("comparison phrase ('maathiri') may need an exact reference product/example")
    if not ambiguous:
        return ""
    return "Translation/intent check: " + "; ".join(ambiguous) + "."
