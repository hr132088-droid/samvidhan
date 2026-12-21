/* ==========================================================================
   Samvidhan Saathi — Frontend Controller (Zero-build vanilla ES6)
   ========================================================================== */
(() => {
  "use strict";

  const THEMES = [
    { id: "midnight-gold", label: "Midnight Gold" },
    { id: "parchment-classic", label: "Parchment Classic" },
    { id: "royal-navy", label: "Royal Navy" },
    { id: "heritage-emerald", label: "Heritage Emerald" },
  ];

  const SPEECH_LOCALES = {
    en: "en-IN",
    hi: "hi-IN",
    kn: "kn-IN",
    ta: "ta-IN",
    te: "te-IN",
  };

  const I18N = {
    en: {
      brand_title: "Samvidhan Saathi",
      brand_tagline: "The Living Constitution",
      reopen_book: "Reopen Book",
      skip_intro: "Skip intro",
      click_to_open: "Click to open the Constitution",
      sound_on: "Sound On",
      sound_off: "Sound Off",
      greeting_kicker: "Constitutional Companion",
      greeting_title: "Ask the Constitution of India",
      greeting_subtitle: "Receive verified verbatim Articles paired with plain-language explanations in your chosen language.",
      input_label: "Your constitutional question",
      input_placeholder: "Ask about Fundamental Rights, Article 21, Directive Principles, or a real-life situation…",
      enter_hint: "Enter to ask · Shift+Enter for newline",
      speak: "Speak",
      listening: "Listening…",
      ask_btn: "Ask Saathi",
      thinking: "Consulting the Constitution…",
      chip_fr: "Fundamental Rights",
      chip_a21: "Article 21: Life & Liberty",
      chip_dpsp: "Directive Principles of State Policy",
      chip_fd: "Fundamental Duties",
      chip_a14: "Article 14: Equality before Law",
      chip_scenario: "Check a Real-Life Scenario",
      ask_next: "Ask Next",
      copy_full_summary: "Copy Full Summary",
      scenario_prefix: "My rights scenario: ",
      part_iii_note: "Note: Most Fundamental Rights under Part III apply against the State (as defined in Article 12), not against private individuals or organisations.",
      recent_queries: "Recent Queries",
      new_chat: "New Chat",
      clear_history: "Clear History",
      bookmark: "Save",
      bookmarked: "Saved",
      download_card: "Download Card",
      pipeline_label: "Verification Pipeline",
      explore_title: "Explore Featured Articles",
      explore_subtitle: "Click any folio card to inspect its verbatim text and explanation.",
      feat_14_title: "Equality Before Law",
      feat_14_desc: "Guarantees every person equal protection of the laws within the territory of India.",
      feat_19_title: "Six Freedoms of Citizens",
      feat_19_desc: "Protects speech, assembly, association, movement, residence, and profession.",
      feat_21_title: "Life & Personal Liberty",
      feat_21_desc: "The cornerstone of dignity, privacy, and due process against arbitrary action.",
      feat_32_title: "Constitutional Remedies",
      feat_32_desc: "Empowers citizens to approach the Supreme Court directly for rights enforcement.",
      explanation_label: "Plain-Language Explanation",
      example_label: "Real-Life Example",
      deep_dive: "Deep Dive: Full Constitutional Text",
      badge_adaptive: "Adaptive Conversational Depth · Layman Mode",
      badge_pathfinding: "Jurisdictional Pathfinding",
      copy_quote: "Copy Quote",
      copied: "Copied!",
      listen: "Listen",
      stop: "Stop",
      footer_text: "Samvidhan Saathi provides general constitutional awareness only and is not legal advice.",
      empty_error: "Please enter a question about the Constitution of India.",
      speech_unsupported: "Voice input is not supported in this browser.",
    },
    hi: {
      brand_title: "संविधान साथी",
      brand_tagline: "जीवंत संविधान",
      reopen_book: "पुस्तक फिर खोलें",
      skip_intro: "परिचय छोड़ें",
      click_to_open: "संविधान खोलने के लिए क्लिक करें",
      sound_on: "ध्वनि चालू",
      sound_off: "ध्वनि बंद",
      greeting_kicker: "संवैधानिक मार्गदर्शक",
      greeting_title: "भारत के संविधान से पूछें",
      greeting_subtitle: "सत्यापित मूल अनुच्छेद और अपनी भाषा में सरल व्याख्या प्राप्त करें।",
      input_label: "आपका संवैधानिक प्रश्न",
      input_placeholder: "मौलिक अधिकार, अनुच्छेद 21, नीति निदेशक तत्व या किसी स्थिति के बारे में पूछें…",
      enter_hint: "पूछने के लिए Enter · नई पंक्ति के लिए Shift+Enter",
      speak: "बोलें",
      listening: "सुन रहे हैं…",
      ask_btn: "साथी से पूछें",
      thinking: "संविधान में खोज रहे हैं…",
      chip_fr: "मौलिक अधिकार",
      chip_a21: "अनुच्छेद 21: जीवन और स्वतंत्रता",
      chip_dpsp: "राज्य के नीति निदेशक तत्व",
      chip_fd: "मौलिक कर्तव्य",
      chip_a14: "अनुच्छेद 14: विधि के समक्ष समता",
      chip_scenario: "वास्तविक स्थिति जांचें",
      ask_next: "आगे पूछें",
      copy_full_summary: "पूरा सारांश कॉपी करें",
      scenario_prefix: "मेरी अधिकार स्थिति: ",
      part_iii_note: "नोट: भाग III के अंतर्गत अधिकांश मौलिक अधिकार राज्य (अनुच्छेद 12 में परिभाषित) के विरुद्ध लागू होते हैं, निजी व्यक्तियों या संगठनों के विरुद्ध नहीं।",
      recent_queries: "हाल के प्रश्न",
      new_chat: "नई चैट",
      clear_history: "इतिहास मिटाएं",
      bookmark: "सहेजें",
      bookmarked: "सहेजा गया",
      download_card: "कार्ड डाउनलोड करें",
      pipeline_label: "सत्यापन प्रक्रिया",
      explore_title: "प्रमुख अनुच्छेद देखें",
      explore_subtitle: "मूल पाठ और व्याख्या देखने के लिए किसी भी कार्ड पर क्लिक करें।",
      feat_14_title: "विधि के समक्ष समता",
      feat_14_desc: "भारत में प्रत्येक व्यक्ति को कानून के समान संरक्षण की गारंटी देता है।",
      feat_19_title: "नागरिकों की छह स्वतंत्रताएं",
      feat_19_desc: "अभिव्यक्ति, सभा, संघ, आवागमन, निवास और व्यवसाय की रक्षा करता है।",
      feat_21_title: "जीवन और व्यक्तिगत स्वतंत्रता",
      feat_21_desc: "गरिमा, निजता और निष्पक्ष प्रक्रिया की आधारशिला।",
      feat_32_title: "संवैधानिक उपचारों का अधिकार",
      feat_32_desc: "अधिकारों की रक्षा हेतु सीधे सर्वोच्च न्यायालय जाने का अधिकार।",
      explanation_label: "सरल भाषा में व्याख्या",
      example_label: "वास्तविक जीवन का उदाहरण",
      deep_dive: "गहराई से पढ़ें: मूल संवैधानिक पाठ",
      badge_adaptive: "अनुकूलित सरल भाषा · जन-सामान्य मोड",
      badge_pathfinding: "क्षेत्राधिकार मार्गनिर्धारण",
      copy_quote: "उद्धरण कॉपी करें",
      copied: "कॉपी हो गया!",
      listen: "सुनें",
      stop: "रोकें",
      footer_text: "संविधान साथी केवल सामान्य संवैधानिक जागरूकता के लिए है, यह कानूनी सलाह नहीं है।",
      empty_error: "कृपया भारत के संविधान से संबंधित एक प्रश्न लिखें।",
      speech_unsupported: "इस ब्राउज़र में वॉयस इनपुट समर्थित नहीं है।",
    },
    kn: {
      brand_title: "ಸಂವಿಧಾನ ಸಾಥಿ",
      brand_tagline: "ಜೀವಂತ ಸಂವಿಧಾನ",
      reopen_book: "ಪುಸ್ತಕ ಮತ್ತೆ ತೆರೆಯಿರಿ",
      skip_intro: "ಪರಿಚಯ ಬಿಟ್ಟುಬಿಡಿ",
      click_to_open: "ಸಂವಿಧಾನ ತೆರೆಯಲು ಕ್ಲಿಕ್ ಮಾಡಿ",
      sound_on: "ಧ್ವನಿ ಆನ್",
      sound_off: "ಧ್ವನಿ ಆಫ್",
      greeting_kicker: "ಸಾಂವಿಧಾನಿಕ ಸಂಗಾತಿ",
      greeting_title: "ಭಾರತದ ಸಂವಿಧಾನವನ್ನು ಕೇಳಿ",
      greeting_subtitle: "ದೃಢೀಕೃತ ಮೂಲ ವಿಧಿಗಳು ಮತ್ತು ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಸರಳ ವಿವರಣೆ ಪಡೆಯಿರಿ.",
      input_label: "ನಿಮ್ಮ ಸಾಂವಿಧಾನಿಕ ಪ್ರಶ್ನೆ",
      input_placeholder: "ಮೂಲಭೂತ ಹಕ್ಕುಗಳು, ವಿಧಿ 21, ನಿರ್ದೇಶಕ ತತ್ವಗಳ ಬಗ್ಗೆ ಕೇಳಿ…",
      enter_hint: "ಕೇಳಲು Enter · ಹೊಸ ಸಾಲಿಗೆ Shift+Enter",
      speak: "ಮಾತನಾಡಿ",
      listening: "ಕೇಳುತ್ತಿದೆ…",
      ask_btn: "ಸಾಥಿಯನ್ನು ಕೇಳಿ",
      thinking: "ಸಂವಿಧಾನವನ್ನು ಪರಿಶೀಲಿಸುತ್ತಿದೆ…",
      chip_fr: "ಮೂಲಭೂತ ಹಕ್ಕುಗಳು",
      chip_a21: "ವಿಧಿ 21: ಜೀವನ ಮತ್ತು ಸ್ವಾತಂತ್ರ್ಯ",
      chip_dpsp: "ರಾಜ್ಯ ನೀತಿ ನಿರ್ದೇಶಕ ತತ್ವಗಳು",
      chip_fd: "ಮೂಲಭೂತ ಕರ್ತವ್ಯಗಳು",
      chip_a14: "ವಿಧಿ 14: ಕಾನೂನಿನ ಮುಂದೆ ಸಮಾನತೆ",
      chip_scenario: "ನಿಜ ಜೀವನದ ಸನ್ನಿವೇಶ ಪರಿಶೀಲಿಸಿ",
      ask_next: "ಮುಂದೆ ಕೇಳಿ",
      copy_full_summary: "ಪೂರ್ಣ ಸಾರಾಂಶ ಕಾಪಿ ಮಾಡಿ",
      scenario_prefix: "ನನ್ನ ಹಕ್ಕುಗಳ ಸನ್ನಿವೇಶ: ",
      part_iii_note: "ಗಮನಿಸಿ: ಭಾಗ III ರ ಅಡಿಯಲ್ಲಿನ ಬಹುತೇಕ ಮೂಲಭೂತ ಹಕ್ಕುಗಳು ರಾಜ್ಯದ (ವಿಧಿ 12 ರಲ್ಲಿ ವ್ಯಾಖ್ಯಾನಿಸಲಾದಂತೆ) ವಿರುದ್ಧ ಅನ್ವಯಿಸುತ್ತವೆ, ಖಾಸಗಿ ವ್ಯಕ್ತಿಗಳು ಅಥವಾ ಸಂಸ್ಥೆಗಳ ವಿರುದ್ಧವಲ್ಲ.",
      recent_queries: "ಇತ್ತೀಚಿನ ಪ್ರಶ್ನೆಗಳು",
      new_chat: "ಹೊಸ ಚಾಟ್",
      clear_history: "ಇತಿಹಾಸ ಅಳಿಸಿ",
      bookmark: "ಉಳಿಸಿ",
      bookmarked: "ಉಳಿಸಲಾಗಿದೆ",
      download_card: "ಕಾರ್ಡ್ ಡೌನ್‌ಲೋಡ್",
      pipeline_label: "ದೃಢೀಕರಣ ಹಂತಗಳು",
      explore_title: "ಪ್ರಮುಖ ವಿಧಿಗಳನ್ನು ನೋಡಿ",
      explore_subtitle: "ವಿವರಗಳನ್ನು ನೋಡಲು ಯಾವುದೇ ಕಾರ್ಡ್ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ.",
      feat_14_title: "ಕಾನೂನಿನ ಮುಂದೆ ಸಮಾನತೆ",
      feat_14_desc: "ಭಾರತದ ಪ್ರತಿಯೊಬ್ಬರಿಗೂ ಕಾನೂನಿನ ಸಮಾನ ರಕ್ಷಣೆಯನ್ನು ಖಾತರಿಪಡಿಸುತ್ತದೆ.",
      feat_19_title: "ಆರು ಸ್ವಾತಂತ್ರ್ಯಗಳು",
      feat_19_desc: "ವಾಕ್, ಸಭೆ, ಸಂಘ, ಸಂಚಾರ, ವಾಸ ಮತ್ತು ವೃತ್ತಿಯ ಹಕ್ಕುಗಳನ್ನು ರಕ್ಷಿಸುತ್ತದೆ.",
      feat_21_title: "ಜೀವನ ಮತ್ತು ವೈಯಕ್ತಿಕ ಸ್ವಾತಂತ್ರ್ಯ",
      feat_21_desc: "ಘನತೆ, ಖಾಸಗಿತನ ಮತ್ತು ನ್ಯಾಯಯುತ ಪ್ರಕ್ರಿಯೆಯ ಮೂಲಾಧಾರ.",
      feat_32_title: "ಸಾಂವಿಧಾನಿಕ ಪರಿಹಾರಗಳ ಹಕ್ಕು",
      feat_32_desc: "ಹಕ್ಕುಗಳ ರಕ್ಷಣೆಗಾಗಿ ನೇರವಾಗಿ ಸುಪ್ರೀಂ ಕೋರ್ಟ್‌ಗೆ ಹೋಗುವ ಅಧಿಕಾರ.",
      explanation_label: "ಸರಳ ಭಾಷೆಯ ವಿವರಣೆ",
      example_label: "ನಿಜ ಜೀವನದ ಉದಾಹರಣೆ",
      deep_dive: "ಆಳವಾದ ಅಧ್ಯಯನ: ಮೂಲ ಸಂವಿಧಾನ ಪಠ್ಯ",
      badge_adaptive: "ಸರಳ ಭಾಷಾ ಮಟ್ಟ · ಸಾಮಾನ್ಯ ಮೋಡ್",
      badge_pathfinding: "ನ್ಯಾಯವ್ಯಾಪ್ತಿ ಮಾರ್ಗದರ್ಶನ",
      copy_quote: "ಉಲ್ಲೇಖ ಕಾಪಿ ಮಾಡಿ",
      copied: "ಕಾಪಿ ಆಗಿದೆ!",
      listen: "ಕೇಳಿ",
      stop: "ನಿಲ್ಲಿಸಿ",
      footer_text: "ಸಂವಿಧಾನ ಸಾಥಿ ಕೇವಲ ಸಾಮಾನ್ಯ ಸಾಂವಿಧಾನಿಕ ಅರಿವಿಗಾಗಿ ಮಾತ್ರ; ಇದು ಕಾನೂನು ಸಲಹೆಯಲ್ಲ.",
      empty_error: "ದಯವಿಟ್ಟು ಭಾರತದ ಸಂವಿಧಾನದ ಕುರಿತು ಪ್ರಶ್ನೆಯನ್ನು ನಮೂದಿಸಿ.",
      speech_unsupported: "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಇನ್‌ಪುಟ್ ಬೆಂಬಲಿತವಾಗಿಲ್ಲ.",
    },
    ta: {
      brand_title: "சம்விதான் சாத்தி",
      brand_tagline: "வாழும் அரசியலமைப்பு",
      reopen_book: "புத்தகத்தை மீண்டும் திற",
      skip_intro: "அறிமுகத்தைத் தவிர்க்கவும்",
      click_to_open: "அரசியலமைப்பைத் திறக்க கிளிக் செய்க",
      sound_on: "ஒலி ஆன்",
      sound_off: "ஒலி ஆஃப்",
      greeting_kicker: "அரசியலமைப்புத் தோழன்",
      greeting_title: "இந்திய அரசியலமைப்பிடம் கேளுங்கள்",
      greeting_subtitle: "உறுதிசெய்யப்பட்ட மூலப் பிரிவுகள் மற்றும் உங்கள் மொழியில் எளிய விளக்கத்தைப் பெறுங்கள்.",
      input_label: "உங்கள் அரசியலமைப்புக் கேள்வி",
      input_placeholder: "அடிப்படை உரிமைகள், பிரிவு 21, வழிகாட்டுதல் நெறிமுறைகள் பற்றி கேளுங்கள்…",
      enter_hint: "கேட்க Enter · புதிய வரிக்கு Shift+Enter",
      speak: "பேசுக",
      listening: "கேட்கிறது…",
      ask_btn: "சாத்தியிடம் கேளுங்கள்",
      thinking: "அரசியலமைப்பை ஆராய்கிறது…",
      chip_fr: "அடிப்படை உரிமைகள்",
      chip_a21: "பிரிவு 21: வாழ்வு மற்றும் சுதந்திரம்",
      chip_dpsp: "அரசு வழிகாட்டுதல் நெறிமுறைகள்",
      chip_fd: "அடிப்படைக் கடமைகள்",
      chip_a14: "பிரிவு 14: சட்டத்தின் முன் சமத்துவம்",
      chip_scenario: "நடைமுறை சூழலைச் சரிபார்",
      ask_next: "அடுத்து கேளுங்கள்",
      copy_full_summary: "முழு சுருக்கத்தை நகலெடு",
      scenario_prefix: "எனது உரிமைச் சூழல்: ",
      part_iii_note: "குறிப்பு: பகுதி III இன் கீழ் உள்ள பெரும்பாலான அடிப்படை உரிமைகள் அரசுக்கு (பிரிவு 12 இல் வரையறுக்கப்பட்டுள்ளது) எதிராகவே பொருந்தும், தனிநபர்கள் அல்லது தனியார் நிறுவனங்களுக்கு எதிராக அல்ல.",
      recent_queries: "சமீபத்திய கேள்விகள்",
      new_chat: "புதிய அரட்டை",
      clear_history: "வரலாற்றை அழி",
      bookmark: "சேமி",
      bookmarked: "சேமிக்கப்பட்டது",
      download_card: "அட்டையைப் பதிவிறக்கு",
      pipeline_label: "சரிபார்ப்பு செயல்முறை",
      explore_title: "முக்கியப் பிரிவுகளைக் காண்க",
      explore_subtitle: "விளக்கத்தைக் காண எந்த அட்டையையும் கிளிக் செய்க.",
      feat_14_title: "சட்டத்தின் முன் சமத்துவம்",
      feat_14_desc: "இந்தியாவில் அனைவருக்கும் சட்டத்தின் சமமான பாதுகாப்பை உறுதி செய்கிறது.",
      feat_19_title: "ஆறு சுதந்திரங்கள்",
      feat_19_desc: "பேச்சு, கூட்டம், சங்கம், இயக்கம், குடியிருப்பு மற்றும் தொழில் சுதந்திரத்தைப் பாதுகாக்கிறது.",
      feat_21_title: "வாழ்வு மற்றும் தனிப்பட்ட சுதந்திரம்",
      feat_21_desc: "கண்ணியம், தனியுரிமை மற்றும் நியாயமான நடைமுறையின் அடித்தளம்.",
      feat_32_title: "அரசியலமைப்புத் தீர்வுகள்",
      feat_32_desc: "உரிமைகளைப் பாதுகாக்க நேரடியாக உச்ச நீதிமன்றத்தை அணுகும் அதிகாரம்.",
      explanation_label: "எளிய மொழி விளக்கம்",
      example_label: "நடைமுறை உதாரணம்",
      deep_dive: "விரிவான பார்வை: மூல அரசியலமைப்பு உரை",
      badge_adaptive: "எளிய மொழி நிலை · பொதுமக்கள் முறை",
      badge_pathfinding: "அதிகார வரம்பு வழிகாட்டல்",
      copy_quote: "மேற்கோளை நகலெடு",
      copied: "நகலெடுக்கப்பட்டது!",
      listen: "கேளுங்கள்",
      stop: "நிறுத்து",
      footer_text: "சம்விதான் சாத்தி பொது அரசியலமைப்பு விழிப்புணர்வுக்காக மட்டுமே; இது சட்ட ஆலோசனை அல்ல.",
      empty_error: "இந்திய அரசியலமைப்பு குறித்த கேள்வியை உள்ளிடவும்.",
      speech_unsupported: "இந்த உலாவியில் குரல் உள்ளீடு ஆதரிக்கப்படவில்லை.",
    },
    te: {
      brand_title: "సంవిధాన్ సాథీ",
      brand_tagline: "సజీవ రాజ్యాంగం",
      reopen_book: "పుస్తకాన్ని మళ్లీ తెరవండి",
      skip_intro: "పరిచయాన్ని దాటవేయండి",
      click_to_open: "రాజ్యాంగాన్ని తెరవడానికి క్లిక్ చేయండి",
      sound_on: "శబ్దం ఆన్",
      sound_off: "శబ్దం ఆఫ్",
      greeting_kicker: "రాజ్యాంగ మార్గదర్శి",
      greeting_title: "భారత రాజ్యాంగాన్ని అడగండి",
      greeting_subtitle: "ధృవీకరించబడిన మూల అధికరణలు మరియు మీ భాషలో సరళమైన వివరణ పొందండి.",
      input_label: "మీ రాజ్యాంగ ప్రశ్న",
      input_placeholder: "ప్రాథమిక హక్కులు, అధికరణ 21, ఆదేశిక సూత్రాల గురించి అడగండి…",
      enter_hint: "అడగడానికి Enter · కొత్త లైన్ కోసం Shift+Enter",
      speak: "మాట్లాడండి",
      listening: "వింటోంది…",
      ask_btn: "సాథీని అడగండి",
      thinking: "రాజ్యాంగాన్ని పరిశీలిస్తోంది…",
      chip_fr: "ప్రాథమిక హక్కులు",
      chip_a21: "అధికరణ 21: జీవించే హక్కు",
      chip_dpsp: "ఆదేశిక సూత్రాలు",
      chip_fd: "ప్రాథమిక విధులు",
      chip_a14: "అధికరణ 14: చట్టం ముందు సమానత్వం",
      chip_scenario: "నిజ జీవిత పరిస్థితిని తనిఖీ చేయండి",
      ask_next: "తర్వాత అడగండి",
      copy_full_summary: "పూర్తి సారాంశాన్ని కాపీ చేయండి",
      scenario_prefix: "నా హక్కుల పరిస్థితి: ",
      part_iii_note: "గమనిక: భాగం III కింద ఉన్న చాలా ప్రాథమిక హక్కులు రాజ్యానికి (అధికరణ 12 లో నిర్వచించినట్లు) వ్యతిరేకంగా వర్తిస్తాయి, ప్రైవేట్ వ్యక్తులు లేదా సంస్థలకు వ్యతిరేకంగా కాదు.",
      recent_queries: "ఇటీవలి ప్రశ్నలు",
      new_chat: "కొత్త చాట్",
      clear_history: "చరిత్రను తుడిచివేయి",
      bookmark: "సేవ్ చేయి",
      bookmarked: "సేవ్ చేయబడింది",
      download_card: "కార్డు డౌన్‌లోడ్",
      pipeline_label: "ధృవీకరణ దశలు",
      explore_title: "ప్రముఖ అధికరణలను చూడండి",
      explore_subtitle: "వివరణ చూడటానికి ఏదైనా కార్డుపై క్లిక్ చేయండి.",
      feat_14_title: "చట్టం ముందు సమానత్వం",
      feat_14_desc: "భారతదేశంలో ప్రతి వ్యక్తికీ చట్టం యొక్క సమాన రక్షణను కల్పిస్తుంది.",
      feat_19_title: "ఆరు స్వేచ్ఛలు",
      feat_19_desc: "వాక్, సమావేశ, సంఘ, సంచార, నివాస మరియు వృత్తి స్వేచ్ఛలను రక్షిస్తుంది.",
      feat_21_title: "జీవించే మరియు వ్యక్తిగత స్వేచ్ఛ",
      feat_21_desc: "గౌరవం, గోప్యత మరియు న్యాయమైన ప్రక్రియకు పునాది.",
      feat_32_title: "రాజ్యాంగ పరిహారాల హక్కు",
      feat_32_desc: "హక్కుల రక్షణ కోసం నేరుగా సుప్రీంకోర్టును ఆశ్రయించే హక్కు.",
      explanation_label: "సరళమైన వివరణ",
      example_label: "నిజ జీవిత ఉదాహరణ",
      deep_dive: "లోతుగా చదవండి: మూల రాజ్యాంగ పాఠ్యం",
      badge_adaptive: "సులభ భాషా స్థాయి · సామాన్య మోడ్",
      badge_pathfinding: "అధికార పరిధి మార్గదర్శనం",
      copy_quote: "కోట్ కాపీ చేయండి",
      copied: "కాపీ అయింది!",
      listen: "వినండి",
      stop: "ఆపండి",
      footer_text: "సంవిధాన్ సాథీ సాధారణ రాజ్యాంగ అవగాహన కోసం మాత్రమే; ఇది న్యాయ సలహా కాదు.",
      empty_error: "దయచేసి భారత రాజ్యాంగంపై ఒక ప్రశ్నను నమోదు చేయండి.",
      speech_unsupported: "ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్‌కు మద్దతు లేదు.",
    },
  };

  // State
  let currentLang = localStorage.getItem("saathi_lang") || "en";
  if (!I18N[currentLang]) currentLang = "en";
  const DEPTH_KEY = "samvidhan_depth_mode";
  let currentDepth = localStorage.getItem(DEPTH_KEY) || "layman";
  if (!["layman", "student", "legal"].includes(currentDepth)) currentDepth = "layman";
  let lastQuery = "";

  let currentThemeIdx = Math.max(
    0,
    THEMES.findIndex((t) => t.id === (localStorage.getItem("saathi_theme") || "midnight-gold"))
  );
  let soundEnabled = false;
  let pendingClarification = null;
  let activeSpeech = null;
  let recognition = null;
  let isListening = false;
  const sessionId = localStorage.getItem("saathi_session") || `sess_${Date.now()}`;
  localStorage.setItem("saathi_session", sessionId);

  // Elements
  const ambientWaves = document.getElementById("ambientWaves");
  const readingProgress = document.getElementById("readingProgress");
  const bookIntro = document.getElementById("book-intro");
  const bookStage = document.getElementById("bookStage");
  const book3d = bookStage ? bookStage.querySelector(".book-3d") : null;
  const introCue = document.getElementById("introCue");
  const skipIntroBtn = document.getElementById("skipIntroBtn");
  const reopenBookBtn = document.getElementById("reopenBookBtn");
  const soundToggle = document.getElementById("soundToggle");
  const soundLabel = document.getElementById("soundLabel");
  const soundWavePath = document.getElementById("soundWavePath");
  const themeCycleBtn = document.getElementById("themeCycleBtn");
  const themeLabel = document.getElementById("themeLabel");
  const langPills = document.querySelectorAll(".lang-pill");

  const askCard = document.getElementById("askCard");
  const chatForm = document.getElementById("chatForm");
  const queryInput = document.getElementById("queryInput");
  const charCount = document.getElementById("charCount");
  const micBtn = document.getElementById("mic-btn");
  const micLabel = document.getElementById("micLabel");
  const submitBtn = document.getElementById("submitBtn");
  const inlineError = document.getElementById("inlineError");

  const pipelineSection = document.getElementById("pipelineSection");
  const pipelineGrid = document.getElementById("pipelineGrid");
  const pipelineInspector = document.getElementById("pipelineInspector");
  const scenarioChipBtn = document.getElementById("scenarioChipBtn");
  const HISTORY_KEY = "samvidhan_history_v1";
  const historyToggleBtn = document.getElementById("historyToggleBtn");
  const historyCount = document.getElementById("historyCount");
  const historyList = document.getElementById("historyList");
  const newChatBtn = document.getElementById("newChatBtn");
  const clearHistoryBtn = document.getElementById("clearHistoryBtn");
  let sessionHistory = [];

  function loadHistory() {
    try {
      const parsed = JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveHistory(items) {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, 20)));
    } catch {
      // ignore storage quota errors
    }
  }

  function renderHistory() {
    const items = loadHistory();
    if (historyCount) historyCount.textContent = `(${items.length})`;
    if (!historyList) return;
    historyList.innerHTML = "";
    items.forEach((item) => {
      const row = document.createElement("div");
      row.className = "history-item";
      const loadBtn = document.createElement("button");
      loadBtn.type = "button";
      loadBtn.className = "history-item-btn";
      loadBtn.textContent = item.question;
      loadBtn.addEventListener("click", () => {
        if (queryInput) {
          queryInput.value = item.question;
          updateCharCount();
        }
        renderPipeline(item.response?.steps || []);
        renderResults(item.response || {});
        resultsSection?.scrollIntoView({ behavior: "smooth", block: "nearest" });
      });
      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "history-del-btn";
      delBtn.setAttribute("aria-label", "Delete");
      delBtn.textContent = "×";
      delBtn.addEventListener("click", () => {
        const next = loadHistory().filter((x) => x.id !== item.id);
        saveHistory(next);
        renderHistory();
      });
      row.append(loadBtn, delBtn);
      historyList.appendChild(row);
    });
  }

  historyToggleBtn?.addEventListener("click", () => {
    if (!historyList) return;
    const willOpen = historyList.hidden;
    historyList.hidden = !willOpen;
    historyToggleBtn.setAttribute("aria-expanded", String(willOpen));
  });

  clearHistoryBtn?.addEventListener("click", () => {
    saveHistory([]);
    renderHistory();
  });

  newChatBtn?.addEventListener("click", () => {
    sessionHistory = [];
    pendingClarification = null;
    if (queryInput) {
      queryInput.value = "";
      updateCharCount();
      queryInput.focus();
    }
    if (resultsSection) resultsSection.hidden = true;
    if (pipelineSection) pipelineSection.hidden = true;
    stopSpeech();
  });

  renderHistory();

  const resultsSection = document.getElementById("resultsSection");
  let lastLatencyMs = null;
  let lastVerifiedIds = [];
  let thinkingTimer = null;
  const statusBanner = document.getElementById("statusBanner");
  const folioList = document.getElementById("folioList");
  const disclaimerNote = document.getElementById("disclaimerNote");

  // ── Theme Cycling ────────────────────────────────────────────────────────
  function applyTheme(idx) {
    currentThemeIdx = idx % THEMES.length;
    const theme = THEMES[currentThemeIdx];
    document.documentElement.setAttribute("data-theme", theme.id);
    if (themeLabel) themeLabel.textContent = theme.label;
    localStorage.setItem("saathi_theme", theme.id);
  }
  applyTheme(currentThemeIdx);
  themeCycleBtn?.addEventListener("click", () => applyTheme(currentThemeIdx + 1));

  // ── i18n ─────────────────────────────────────────────────────────────────
  function t(key) {
    return (I18N[currentLang] && I18N[currentLang][key]) || I18N.en[key] || key;
  }

  function applyLang(lang) {
    if (!I18N[lang]) lang = "en";
    currentLang = lang;
    localStorage.setItem("saathi_lang", lang);
    document.documentElement.setAttribute("lang", lang);

    langPills.forEach((pill) => {
      pill.classList.toggle("is-active", pill.dataset.lang === lang);
    });

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key) el.textContent = t(key);
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      if (key) el.setAttribute("placeholder", t(key));
    });

    if (soundLabel) soundLabel.textContent = soundEnabled ? t("sound_on") : t("sound_off");
    if (micLabel) micLabel.textContent = isListening ? t("listening") : t("speak");
  }
  applyLang(currentLang);

  langPills.forEach((pill) => {
    pill.addEventListener("click", () => applyLang(pill.dataset.lang));
  });

  // ── Phase 1: Scroll-Linked Parallax & Reading Progress Bar ───────────────
  const prefersReducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let scrollTicking = false;
  window.addEventListener(
    "scroll",
    () => {
      if (scrollTicking) return;
      scrollTicking = true;
      window.requestAnimationFrame(() => {
        const y = Math.min(window.scrollY || 0, 1400);
        if (ambientWaves && !prefersReducedMotion) {
          const tilt = (y * 0.0025).toFixed(2);
          const scale = (1 + y * 0.00004).toFixed(4);
          ambientWaves.style.transform = `perspective(1200px) translate3d(0, ${-(y * 0.08).toFixed(1)}px, 0) rotateX(${tilt}deg) scale(${scale})`;
        }
        if (readingProgress) {
          const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
          const pct = Math.min(100, Math.max(0, ((window.scrollY || 0) / max) * 100));
          readingProgress.style.width = `${pct.toFixed(1)}%`;
        }
        scrollTicking = false;
      });
    },
    { passive: true }
  );

  // Subtle 3D tilt on the closed Constitution book cover before opening
  if (bookStage && book3d && !prefersReducedMotion) {
    bookStage.addEventListener("mousemove", (e) => {
      if (bookIsOpen || introBusy) return;
      const rect = bookStage.getBoundingClientRect();
      const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
      const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
      book3d.style.transform = `rotateY(${(-10 + nx * 8).toFixed(1)}deg) rotateX(${(4 - ny * 6).toFixed(1)}deg) translateY(-4px)`;
    });
    bookStage.addEventListener("mouseleave", () => {
      if (!bookIsOpen && !introBusy) {
        book3d.style.transform = "";
      }
    });
  }

  // ── Phase 2: Web Audio Parchment Rustle (Optional, muted by default) ─────
  function playPageRustle() {
    if (!soundEnabled) return;
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const bufferSize = Math.floor(ctx.sampleRate * 0.38);
      const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < bufferSize; i++) {
        const env = Math.sin((i / bufferSize) * Math.PI);
        data[i] = (Math.random() * 2 - 1) * env * 0.12;
      }
      const noise = ctx.createBufferSource();
      noise.buffer = buffer;
      const filter = ctx.createBiquadFilter();
      filter.type = "bandpass";
      filter.frequency.setValueAtTime(1100, ctx.currentTime);
      filter.frequency.exponentialRampToValueAtTime(2400, ctx.currentTime + 0.36);
      filter.Q.value = 1.4;
      noise.connect(filter);
      filter.connect(ctx.destination);
      noise.start();
    } catch {
      // AudioContext blocked or unavailable — fail silently
    }
  }

  soundToggle?.addEventListener("click", (e) => {
    e.stopPropagation();
    soundEnabled = !soundEnabled;
    soundToggle.setAttribute("aria-pressed", String(soundEnabled));
    soundLabel.textContent = soundEnabled ? t("sound_on") : t("sound_off");
    soundWavePath?.setAttribute("opacity", soundEnabled ? "1" : "0.35");
  });

  // ── Phase 2: 3D Book Intro Transition ────────────────────────────────────
  let bookIsOpen = false;
  let introBusy = false;

  function openBookIntro() {
    if (bookIsOpen || introBusy || !bookIntro) return;
    introBusy = true;
    playPageRustle();
    bookIntro.classList.add("is-opening");

    window.setTimeout(() => {
      bookIntro.classList.add("is-hidden");
      bookIsOpen = true;
      introBusy = false;
      queryInput?.focus({ preventScroll: true });
    }, 1550);
  }

  function skipIntroImmediately() {
    if (!bookIntro) return;
    bookIntro.classList.add("is-hidden");
    bookIntro.classList.remove("is-opening");
    bookIsOpen = true;
    introBusy = false;
    queryInput?.focus({ preventScroll: true });
  }

  function reopenBookIntro() {
    if (!bookIntro) return;
    bookIsOpen = false;
    introBusy = false;
    bookIntro.classList.remove("is-opening", "is-hidden");
    bookStage?.focus({ preventScroll: true });
  }

  bookStage?.addEventListener("click", openBookIntro);
  introCue?.addEventListener("click", openBookIntro);
  bookStage?.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      openBookIntro();
    }
  });
  introCue?.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      openBookIntro();
    }
  });
  skipIntroBtn?.addEventListener("click", skipIntroImmediately);
  reopenBookBtn?.addEventListener("click", reopenBookIntro);

  window.addEventListener(
    "wheel",
    (e) => {
      if (!bookIsOpen && !introBusy && e.deltaY > 18) {
        openBookIntro();
      }
    },
    { passive: true }
  );

  // ── Input & Character Counter ────────────────────────────────────────────
  function updateCharCount() {
    if (!charCount || !queryInput) return;
    charCount.textContent = `${queryInput.value.length} / 1000`;
  }

  function showError(msg) {
    if (!inlineError) return;
    inlineError.textContent = msg;
    inlineError.hidden = false;
  }

  function clearError() {
    if (!inlineError) return;
    inlineError.textContent = "";
    inlineError.hidden = true;
  }

  queryInput?.addEventListener("input", () => {
    updateCharCount();
    clearError();
  });

  queryInput?.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      chatForm?.requestSubmit();
    }
  });

  // ── Voice Input (Web Speech API) ─────────────────────────────────────────
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  function stopListening() {
    if (recognition) {
      try {
        recognition.stop();
      } catch {
        // ignore
      }
    }
    isListening = false;
    micBtn?.classList.remove("is-listening");
    micBtn?.setAttribute("aria-pressed", "false");
    if (micLabel) micLabel.textContent = t("speak");
  }

  micBtn?.addEventListener("click", () => {
    clearError();
    if (!SpeechRecognition) {
      showError(t("speech_unsupported"));
      return;
    }
    if (isListening) {
      stopListening();
      return;
    }
    recognition = new SpeechRecognition();
    recognition.lang = SPEECH_LOCALES[currentLang] || "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      isListening = true;
      micBtn.classList.add("is-listening");
      micBtn.setAttribute("aria-pressed", "true");
      if (micLabel) micLabel.textContent = t("listening");
    };

    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript || "";
      if (transcript && queryInput) {
        queryInput.value = (queryInput.value ? `${queryInput.value} ${transcript}` : transcript).slice(0, 1000);
        queryInput.dispatchEvent(new Event("input", { bubbles: true }));
      }
    };

    recognition.onerror = (event) => {
      showError(`Voice error: ${event.error || "unavailable"}`);
      stopListening();
    };

    recognition.onend = () => stopListening();

    try {
      recognition.start();
    } catch {
      stopListening();
    }
  });

  // ── TTS Helper (Native SpeechSynthesis + Backend gTTS Fallback) ──────────
  let activeAudio = null;
  let activeAudioUrl = null;
  let activeSpeakingCard = null;

  function setSpeakingUI(btn, card, isOn) {
    if (card) card.classList.toggle("is-speaking", isOn);
    if (!btn) return;
    if (isOn) {
      btn.innerHTML = `<span class="eq-wave" aria-hidden="true"><i></i><i></i><i></i></span><span>${t("stop")}</span>`;
    } else {
      btn.textContent = t("listen");
    }
  }

  function findNativeVoice(locale) {
    if (!("speechSynthesis" in window)) return null;
    const voices = window.speechSynthesis.getVoices() || [];
    const target = (locale || "en-IN").toLowerCase();
    const base = target.split("-")[0];
    return (
      voices.find((v) => (v.lang || "").toLowerCase() === target) ||
      voices.find((v) => (v.lang || "").toLowerCase().startsWith(base)) ||
      null
    );
  }

  function stopSpeech() {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    if (activeAudio) {
      try {
        activeAudio.pause();
        activeAudio.src = "";
      } catch {
        // ignore
      }
      activeAudio = null;
    }
    if (activeAudioUrl) {
      URL.revokeObjectURL(activeAudioUrl);
      activeAudioUrl = null;
    }
    if (activeSpeakingCard) {
      activeSpeakingCard.classList.remove("is-speaking");
      activeSpeakingCard = null;
    }
    if (activeSpeech) {
      activeSpeech.disabled = false;
      setSpeakingUI(activeSpeech, null, false);
      activeSpeech = null;
    }
  }

  async function toggleSpeech(text, btn) {
    if (activeSpeech === btn) {
      stopSpeech();
      return;
    }
    stopSpeech();

    const locale = SPEECH_LOCALES[currentLang] || "en-IN";
    const nativeVoice = findNativeVoice(locale);
    const parentCard = btn?.closest?.(".folio-card") || null;

    // Use native browser voice if available for this exact language
    if (nativeVoice) {
      const utter = new SpeechSynthesisUtterance(text);
      utter.voice = nativeVoice;
      utter.lang = nativeVoice.lang || locale;
      utter.onend = () => stopSpeech();
      utter.onerror = () => stopSpeech();
      activeSpeech = btn;
      activeSpeakingCard = parentCard;
      setSpeakingUI(btn, parentCard, true);
      window.speechSynthesis.speak(utter);
      return;
    }

    // Fallback to backend gTTS endpoint (MP3 streamed in memory)
    activeSpeech = btn;
    activeSpeakingCard = parentCard;
    btn.disabled = true;
    btn.textContent = "…";
    try {
      const resp = await fetch("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: (text || "").slice(0, 1500),
          lang: currentLang,
        }),
      });
      if (!resp.ok) {
        throw new Error(`TTS error (${resp.status})`);
      }
      const blob = await resp.blob();
      // Bail if user stopped/switched while fetching
      if (activeSpeech !== btn) return;

      activeAudioUrl = URL.createObjectURL(blob);
      activeAudio = new Audio(activeAudioUrl);
      activeAudio.onended = () => stopSpeech();
      activeAudio.onerror = () => stopSpeech();
      btn.disabled = false;
      setSpeakingUI(btn, parentCard, true);
      await activeAudio.play();
    } catch (err) {
      showError(err.message || "Audio playback unavailable.");
      stopSpeech();
    }
  }

  // ── Render Pipeline Stages + Interactive Trace Inspector ──────────────────
  function renderPipeline(steps) {
    if (!pipelineSection || !pipelineGrid) return;
    if (!Array.isArray(steps) || steps.length === 0) {
      pipelineSection.hidden = true;
      return;
    }
    pipelineSection.hidden = false;
    pipelineGrid.innerHTML = "";
    if (pipelineInspector) pipelineInspector.hidden = true;

    steps.forEach((step, idx) => {
      const card = document.createElement("div");
      const statusClass =
        step.status === "done"
          ? "is-done"
          : step.status === "stopped"
          ? "is-stopped"
          : step.status === "running"
          ? "is-running"
          : "";
      card.className = `stage-card ${statusClass}`;
      card.setAttribute("role", "button");
      card.setAttribute("tabindex", "0");

      const dot = document.createElement("div");
      dot.className = "stage-dot";
      const name = document.createElement("div");
      name.className = "stage-name";
      name.textContent = step.name || "";
      const summary = document.createElement("div");
      summary.className = "stage-summary";
      summary.textContent = step.summary || "";

      const toggleInspector = () => {
        if (!pipelineInspector) return;
        const alreadySelected = card.classList.contains("is-selected");
        pipelineGrid.querySelectorAll(".stage-card").forEach((c) => c.classList.remove("is-selected"));
        if (alreadySelected) {
          pipelineInspector.hidden = true;
          return;
        }
        card.classList.add("is-selected");
        const idsText = lastVerifiedIds.length ? lastVerifiedIds.join(", ") : "—";
        const latText = lastLatencyMs != null ? `${lastLatencyMs} ms` : "—";
        pipelineInspector.innerHTML = `
          <span><strong>${step.name || "Step"}:</strong> ${step.status || "done"}</span>
          <span><strong>Detail:</strong> ${step.summary || "Completed."}</span>
          <span><strong>Lang:</strong> ${currentLang.toUpperCase()}</span>
          <span><strong>Verified:</strong> ${idsText}</span>
          <span><strong>Latency:</strong> ${latText}</span>
        `;
        pipelineInspector.hidden = false;
      };

      card.addEventListener("click", toggleInspector);
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          toggleInspector();
        }
      });

      card.append(dot, name, summary);
      pipelineGrid.appendChild(card);

      window.setTimeout(() => card.classList.add("is-visible"), idx * 75);
    });
  }

  function buildFollowUpPrompts(articleNo) {
    const a = String(articleNo || "21");
    const other = a === "14" ? "21" : "14";
    const map = {
      en: [
        `What are the exceptions to Article ${a}?`,
        `How does Article ${a} connect to Article ${other}?`,
        `Give a real-life example of Article ${a}`,
      ],
      hi: [
        `अनुच्छेद ${a} के अपवाद क्या हैं?`,
        `अनुच्छेद ${a} अनुच्छेद ${other} से कैसे जुड़ा है?`,
        `अनुच्छेद ${a} का वास्तविक उदाहरण दें`,
      ],
      kn: [
        `ವಿಧಿ ${a} ರ ವಿನಾಯಿತಿಗಳು ಯಾವುವು?`,
        `ವಿಧಿ ${a} ವಿಧಿ ${other} ಕ್ಕೆ ಹೇಗೆ ಸಂಬಂಧಿಸಿದೆ?`,
        `ವಿಧಿ ${a} ರ ನಿಜ ಜೀವನದ ಉದಾಹರಣೆ ನೀಡಿ`,
      ],
      ta: [
        `பிரிவு ${a} இன் விதிவிலக்குகள் யாவை?`,
        `பிரிவு ${a} பிரிவு ${other} உடன் எவ்வாறு இணைகிறது?`,
        `பிரிவு ${a} இன் நடைமுறை உதாரணம் தருக`,
      ],
      te: [
        `అధికరణ ${a} కు మినహాయింపులు ఏమిటి?`,
        `అధికరణ ${a} అధికరణ ${other} తో ఎలా సంబంధం కలిగి ఉంది?`,
        `అధికరణ ${a} కు నిజ జీవిత ఉదాహరణ ఇవ్వండి`,
      ],
    };
    return map[currentLang] || map.en;
  }

  // ── Render 3D Answer Folio Cards ─────────────────────────────────────────
  function renderResults(data) {
    if (!resultsSection || !statusBanner || !folioList || !disclaimerNote) return;
    stopSpeech();
    resultsSection.hidden = false;
    statusBanner.innerHTML = "";
    folioList.innerHTML = "";

    if (data.summary || data.message || data.part_iii_note) {
      const banner = document.createElement("div");
      banner.className = "status-banner";
      if (data.summary) {
        const row = document.createElement("div");
        row.className = "summary-action-row";
        const label = document.createElement("div");
        label.className = "folio-explanation-label";
        label.textContent = t("explanation_label");

        const copySumBtn = document.createElement("button");
        copySumBtn.type = "button";
        copySumBtn.className = "folio-btn";
        copySumBtn.textContent = t("copy_full_summary");
        copySumBtn.addEventListener("click", async () => {
          const topArt = (data.articles || [])[0];
          const cite = topArt ? `Article ${topArt.article_no}: ${topArt.title || ""}\n` : "";
          const formatted = `${cite}\n${data.summary}\n\n— Samvidhan Saathi (Constitution of India, Public Domain)`;
          try {
            await navigator.clipboard.writeText(formatted);
            copySumBtn.textContent = t("copied");
            window.setTimeout(() => (copySumBtn.textContent = t("copy_full_summary")), 1800);
          } catch {
            // ignore
          }
        });

        const listenSumBtn = document.createElement("button");
        listenSumBtn.type = "button";
        listenSumBtn.className = "folio-btn";
        listenSumBtn.textContent = t("listen");
        listenSumBtn.addEventListener("click", () => toggleSpeech(data.summary, listenSumBtn));

        const sumActions = document.createElement("div");
        sumActions.className = "folio-actions";
        sumActions.append(copySumBtn, listenSumBtn);

        row.append(label, sumActions);
        const sumP = document.createElement("p");
        sumP.className = "folio-explanation";
        sumP.textContent = data.summary;
        banner.append(row, sumP);
      } else if (data.message) {
        const strong = document.createElement("strong");
        strong.textContent = data.message;
        banner.appendChild(strong);
      }
      if (data.part_iii_note) {
        const p = document.createElement("p");
        p.textContent = t("part_iii_note");
        banner.appendChild(p);
      }

      // Proactive Follow-Up Agent Chips ("Ask Next")
      const topArticleNo = (data.articles || [])[0]?.article_no;
      if (topArticleNo) {
        const fuBar = document.createElement("div");
        fuBar.className = "followup-bar";
        const fuLabel = document.createElement("div");
        fuLabel.className = "followup-label";
        fuLabel.textContent = t("ask_next");
        const fuChips = document.createElement("div");
        fuChips.className = "followup-chips";
        buildFollowUpPrompts(topArticleNo).forEach((prompt) => {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "chip-btn";
          btn.textContent = prompt;
          btn.addEventListener("click", () => {
            if (queryInput) {
              queryInput.value = prompt;
              updateCharCount();
            }
            submitQuery(prompt);
          });
          fuChips.appendChild(btn);
        });
        fuBar.append(fuLabel, fuChips);
        banner.appendChild(fuBar);
      }

      statusBanner.appendChild(banner);
    }

    const articles = Array.isArray(data.articles) ? data.articles : [];
    if (articles.length > 0) {
      const badges = document.createElement("div");
      badges.className = "agentic-badges";

      const depthWrap = document.createElement("div");
      depthWrap.className = "depth-switcher";
      depthWrap.setAttribute("role", "group");
      depthWrap.setAttribute("aria-label", "Adaptive Conversational Depth");
      [
        { id: "layman", label: "Layman" },
        { id: "student", label: "Student" },
        { id: "legal", label: "Legal" },
      ].forEach((mode) => {
        const pill = document.createElement("button");
        pill.type = "button";
        pill.className = `depth-pill ${currentDepth === mode.id ? "is-active" : ""}`;
        pill.textContent = mode.label;
        pill.addEventListener("click", () => {
          if (currentDepth === mode.id) return;
          currentDepth = mode.id;
          localStorage.setItem(DEPTH_KEY, currentDepth);
          depthWrap.querySelectorAll(".depth-pill").forEach((p) => p.classList.remove("is-active"));
          pill.classList.add("is-active");
          if (lastQuery) submitQuery(lastQuery);
        });
        depthWrap.appendChild(pill);
      });

      const pathfind = document.createElement("span");
      pathfind.className = "agentic-badge";
      pathfind.innerHTML = `<span class="agentic-badge-dot" aria-hidden="true"></span>`;
      pathfind.append(document.createTextNode(t("badge_pathfinding")));

      badges.append(depthWrap, pathfind);
      folioList.appendChild(badges);
    }

    articles.forEach((art, idx) => {
      const card = document.createElement("article");
      card.className = "folio-card";
      card.style.animationDelay = `${idx * 90}ms`;

      const head = document.createElement("div");
      head.className = "folio-head";

      const meta = document.createElement("div");
      const badge = document.createElement("span");
      badge.className = "folio-badge";
      badge.textContent = `Article ${art.article_no || ""}`;
      const title = document.createElement("h4");
      title.className = "folio-title";
      title.textContent = art.title || `Article ${art.article_no || ""}`;
      const part = document.createElement("div");
      part.className = "folio-part";
      part.textContent = art.part || "";
      meta.append(badge, title, part);

      const actions = document.createElement("div");
      actions.className = "folio-actions";

      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "folio-btn";
      copyBtn.textContent = t("copy_quote");
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(
            `Article ${art.article_no}: ${art.quote || ""}`
          );
          copyBtn.textContent = t("copied");
          window.setTimeout(() => (copyBtn.textContent = t("copy_quote")), 1800);
        } catch {
          // ignore
        }
      });

      const listenBtn = document.createElement("button");
      listenBtn.type = "button";
      listenBtn.className = "folio-btn";
      listenBtn.textContent = t("listen");
      const speakText = `${art.title || ""}. ${art.explanation || art.quote || ""}`;
      listenBtn.addEventListener("click", () => toggleSpeech(speakText, listenBtn));

      const BOOKMARKS_KEY = "samvidhan_bookmarks_v1";
      const loadBookmarks = () => {
        try {
          return JSON.parse(localStorage.getItem(BOOKMARKS_KEY) || "[]");
        } catch {
          return [];
        }
      };
      const bmBtn = document.createElement("button");
      bmBtn.type = "button";
      const isSaved = loadBookmarks().some((b) => String(b.article_no) === String(art.article_no));
      bmBtn.className = `folio-btn ${isSaved ? "is-bookmarked" : ""}`;
      bmBtn.textContent = isSaved ? t("bookmarked") : t("bookmark");
      bmBtn.addEventListener("click", () => {
        const list = loadBookmarks();
        const exists = list.some((b) => String(b.article_no) === String(art.article_no));
        const next = exists
          ? list.filter((b) => String(b.article_no) !== String(art.article_no))
          : [{ article_no: art.article_no, title: art.title || "", saved_at: Date.now() }, ...list].slice(0, 30);
        try {
          localStorage.setItem(BOOKMARKS_KEY, JSON.stringify(next));
        } catch {
          // ignore
        }
        bmBtn.classList.toggle("is-bookmarked", !exists);
        bmBtn.textContent = !exists ? t("bookmarked") : t("bookmark");
      });

      const dlBtn = document.createElement("button");
      dlBtn.type = "button";
      dlBtn.className = "folio-btn";
      dlBtn.textContent = t("download_card");
      dlBtn.addEventListener("click", () => {
        const content = `Article ${art.article_no || ""}: ${art.title || ""}\n${art.part || ""}\n\n${art.explanation || data.summary || ""}\n\n--- Verbatim Text ---\n${art.quote || ""}\n\nSource: Constitution of India (Public Domain) via Samvidhan Saathi`;
        const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `Article_${art.article_no || "saathi"}.txt`;
        a.click();
        URL.revokeObjectURL(url);
      });

      actions.append(copyBtn, listenBtn, bmBtn, dlBtn);
      head.append(meta, actions);

      card.append(head);

      // Show warm, simple native-script summary FIRST (skip duplicate if identical to top summary)
      const normExpl = (art.explanation || "").trim();
      const normTop = (data.summary || "").trim();
      const isDuplicateTop = idx === 0 && normExpl && normTop && normTop.startsWith(normExpl);
      if (normExpl && !isDuplicateTop) {
        const expLabel = document.createElement("div");
        expLabel.className = "folio-explanation-label";
        expLabel.textContent = t("explanation_label");
        const expText = document.createElement("p");
        expText.className = "folio-explanation";
        expText.textContent = art.explanation;
        card.append(expLabel, expText);
      }

      if (art.real_life_example) {
        const exLabel = document.createElement("div");
        exLabel.className = "folio-explanation-label";
        exLabel.style.marginTop = "12px";
        exLabel.textContent = t("example_label");
        const exText = document.createElement("p");
        exText.className = "folio-explanation";
        exText.textContent = art.real_life_example;
        card.append(exLabel, exText);
      }

      // Tuck dense legal text inside a collapsible "Deep Dive" tab
      const deepDiveBtn = document.createElement("button");
      deepDiveBtn.type = "button";
      deepDiveBtn.className = "deep-dive-toggle";
      deepDiveBtn.setAttribute("aria-expanded", art.explanation ? "false" : "true");
      deepDiveBtn.innerHTML = `<span>${t("deep_dive")}</span><span class="chevron" aria-hidden="true">▾</span>`;

      const deepDivePanel = document.createElement("div");
      deepDivePanel.className = "deep-dive-panel";
      deepDivePanel.hidden = Boolean(art.explanation);

      const quote = document.createElement("blockquote");
      quote.className = "folio-quote";
      quote.textContent = art.quote || "";
      deepDivePanel.appendChild(quote);

      deepDiveBtn.addEventListener("click", () => {
        const willOpen = deepDivePanel.hidden;
        deepDivePanel.hidden = !willOpen;
        deepDiveBtn.setAttribute("aria-expanded", String(willOpen));
      });

      card.append(deepDiveBtn, deepDivePanel);

      folioList.appendChild(card);
    });

    if (data.disclaimer) {
      disclaimerNote.textContent = t("footer_text");
      disclaimerNote.hidden = false;
    } else {
      disclaimerNote.hidden = true;
    }
  }

  // ── Submit Query to /chat ────────────────────────────────────────────────
  async function submitQuery(rawQuery) {
    const query = (rawQuery || "").trim();
    if (!query) {
      showError(t("empty_error"));
      return;
    }
    clearError();
    lastQuery = query;
    if (!bookIsOpen) skipIntroImmediately();

    askCard?.classList.add("is-thinking");
    if (submitBtn) submitBtn.disabled = true;

    const defaultStages = [
      { name: "Guard", status: "running", summary: "Checking safety…" },
      { name: "Understand", status: "skipped", summary: "Waiting…" },
      { name: "Clarify", status: "skipped", summary: "Waiting…" },
      { name: "Retrieve", status: "skipped", summary: "Waiting…" },
      { name: "Verify", status: "skipped", summary: "Waiting…" },
      { name: "Explain", status: "skipped", summary: "Waiting…" },
    ];
    renderPipeline(defaultStages);
    if (thinkingTimer) clearInterval(thinkingTimer);
    let activeStepIdx = 0;
    thinkingTimer = window.setInterval(() => {
      const cards = pipelineGrid?.querySelectorAll(".stage-card") || [];
      cards.forEach((c, i) => c.classList.toggle("is-thinking-active", i === activeStepIdx));
      if (cards.length) activeStepIdx = (activeStepIdx + 1) % cards.length;
    }, 650);
    const reqStart = performance.now();

    try {
      const resp = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          session_id: sessionId,
          pending_clarification: pendingClarification,
          lang: currentLang,
          history: sessionHistory.slice(-3),
          depth_mode: currentDepth,
        }),
      });

      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.detail || `Server error (${resp.status})`);
      }

      const data = await resp.json();
      lastLatencyMs = Math.round(performance.now() - reqStart);
      lastVerifiedIds = (data.articles || []).map((a) => a.article_no).filter(Boolean);
      pendingClarification = data.type === "clarify" ? query : null;
      sessionHistory.push({
        question: query,
        summary: (data.summary || data.message || "").slice(0, 220),
        primary_articles: lastVerifiedIds.slice(0, 2),
      });
      if (sessionHistory.length > 3) sessionHistory = sessionHistory.slice(-3);

      const saved = loadHistory();
      saved.unshift({
        id: `h_${Date.now()}`,
        question: query,
        lang: currentLang,
        timestamp: new Date().toISOString(),
        response: data,
      });
      saveHistory(saved);
      renderHistory();
      if (thinkingTimer) {
        clearInterval(thinkingTimer);
        thinkingTimer = null;
      }
      renderPipeline(data.steps || []);
      renderResults(data);
      resultsSection?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (err) {
      const msg = (err && err.message) || "";
      const friendly = /failed to fetch|networkerror|load failed/i.test(msg)
        ? "Network error or server waking up — please check your connection and try again."
        : msg || "Unable to reach Samvidhan Saathi. Please try again.";
      showError(friendly);
      if (pipelineSection) pipelineSection.hidden = true;
    } finally {
      if (thinkingTimer) {
        clearInterval(thinkingTimer);
        thinkingTimer = null;
      }
      askCard?.classList.remove("is-thinking");
      if (submitBtn) submitBtn.disabled = false;
    }
  }

  chatForm?.addEventListener("submit", (e) => {
    e.preventDefault();
    submitQuery(queryInput?.value);
  });

  scenarioChipBtn?.addEventListener("click", () => {
    if (!queryInput) return;
    queryInput.value = t("scenario_prefix");
    updateCharCount();
    queryInput.focus();
  });

  // Starter Chips & Featured Article Cards
  document.querySelectorAll("[data-prompt]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const prompt = btn.getAttribute("data-prompt") || "";
      if (queryInput) {
        queryInput.value = prompt;
        updateCharCount();
      }
      if (btn.classList.contains("explore-card")) {
        (pipelineSection || askCard)?.scrollIntoView({ behavior: "smooth", block: "start" });
      }
      submitQuery(prompt);
    });
  });

  // ── IntersectionObserver for Featured Article Cards ──────────────────────
  const exploreCards = document.querySelectorAll(".explore-card");
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.14 }
    );
    exploreCards.forEach((card, i) => {
      card.style.transitionDelay = `${i * 80}ms`;
      observer.observe(card);
    });
  } else {
    exploreCards.forEach((card) => card.classList.add("is-visible"));
  }
  // ── Delicate 3D Hover Tilt on Explore Key Articles Cards ─────────────────
  if (!prefersReducedMotion) {
    exploreCards.forEach((card) => {
      card.addEventListener("mousemove", (e) => {
        const rect = card.getBoundingClientRect();
        const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
        const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
        card.style.transform = `perspective(900px) rotateY(${(nx * 2.5).toFixed(2)}deg) rotateX(${(-ny * 2.5).toFixed(2)}deg) translateY(-3px)`;
      });
      card.addEventListener("mouseleave", () => {
        card.style.transform = "";
      });
    });
  }
})();
