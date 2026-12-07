"""Static translations of fixed UI/template strings only.

Deliberate design choice: scientific evidence text and citations are never
machine-translated at runtime (translating a scientific claim on the fly is
exactly the kind of uncontrolled text generation this project avoids -
mistranslation could alter a causal claim or a caveat). Evidence snippets
are always shown in English with a note explaining why. Only the fixed
template strings below (headers, recommendations, the no-evidence message)
are translated, and they were translated by this project's own (non-native,
machine-assisted) effort - they must be reviewed by a native speaker before
any real community-facing use. See README limitations.
"""

SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi (हिन्दी)",
    "te": "Telugu (తెలుగు)",
    "ta": "Tamil (தமிழ்)",
}

TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "no_detection_message": (
            "No waste was detected in this image above the confidence threshold. No "
            "evidence-based interpretation or disposal recommendation is generated, because "
            "there is no detected waste category for either to be about."
        ),
        "no_evidence_message": (
            "No relevant scientific evidence was retrieved for this observation from the "
            "current evidence library. No environmental-health interpretation is provided; "
            "only the general disposal recommendations below are shown."
        ),
        "evidence_heading": "Relevant scientific evidence retrieved for this observation:",
        "evidence_caveat": (
            "This is retrieved background evidence, not a diagnosis or a measurement of "
            "this specific location's risk."
        ),
        "recommendations_heading": "Recommendations:",
        "recommendation_plastic": "Dispose of in an authorised recycling stream where available; keep separate from organic waste.",
        "recommendation_paper": "Dispose of in a paper/cardboard recovery stream where available; keep dry.",
        "recommendation_metal": "Dispose of in a recyclable-material collection stream where available.",
        "recommendation_glass": "Dispose of in a recyclable-material collection stream where available.",
        "recommendation_organic": "Dispose of via composting or biomethanation facilities where available; segregate from dry waste.",
        "recommendation_other": "Dispose of at a designated waste-collection point; avoid open dumping or burning.",
        "output_language_label": "Output language",
        "provide_location_label": "Provide location",
        "consent_checkbox_label": (
            "Help build real community data: save this scan's litter-coverage ratio and "
            "detected categories anonymously"
        ),
        "consent_saved_message": "Saved anonymously. Thank you - this is now part of the real community dataset.",
        "consent_already_saved_message": "Already saved for this image.",
        "offline_queued_message": (
            "Could not reach the server right now. Your scan was saved on this device and "
            "will sync automatically once connectivity returns."
        ),
        "drop_title": "Drop a photo or tap to choose",
        "drop_meta": "JPG / PNG · analysed locally in your browser",
        "scan_button": "Run on-device scan",
        "camera_button": "Use camera",
        "engine_ready": "On-device AI ready. Photos stay on this device.",
    },
    "hi": {
        "no_detection_message": (
            "इस छवि में विश्वास सीमा से ऊपर कोई कचरा नहीं मिला। कोई साक्ष्य-आधारित व्याख्या या निपटान "
            "सिफारिश नहीं दी जा रही है, क्योंकि कोई पहचाना गया कचरा श्रेणी नहीं है जिसके बारे में बात की जाए।"
        ),
        "no_evidence_message": (
            "मौजूदा evidence library में इस अवलोकन के लिए कोई प्रासंगिक वैज्ञानिक प्रमाण नहीं मिला। "
            "कोई पर्यावरण-स्वास्थ्य व्याख्या प्रस्तुत नहीं की जा रही है; केवल सामान्य निपटान सिफारिशें नीचे दी गई हैं।"
        ),
        "evidence_heading": "इस अवलोकन के लिए प्राप्त प्रासंगिक वैज्ञानिक प्रमाण:",
        "evidence_caveat": "यह पृष्ठभूमि प्रमाण है, इस विशिष्ट स्थान के जोखिम का निदान या माप नहीं है।",
        "recommendations_heading": "सिफारिशें:",
        "recommendation_plastic": "जहाँ उपलब्ध हो वहाँ अधिकृत पुनर्चक्रण व्यवस्था में निपटान करें; जैविक कचरे से अलग रखें।",
        "recommendation_paper": "जहाँ उपलब्ध हो वहाँ कागज़/कार्डबोर्ड रीसाइक्लिंग व्यवस्था में निपटान करें; सूखा रखें।",
        "recommendation_metal": "जहाँ उपलब्ध हो वहाँ पुनर्चक्रण योग्य सामग्री संग्रह व्यवस्था में निपटान करें।",
        "recommendation_glass": "जहाँ उपलब्ध हो वहाँ पुनर्चक्रण योग्य सामग्री संग्रह व्यवस्था में निपटान करें।",
        "recommendation_organic": "जहाँ उपलब्ध हो वहाँ कंपोस्टिंग या बायोमीथेनेशन सुविधा में निपटान करें; सूखे कचरे से अलग करें।",
        "recommendation_other": "निर्दिष्ट कचरा संग्रहण स्थल पर निपटान करें; खुले में फेंकने या जलाने से बचें।",
        "output_language_label": "आउटपुट भाषा",
        "provide_location_label": "स्थान प्रदान करें",
        "consent_checkbox_label": (
            "वास्तविक सामुदायिक डेटा बनाने में मदद करें: इस स्कैन का कचरा-कवरेज अनुपात और पहचानी "
            "गई श्रेणियाँ गुमनाम रूप से सहेजें"
        ),
        "consent_saved_message": "गुमनाम रूप से सहेजा गया। धन्यवाद - यह अब वास्तविक सामुदायिक डेटासेट का हिस्सा है।",
        "consent_already_saved_message": "इस छवि के लिए पहले से सहेजा गया है।",
        "offline_queued_message": (
            "अभी सर्वर से संपर्क नहीं हो सका। आपका स्कैन इस डिवाइस पर सहेजा गया है और कनेक्टिविटी "
            "वापस आने पर स्वचालित रूप से सिंक हो जाएगा।"
        ),
        "drop_title": "फ़ोटो यहाँ छोड़ें या चुनने के लिए टैप करें",
        "drop_meta": "JPG / PNG · विश्लेषण आपके ब्राउज़र में ही होता है",
        "scan_button": "डिवाइस पर स्कैन करें",
        "camera_button": "कैमरा इस्तेमाल करें",
        "engine_ready": "डिवाइस पर AI तैयार है। फ़ोटो इसी डिवाइस पर रहती हैं।",
    },
    "te": {
        "no_detection_message": (
            "ఈ చిత్రంలో నమ్మక పరిమితి కంటే ఎక్కువగా ఎలాంటి వ్యర్థాలు గుర్తించబడలేదు. గుర్తించిన వ్యర్థ "
            "వర్గం లేనందున, ఆధార-ఆధారిత వివరణ లేదా పారవేత సిఫార్సు ఇవ్వబడలేదు."
        ),
        "no_evidence_message": (
            "ప్రస్తుత evidence library నుండి ఈ పరిశీలనకు సంబంధిత శాస్త్రీయ ఆధారాలు దొరకలేదు. "
            "పర్యావరణ-ఆరోగ్య వివరణ ఇవ్వబడలేదు; కింద సాధారణ పారవేత సిఫార్సులు మాత్రమే చూపబడ్డాయి."
        ),
        "evidence_heading": "ఈ పరిశీలన కోసం లభించిన సంబంధిత శాస్త్రీయ ఆధారాలు:",
        "evidence_caveat": "ఇది నేపథ్య ఆధారం మాత్రమే, ఈ నిర్దిష్ట ప్రాంతపు ప్రమాదాన్ని నిర్ధారించడం లేదా కొలవడం కాదు.",
        "recommendations_heading": "సిఫార్సులు:",
        "recommendation_plastic": "అందుబాటులో ఉంటే అధీకృత రీసైక్లింగ్ విధానంలో పారవేయండి; సేంద్రియ వ్యర్థాల నుండి వేరుగా ఉంచండి.",
        "recommendation_paper": "అందుబాటులో ఉంటే పేపర్/కార్డ్‌బోర్డ్ రికవరీ విధానంలో పారవేయండి; పొడిగా ఉంచండి.",
        "recommendation_metal": "అందుబాటులో ఉంటే రీసైకిల్ చేయదగిన పదార్థాల సేకరణ విధానంలో పారవేయండి.",
        "recommendation_glass": "అందుబాటులో ఉంటే రీసైకిల్ చేయదగిన పదార్థాల సేకరణ విధానంలో పారవేయండి.",
        "recommendation_organic": "అందుబాటులో ఉంటే కంపోస్టింగ్ లేదా బయోమిథనేషన్ సౌకర్యంలో పారవేయండి; పొడి వ్యర్థాల నుండి వేరు చేయండి.",
        "recommendation_other": "నిర్దేశిత వ్యర్థాల సేకరణ కేంద్రంలో పారవేయండి; బహిరంగంగా పడేయడం లేదా కాల్చడం నివారించండి.",
        "output_language_label": "అవుట్‌పుట్ భాష",
        "provide_location_label": "స్థానాన్ని అందించండి",
        "consent_checkbox_label": (
            "వాస్తవ సామాజిక డేటాను నిర్మించడంలో సహాయం చేయండి: ఈ స్కాన్ యొక్క వ్యర్థ-కవరేజ్ నిష్పత్తి "
            "మరియు గుర్తించిన వర్గాలను అనామకంగా సేవ్ చేయండి"
        ),
        "consent_saved_message": "అనామకంగా సేవ్ చేయబడింది. ధన్యవాదాలు - ఇది ఇప్పుడు వాస్తవ సామాజిక డేటాసెట్‌లో భాగం.",
        "consent_already_saved_message": "ఈ చిత్రం కోసం ఇప్పటికే సేవ్ చేయబడింది.",
        "offline_queued_message": (
            "ఇప్పుడు సర్వర్‌ను చేరుకోలేకపోయాం. మీ స్కాన్ ఈ డివైస్‌లో సేవ్ చేయబడింది మరియు కనెక్టివిటీ "
            "తిరిగి వచ్చినప్పుడు స్వయంచాలకంగా సింక్ అవుతుంది."
        ),
        "drop_title": "ఫోటోను ఇక్కడ వదలండి లేదా ఎంచుకోవడానికి నొక్కండి",
        "drop_meta": "JPG / PNG · విశ్లేషణ మీ బ్రౌజర్‌లోనే జరుగుతుంది",
        "scan_button": "డివైస్‌లోనే స్కాన్ చేయండి",
        "camera_button": "కెమెరా వాడండి",
        "engine_ready": "డివైస్‌లో AI సిద్ధం. ఫోటోలు ఈ డివైస్‌లోనే ఉంటాయి.",
    },
    "ta": {
        "no_detection_message": (
            "இந்த படத்தில் நம்பக அளவுக்கு மேல் எந்த கழிவும் கண்டறியப்படவில்லை. கண்டறியப்பட்ட கழிவு "
            "வகை இல்லாததால், ஆதார-அடிப்படையிலான விளக்கம் அல்லது அகற்றல் பரிந்துரை எதுவும் "
            "வழங்கப்படவில்லை."
        ),
        "no_evidence_message": (
            "இந்த கண்காணிப்புக்கு தற்போதைய evidence library-இல் தொடர்புடைய அறிவியல் சான்று "
            "கிடைக்கவில்லை. சுற்றுச்சூழல்-ஆரோக்கிய விளக்கம் வழங்கப்படவில்லை; கீழே பொதுவான "
            "அகற்றல் பரிந்துரைகள் மட்டும் காட்டப்படுகின்றன."
        ),
        "evidence_heading": "இந்த கண்காணிப்புக்காக கிடைத்த தொடர்புடைய அறிவியல் சான்றுகள்:",
        "evidence_caveat": (
            "இது பின்னணி சான்று மட்டுமே; இது இந்த குறிப்பிட்ட இடத்தின் ஆபத்தை கண்டறிதல் "
            "அல்லது அளவீடு அல்ல."
        ),
        "recommendations_heading": "பரிந்துரைகள்:",
        "recommendation_plastic": "கிடைக்கும் இடத்தில் அங்கீகரிக்கப்பட்ட மறுசுழற்சி முறையில் அகற்றவும்; "
        "ஆர்கானிக் கழிவிலிருந்து தனியாக வைக்கவும்.",
        "recommendation_paper": "கிடைக்கும் இடத்தில் காகிதம்/அட்டை மீட்பு முறையில் அகற்றவும்; உலர்ந்த "
        "நிலையில் வைக்கவும்.",
        "recommendation_metal": "கிடைக்கும் இடத்தில் மறுசுழற்சி செய்யத்தக்க பொருள் சேகரிப்பு முறையில் அகற்றவும்.",
        "recommendation_glass": "கிடைக்கும் இடத்தில் மறுசுழற்சி செய்யத்தக்க பொருள் சேகரிப்பு முறையில் அகற்றவும்.",
        "recommendation_organic": "கிடைக்கும் இடத்தில் உரமாக்கல் அல்லது உயிர்-மீத்தேனேஷன் வசதியில் அகற்றவும்; "
        "உலர் கழிவிலிருந்து பிரிக்கவும்.",
        "recommendation_other": "குறிப்பிட்ட கழிவு சேகரிப்பு மையத்தில் அகற்றவும்; திறந்தவெளியில் கொட்டுதல் "
        "அல்லது எரித்தலைத் தவிர்க்கவும்.",
        "output_language_label": "வெளியீட்டு மொழி",
        "provide_location_label": "இடத்தை வழங்கவும்",
        "consent_checkbox_label": (
            "உண்மையான சமூக தரவை உருவாக்க உதவுங்கள்: இந்த ஸ்கேனின் கழிவு-பரவல் விகிதம் மற்றும் "
            "கண்டறியப்பட்ட வகைகளை அநாமதேயமாக சேமிக்கவும்"
        ),
        "consent_saved_message": "அநாமதேயமாக சேமிக்கப்பட்டது. நன்றி - இது இப்போது உண்மையான சமூக தரவுத்தொகுப்பின் ஒரு பகுதி.",
        "consent_already_saved_message": "இந்த படத்திற்கு ஏற்கனவே சேமிக்கப்பட்டது.",
        "offline_queued_message": (
            "இப்போது சேவையகத்தை அடைய முடியவில்லை. உங்கள் ஸ்கேன் இந்த சாதனத்தில் சேமிக்கப்பட்டது "
            "மற்றும் இணைப்பு திரும்பியவுடன் தானாகவே ஒத்திசைக்கப்படும்."
        ),
        "drop_title": "புகைப்படத்தை இங்கே விடவும் அல்லது தேர்வு செய்யத் தட்டவும்",
        "drop_meta": "JPG / PNG · பகுப்பாய்வு உங்கள் உலாவியிலேயே நடக்கும்",
        "scan_button": "சாதனத்திலேயே ஸ்கேன் செய்யவும்",
        "camera_button": "கேமராவைப் பயன்படுத்தவும்",
        "engine_ready": "சாதனத்தில் AI தயார். புகைப்படங்கள் இந்தச் சாதனத்திலேயே இருக்கும்.",
    },
}


def translate(key: str, lang: str = "en") -> str:
    lang_table = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return lang_table.get(key, TRANSLATIONS["en"].get(key, key))
