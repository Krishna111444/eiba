/* Static UI translations, ported from cleansight/i18n/translations.py (the
   single source of truth -- update there first, then mirror here).
   Machine-assisted, not native-reviewed; scientific evidence text is always
   shown in English by design (see that file's docstring). */

const SUPPORTED_LANGUAGES = {
  en: "English",
  hi: "Hindi (हिन्दी)",
  te: "Telugu (తెలుగు)",
  ta: "Tamil (தமிழ்)",
};

const I18N = {
  en: {
    drop_title: "Drop a photo or tap to choose",
    drop_meta: "JPG / PNG · analysed locally in your browser",
    scan_button: "Run on-device scan",
    camera_button: "Use camera",
    engine_ready: "On-device AI ready. Photos stay on this device.",
    output_language_label: "Output language",
    no_detection_message:
      "No waste was detected in this image above the confidence threshold. No evidence-based interpretation or disposal recommendation is generated, because there is no detected waste category for either to be about.",
    recommendations_heading: "Recommendations:",
    recommendation_plastic: "Dispose of in an authorised recycling stream where available; keep separate from organic waste.",
    recommendation_paper: "Dispose of in a paper/cardboard recovery stream where available; keep dry.",
    recommendation_metal: "Dispose of in a recyclable-material collection stream where available.",
    recommendation_glass: "Dispose of in a recyclable-material collection stream where available.",
    recommendation_organic: "Dispose of via composting or biomethanation facilities where available; segregate from dry waste.",
    recommendation_other: "Dispose of at a designated waste-collection point; avoid open dumping or burning.",
    consent_checkbox_label:
      "Help build real community data: save this scan's litter-coverage ratio and detected categories anonymously",
    consent_saved_message: "Saved anonymously. Thank you - this is now part of the real community dataset.",
    offline_queued_message:
      "Could not reach the server right now. Your scan was saved on this device and will sync automatically once connectivity returns.",
  },
  hi: {
    drop_title: "फ़ोटो यहाँ छोड़ें या चुनने के लिए टैप करें",
    drop_meta: "JPG / PNG · विश्लेषण आपके ब्राउज़र में ही होता है",
    scan_button: "डिवाइस पर स्कैन करें",
    camera_button: "कैमरा इस्तेमाल करें",
    engine_ready: "डिवाइस पर AI तैयार है। फ़ोटो इसी डिवाइस पर रहती हैं।",
    output_language_label: "आउटपुट भाषा",
    no_detection_message:
      "इस छवि में विश्वास सीमा से ऊपर कोई कचरा नहीं मिला। कोई साक्ष्य-आधारित व्याख्या या निपटान सिफारिश नहीं दी जा रही है, क्योंकि कोई पहचाना गया कचरा श्रेणी नहीं है जिसके बारे में बात की जाए।",
    recommendations_heading: "सिफारिशें:",
    recommendation_plastic: "जहाँ उपलब्ध हो वहाँ अधिकृत पुनर्चक्रण व्यवस्था में निपटान करें; जैविक कचरे से अलग रखें।",
    recommendation_paper: "जहाँ उपलब्ध हो वहाँ कागज़/कार्डबोर्ड रीसाइक्लिंग व्यवस्था में निपटान करें; सूखा रखें।",
    recommendation_metal: "जहाँ उपलब्ध हो वहाँ पुनर्चक्रण योग्य सामग्री संग्रह व्यवस्था में निपटान करें।",
    recommendation_glass: "जहाँ उपलब्ध हो वहाँ पुनर्चक्रण योग्य सामग्री संग्रह व्यवस्था में निपटान करें।",
    recommendation_organic: "जहाँ उपलब्ध हो वहाँ कंपोस्टिंग या बायोमीथेनेशन सुविधा में निपटान करें; सूखे कचरे से अलग करें।",
    recommendation_other: "निर्दिष्ट कचरा संग्रहण स्थल पर निपटान करें; खुले में फेंकने या जलाने से बचें।",
    consent_checkbox_label:
      "वास्तविक सामुदायिक डेटा बनाने में मदद करें: इस स्कैन का कचरा-कवरेज अनुपात और पहचानी गई श्रेणियाँ गुमनाम रूप से सहेजें",
    consent_saved_message: "गुमनाम रूप से सहेजा गया। धन्यवाद - यह अब वास्तविक सामुदायिक डेटासेट का हिस्सा है।",
    offline_queued_message:
      "अभी सर्वर से संपर्क नहीं हो सका। आपका स्कैन इस डिवाइस पर सहेजा गया है और कनेक्टिविटी वापस आने पर स्वचालित रूप से सिंक हो जाएगा।",
  },
  te: {
    drop_title: "ఫోటోను ఇక్కడ వదలండి లేదా ఎంచుకోవడానికి నొక్కండి",
    drop_meta: "JPG / PNG · విశ్లేషణ మీ బ్రౌజర్‌లోనే జరుగుతుంది",
    scan_button: "డివైస్‌లోనే స్కాన్ చేయండి",
    camera_button: "కెమెరా వాడండి",
    engine_ready: "డివైస్‌లో AI సిద్ధం. ఫోటోలు ఈ డివైస్‌లోనే ఉంటాయి.",
    output_language_label: "అవుట్‌పుట్ భాష",
    no_detection_message:
      "ఈ చిత్రంలో నమ్మక పరిమితి కంటే ఎక్కువగా ఎలాంటి వ్యర్థాలు గుర్తించబడలేదు. గుర్తించిన వ్యర్థ వర్గం లేనందున, ఆధార-ఆధారిత వివరణ లేదా పారవేత సిఫార్సు ఇవ్వబడలేదు.",
    recommendations_heading: "సిఫార్సులు:",
    recommendation_plastic: "అందుబాటులో ఉంటే అధీకృత రీసైక్లింగ్ విధానంలో పారవేయండి; సేంద్రియ వ్యర్థాల నుండి వేరుగా ఉంచండి.",
    recommendation_paper: "అందుబాటులో ఉంటే పేపర్/కార్డ్‌బోర్డ్ రికవరీ విధానంలో పారవేయండి; పొడిగా ఉంచండి.",
    recommendation_metal: "అందుబాటులో ఉంటే రీసైకిల్ చేయదగిన పదార్థాల సేకరణ విధానంలో పారవేయండి.",
    recommendation_glass: "అందుబాటులో ఉంటే రీసైకిల్ చేయదగిన పదార్థాల సేకరణ విధానంలో పారవేయండి.",
    recommendation_organic: "అందుబాటులో ఉంటే కంపోస్టింగ్ లేదా బయోమిథనేషన్ సౌకర్యంలో పారవేయండి; పొడి వ్యర్థాల నుండి వేరు చేయండి.",
    recommendation_other: "నిర్దేశిత వ్యర్థాల సేకరణ కేంద్రంలో పారవేయండి; బహిరంగంగా పడేయడం లేదా కాల్చడం నివారించండి.",
    consent_checkbox_label:
      "వాస్తవ సామాజిక డేటాను నిర్మించడంలో సహాయం చేయండి: ఈ స్కాన్ యొక్క వ్యర్థ-కవరేజ్ నిష్పత్తి మరియు గుర్తించిన వర్గాలను అనామకంగా సేవ్ చేయండి",
    consent_saved_message: "అనామకంగా సేవ్ చేయబడింది. ధన్యవాదాలు - ఇది ఇప్పుడు వాస్తవ సామాజిక డేటాసెట్‌లో భాగం.",
    offline_queued_message:
      "ఇప్పుడు సర్వర్‌ను చేరుకోలేకపోయాం. మీ స్కాన్ ఈ డివైస్‌లో సేవ్ చేయబడింది మరియు కనెక్టివిటీ తిరిగి వచ్చినప్పుడు స్వయంచాలకంగా సింక్ అవుతుంది.",
  },
  ta: {
    drop_title: "புகைப்படத்தை இங்கே விடவும் அல்லது தேர்வு செய்யத் தட்டவும்",
    drop_meta: "JPG / PNG · பகுப்பாய்வு உங்கள் உலாவியிலேயே நடக்கும்",
    scan_button: "சாதனத்திலேயே ஸ்கேன் செய்யவும்",
    camera_button: "கேமராவைப் பயன்படுத்தவும்",
    engine_ready: "சாதனத்தில் AI தயார். புகைப்படங்கள் இந்தச் சாதனத்திலேயே இருக்கும்.",
    output_language_label: "வெளியீட்டு மொழி",
    no_detection_message:
      "இந்த படத்தில் நம்பக அளவுக்கு மேல் எந்த கழிவும் கண்டறியப்படவில்லை. கண்டறியப்பட்ட கழிவு வகை இல்லாததால், ஆதார-அடிப்படையிலான விளக்கம் அல்லது அகற்றல் பரிந்துரை எதுவும் வழங்கப்படவில்லை.",
    recommendations_heading: "பரிந்துரைகள்:",
    recommendation_plastic: "கிடைக்கும் இடத்தில் அங்கீகரிக்கப்பட்ட மறுசுழற்சி முறையில் அகற்றவும்; ஆர்கானிக் கழிவிலிருந்து தனியாக வைக்கவும்.",
    recommendation_paper: "கிடைக்கும் இடத்தில் காகிதம்/அட்டை மீட்பு முறையில் அகற்றவும்; உலர்ந்த நிலையில் வைக்கவும்.",
    recommendation_metal: "கிடைக்கும் இடத்தில் மறுசுழற்சி செய்யத்தக்க பொருள் சேகரிப்பு முறையில் அகற்றவும்.",
    recommendation_glass: "கிடைக்கும் இடத்தில் மறுசுழற்சி செய்யத்தக்க பொருள் சேகரிப்பு முறையில் அகற்றவும்.",
    recommendation_organic: "கிடைக்கும் இடத்தில் உரமாக்கல் அல்லது உயிர்-மீத்தேனேஷன் வசதியில் அகற்றவும்; உலர் கழிவிலிருந்து பிரிக்கவும்.",
    recommendation_other: "குறிப்பிட்ட கழிவு சேகரிப்பு மையத்தில் அகற்றவும்; திறந்தவெளியில் கொட்டுதல் அல்லது எரித்தலைத் தவிர்க்கவும்.",
    consent_checkbox_label:
      "உண்மையான சமூக தரவை உருவாக்க உதவுங்கள்: இந்த ஸ்கேனின் கழிவு-பரவல் விகிதம் மற்றும் கண்டறியப்பட்ட வகைகளை அநாமதேயமாக சேமிக்கவும்",
    consent_saved_message: "அநாமதேயமாக சேமிக்கப்பட்டது. நன்றி - இது இப்போது உண்மையான சமூக தரவுத்தொகுப்பின் ஒரு பகுதி.",
    offline_queued_message:
      "இப்போது சேவையகத்தை அடைய முடியவில்லை. உங்கள் ஸ்கேன் இந்த சாதனத்தில் சேமிக்கப்பட்டது மற்றும் இணைப்பு திரும்பியவுடன் தானாகவே ஒத்திசைக்கப்படும்.",
  },
};

function t(key, lang) {
  const table = I18N[lang] || I18N.en;
  return table[key] ?? I18N.en[key] ?? key;
}
