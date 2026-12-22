import os
from flask import Blueprint, request, jsonify
from deep_translator import GoogleTranslator
import wikipedia

# Set up Wikipedia
wikipedia.set_lang("en")

global HAS_GENAI
try:
    import google.generativeai as genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

kisan_bot_bp = Blueprint('kisan_bot', __name__)

# --- COMPREHENSIVE AGRICULTURAL KNOWLEDGE ENGINE ---
KNOWLEDGE_BASE = {
    # 1. Seasonal & Weather-based Farming
    "rain": {
        "keywords": ["rain", "rainy", "monsoon", "barsat", "baarish", "varsa", "ranining", "kharif"],
        "response": (
            "🌧️ **Best Crops for Rainy / Monsoon Season (Kharif Crops):**\n\n"
            "1. **Paddy (Rice):** Thrives in standing water & heavy rainfall.\n"
            "2. **Cotton:** Excellent for well-drained black/loamy soils.\n"
            "3. **Soybean & Groundnut:** High-demand oilseeds with great market value.\n"
            "4. **Maize (Corn) & Bajra:** Hardy, drought-tolerant cereal crops.\n"
            "5. **Rainy Season Vegetables:** Okra (Bhindi), Ridge Gourd, Sponge Gourd, Brinjal, and Green Chillies.\n\n"
            "💡 **Expert Tips:** Ensure proper field drainage to prevent waterlogging & root rot. Spray Neem Oil (5ml/L) to prevent fungal outbreaks during high humidity!"
        )
    },
    "winter": {
        "keywords": ["winter", "rabi", "sardi", "thand", "winter crop", "chilly weather"],
        "response": (
            "❄️ **Best Crops for Winter Season (Rabi Crops):**\n\n"
            "1. **Wheat:** Sown in Nov-Dec, requires 4-6 timely irrigations.\n"
            "2. **Mustard (Sarson):** Low water requirement, high oil yield.\n"
            "3. **Chickpea (Chana) & Peas:** Soil-enriching legume crops.\n"
            "4. **Potato & Onion:** High commercial return in cool weather.\n"
            "5. **Winter Veggies:** Cauliflower, Cabbage, Carrot, Radish, and Spinach."
        )
    },
    "summer": {
        "keywords": ["summer", "zaid", "garmi", "dhoop", "hot season"],
        "response": (
            "☀️ **Best Crops for Summer Season (Zaid Crops):**\n\n"
            "1. **Watermelon & Muskmelon:** High market demand in hot months.\n"
            "2. **Cucumber & Ridge Gourd:** Fast 60-day crop cycle.\n"
            "3. **Moong Dal & Cowpea:** Short-duration pulse crops that restore nitrogen.\n"
            "4. **Green Fodder (Maize/Jowar):** Essential for livestock."
        )
    },

    # 2. Crops Knowledge Base
    "tomato": {
        "keywords": ["tomato", "tamatar", "tameto"],
        "response": (
            "🍅 **Tomato Cultivation & Care:**\n"
            "• **Soil & Climate:** Well-drained loamy soil (pH 6.0-7.0), needs 6-8 hours sunlight.\n"
            "• **Fertilizer:** NPK 19:19:19 at planting; boost Potassium (13:0:45) during fruiting.\n"
            "• **Pest & Disease Control:** Watch out for Leaf Curl Virus and Early Blight. Spray Neem oil or Mancozeb (2g/L) if leaf spots appear."
        )
    },
    "potato": {
        "keywords": ["potato", "aalu", "bataka", "batata"],
        "response": (
            "🥔 **Potato Cultivation & Care:**\n"
            "• **Planting:** Plant seed tubers 4 inches deep in loose, well-aerated soil.\n"
            "• **Earthing Up:** Hill soil around plants 30 days after planting to prevent greening of tubers.\n"
            "• **Disease Alert:** Early & Late Blight are common in humid weather. Spray Copper Oxychloride (3g/L) at first sign."
        )
    },
    "wheat": {
        "keywords": ["wheat", "gehu", "ghau"],
        "response": (
            "🌾 **Wheat Cultivation & Care:**\n"
            "• **Sowing:** Sow in Nov-Dec at 100 kg/ha seed rate.\n"
            "• **Critical Irrigation:** Crown Root Initiation (21 days) and Flowering stage are most vital.\n"
            "• **Nutrition:** Apply DAP at sowing, followed by split doses of Urea."
        )
    },
    "rice": {
        "keywords": ["rice", "paddy", "dhan", "chawal", "bhat"],
        "response": (
            "🌾 **Rice / Paddy Cultivation & Care:**\n"
            "• **Water Management:** Maintain 3-5 cm standing water in initial growth stages.\n"
            "• **Pest Alert:** Stem Borer & Brown Plant Hopper. Install light traps and avoid excess Nitrogen.\n"
            "• **Nutrients:** Apply Zinc Sulphate (25kg/ha) to prevent Khaira disease."
        )
    },
    "cotton": {
        "keywords": ["cotton", "Kapas", "kapas", "ru"],
        "response": (
            "☁️ **Cotton Cultivation & Care:**\n"
            "• **Soil:** Deep black cotton soil with good water retention.\n"
            "• **Pest Management:** Protect against Pink Bollworm and Whiteflies. Use Yellow Sticky Traps & Pheromone traps."
        )
    },
    "onion": {
        "keywords": ["onion", "pyaz", "kanda", "dungri"],
        "response": (
            "🧅 **Onion Cultivation & Care:**\n"
            "• **Spacing:** Plant seedlings 15x10 cm apart in raised beds.\n"
            "• **Nutrition:** Needs Sulfur and Potash for good bulb size. Avoid late Nitrogen."
        )
    },
    "chili": {
        "keywords": ["chili", "chilli", "mirchi", "marchu"],
        "response": (
            "🌶️ **Chilli Cultivation & Care:**\n"
            "• **Pest Management:** Thrips cause leaf curling. Spray Imidacloprid or Neem Oil.\n"
            "• **Harvest:** Pick green chillies every 10-12 days to encourage continuous flowering."
        )
    },
    "sugarcane": {
        "keywords": ["sugarcane", "ganna", "sherdi"],
        "response": (
            "🎋 **Sugarcane Cultivation & Care:**\n"
            "• **Irrigation:** Requires frequent irrigation during formative phase.\n"
            "• **Pests:** Shoot borer and Pyrilla. Use Trichogramma egg parasitoids."
        )
    },

    # 3. Farming Practices & General Agriculture
    "fertilizer": {
        "keywords": ["fertilizer", "urea", "dap", "npk", "khad", "khaad", "potash", "zinc", "manure"],
        "response": (
            "🧪 **Balanced Fertilizer Application Guide:**\n\n"
            "1. **Base Dose (Sowing Time):** Full DAP + Potash + Single Super Phosphate for root establishment.\n"
            "2. **Top Dressing (Growth Stage):** Apply Nitrogen (Urea) in 2-3 split doses after weeding.\n"
            "3. **Foliar Spray:** Spray NPK 19:19:19 (5g/L) during active growth for rapid nutrient absorption.\n"
            "4. **Micronutrients:** Apply Zinc Sulphate & Iron if young leaves show yellowing."
        )
    },
    "pest": {
        "keywords": ["pest", "insect", "disease", "keeda", "kida", "fungus", "rot", "spray", "pesticide", "kirosen"],
        "response": (
            "🐛 **Pest & Disease Management Guide:**\n\n"
            "1. **Organic First Line:** Spray Pure Neem Oil (5ml + 1ml liquid soap per Liter water).\n"
            "2. **Fungal Leaf Spots:** Spray Mancozeb 75% WP (2.5g/L) or Copper Oxychloride (3g/L).\n"
            "3. **Sucking Pests (Aphids/Thrips/Whitefly):** Use Yellow Sticky Traps or Spray Acetamiprid.\n"
            "📸 **Pro Tip:** Take a leaf photo and use our **AI Crop Scanner** tab for instant, automated disease identification!"
        )
    },
    "organic": {
        "keywords": ["organic", "jaivik", "jaevik", "jeevamrut", "compost", "vermicompost", "natural"],
        "response": (
            "🌿 **Organic Farming (Jaivik Kheti) Guide:**\n\n"
            "1. **Jeevamrut:** Mix 10kg Cow Dung + 10L Cow Urine + 2kg Jaggery + 2kg Gram Flour in 200L water. Ferment for 7 days and apply to roots.\n"
            "2. **Soil Health:** Apply Vermicompost (2-3 tons/acre) before sowing.\n"
            "3. **Pest Barrier:** Intercrop with Marigold flowers to attract beneficial predator insects."
        )
    },
    "soil": {
        "keywords": ["soil", "mitti", "jameen", "land", "ph", "testing", "land preparation"],
        "response": (
            "🌱 **Soil Health & Land Preparation:**\n\n"
            "1. **Soil Testing:** Test soil pH every 2 years (Ideal range: 6.0 - 7.5).\n"
            "2. **Organic Matter:** Add well-decomposed FYM (Farmyard Manure) 3 weeks prior to planting.\n"
            "3. **Green Manuring:** Sow Sunhemp/Dhaincha and plow into soil after 45 days to increase organic Nitrogen."
        )
    },
    "irrigation": {
        "keywords": ["water", "irrigation", "drip", "sprinkler", "sinchai", "paani"],
        "response": (
            "💧 **Smart Irrigation Practices:**\n\n"
            "1. **Drip Irrigation:** Saves up to 60% water, delivers nutrients directly to root zones.\n"
            "2. **Watering Schedule:** Water early morning or late evening to minimize evaporation loss.\n"
            "3. **Critical Stages:** Never let soil dry out during flowering and fruit/grain filling stages."
        )
    },
    "greeting": {
        "keywords": ["hello", "hi", "namaste", "kem cho", "kaise ho", "pranam", "hey", "good morning", "good evening", "kisan"],
        "response": (
            "🙏 **Namaste! I am Kisan AI, your 24/7 Smart Agriculture Assistant.**\n\n"
            "I can help you with:\n"
            "🌱 Choosing the best seasonal crops (Monsoon, Winter, Summer)\n"
            "🧪 Fertilizer dosage & organic Jeevamrut recipes\n"
            "🐛 Pest & disease diagnosis and prevention\n"
            "💧 Irrigation & soil health management\n\n"
            "What would you like to ask about your farm today?"
        )
    }
}

def translate_text(text, source='auto', target='en'):
    if target == 'en' and source == 'en': 
        return text
    try:
        return GoogleTranslator(source=source, target=target).translate(text)
    except Exception:
        return text

def smart_agri_engine(msg_native, lang):
    """
    Intelligent Agricultural Engine that parses Hindi, Gujarati, Hinglish, and English
    to return comprehensive, practical agricultural answers.
    """
    # 1. Translate input to English for semantic keyword matching
    msg_en = translate_text(msg_native, source='auto', target='en').lower()
    msg_raw = msg_native.lower()

    print(f"DEBUG KisanBot: Input='{msg_native}' | TranslatedEn='{msg_en}' | TargetLang='{lang}'")

    # 2. Check Greetings first
    if any(k in msg_en or k in msg_raw for k in ["hello", "hi", "namaste", "kem cho", "kaise ho", "pranam", "good morning", "good evening"]):
        ans_en = KNOWLEDGE_BASE["greeting"]["response"]
        return translate_text(ans_en, source='en', target=lang)

    # 3. Check for Rainy / Monsoon / Season intent (e.g. 'ranining me konsi kheti achhi rahegi')
    if any(k in msg_en or k in msg_raw for k in ["rain", "rainy", "monsoon", "barsat", "baarish", "varsa", "ranining", "kharif", "rainning"]):
        ans_en = KNOWLEDGE_BASE["rain"]["response"]
        return translate_text(ans_en, source='en', target=lang)

    # 4. Check Match in Knowledge Base
    for category, data in KNOWLEDGE_BASE.items():
        if any(k in msg_en or k in msg_raw for k in data.get("keywords", [])):
            ans_en = data["response"]
            return translate_text(ans_en, source='en', target=lang)

    # 5. Try Wikipedia Query if specific crop or farming term requested
    try:
        query_term = msg_en.replace("how to", "").replace("what is", "").replace("farming of", "").strip()
        if len(query_term) > 3:
            wiki_summary = wikipedia.summary(f"{query_term} agriculture crop farming", sentences=2)
            if wiki_summary and len(wiki_summary) > 30:
                ans_en = f"🌾 **Agricultural Insight for {query_term.title()}:**\n\n{wiki_summary}\n\n💡 For custom disease diagnosis, click the **Scanner** tab and upload a leaf photo!"
                return translate_text(ans_en, source='en', target=lang)
    except Exception:
        pass

    # 6. High-Quality Comprehensive Fallback
    fallback_en = (
        "🌾 **Kisan AI General Farming Advice:**\n\n"
        "1. **Crop Selection:** Choose crop varieties certified for your region's soil type and climate.\n"
        "2. **Soil Health:** Maintain organic carbon by incorporating FYM or Vermicompost before sowing.\n"
        "3. **Pest Defense:** Spray Neem oil (5ml/L) at early stages of pest appearance.\n"
        "4. **AI Scanner:** For instant leaf disease diagnosis, click the **Scanner** tab on your dashboard!"
    )
    return translate_text(fallback_en, source='en', target=lang)


@kisan_bot_bp.route('/api/kisan-bot/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"key": "default", "response": "Namaste! How can I help with your crops today?"}), 200
            
        message = data.get('message', '').strip()
        lang = data.get('lang', 'en')
        
        if not message:
            return jsonify({"key": "default", "response": "Please ask any question about farming or crops."}), 200

        # Primary Attempt: Gemini GenAI if API Key is configured
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if HAS_GENAI and api_key and api_key != "AIzaSyXXXXXX":
            try:
                genai.configure(api_key=api_key)
                lang_map = {'en': 'English', 'hi': 'Hindi', 'gu': 'Gujarati'}
                target_lang = lang_map.get(lang, 'English')
                
                system_prompt = (
                    f"You are 'Kisan AI', an expert agricultural assistant bot for farmers. "
                    f"Your core purpose is to provide proper, highly accurate, practical, and empirically correct answers regarding crops, seasonal farming, pests, fertilizers, soil, and agriculture. "
                    f"Always prioritize scientifically backed, verified agricultural practices. Provide clear, logical, step-by-step solutions. "
                    f"Answer queries thoughtfully and naturally in {target_lang}."
                )
                
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(
                    f"{system_prompt}\n\nUser Question: {message}",
                    generation_config={"temperature": 0.2, "top_p": 0.8}
                )
                if response and response.text:
                    return jsonify({"key": "dynamic", "response": response.text.strip()}), 200
            except Exception as model_err:
                print(f"GenAI API Error (falling back to smart local Agri Engine): {str(model_err)}")
                pass

        # Smart Agricultural Engine Fallback (Zero Failures, Real Answers for all Hinglish/Hindi/Gujarati/English queries)
        final_answer = smart_agri_engine(message, lang)
        return jsonify({"key": "dynamic", "response": final_answer}), 200
        
    except Exception as e:
        print(f"CRITICAL ERROR in kisan-bot: {e}")
        return jsonify({"key": "default", "response": "Namaste! I am Kisan AI. Ask me anything about crop selection, fertilizers, pests, or seasonal farming!"}), 200
