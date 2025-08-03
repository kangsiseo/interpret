"""
Integrated Museum Translator
Combines:
2) Multi‑language phrasebook
3) Google Translate powered free‑form translation
4) Extension APIs: audio output, QR friendly endpoints

Dependencies:
pip install flask googletrans==4.0.0-rc1 gTTS
Run:
python integrated_translator.py
"""
from flask import Flask, request, jsonify, send_file, render_template_string
from googletrans import Translator
from gtts import gTTS
import io
import uuid
import os

# ------------- 2) Phrasebook -------------
PHRASEBOOK = {
    "welcome": {
        "ko": "안녕하세요, 미술관에 오신 것을 환영합니다!",
        "en": "Hello, welcome to the museum!",
        "zh-CN": "您好，欢迎来到美术馆！",
        "ja": "こんにちは、美術館へようこそ！",
        "ar": "مرحبًا، أهلاً وسهلاً بكم في المتحف!"
    },
    "hours": {
        "ko": "관람 시간은 오전 10시~오후 6시입니다.",
        "en": "We are open 10 a.m. – 6 p.m.",
        "zh-CN": "我们的开放时间是上午 10 点至下午 6 点。",
        "ja": "10 時から18 時まで開館しています。",
        "ar": "أوقات الزيارة من 10 صباحًا إلى 6 مساءً."
    },
    "ticket": {
        "ko": "성인 티켓은 15,000원입니다.",
        "en": "Adult tickets are 15,000 won.",
        "zh-CN": "成人票价为 15,000 韩元。",
        "ja": "大人のチケットは15,000ウォンです。",
        "ar": "تذكرة البالغين 15,000 وون."
    },
    "restroom": {
        "ko": "화장실은 1층과 3층에 있습니다.",
        "en": "Restrooms are on the 1st and 3rd floors.",
        "zh-CN": "洗手间在 1 楼和 3 楼。",
        "ja": "トイレは1階と3階にあります。",
        "ar": "الحمامات في الطابق الأول والثالث."
    },
    "cafe": {
        "ko": "카페는 2층에 있으며 커피와 간식을 제공합니다.",
        "en": "The café is on the 2nd floor and serves coffee and snacks.",
        "zh-CN": "咖啡厅在 2 楼，提供咖啡和小吃。",
        "ja": "カフェは2階にあり、コーヒーと軽食を提供しています。",
        "ar": "المقهى في الطابق الثاني ويقدم القهوة والوجبات الخفيفة."
    },
    "gift_shop": {
        "ko": "기념품점은 1층에 있으며 전시 관련 상품을 판매합니다.",
        "en": "The gift shop is on the 1st floor and sells exhibition-related items.",
        "zh-CN": "礼品店在 1 楼，销售展览相关商品。",
        "ja": "ギフトショップは1階にあり、展示関連商品を販売しています。",
        "ar": "متجر الهدايا في الطابق الأول ويبيع المنتجات المتعلقة بالمعرض."
    },
    "photography": {
        "ko": "플래시 없이 사진 촬영이 가능합니다.",
        "en": "Photography is allowed without flash.",
        "zh-CN": "可以拍照，但禁止使用闪光灯。",
        "ja": "フラッシュなしで写真撮影が可能です。",
        "ar": "التصوير مسموح بدون فلاش."
    },
    "guided_tour": {
        "ko": "가이드 투어는 매일 오후 2시에 시작됩니다.",
        "en": "Guided tours start daily at 2 p.m.",
        "zh-CN": "导游讲解每天下午 2 点开始。",
        "ja": "ガイドツアーは毎日午後2時に開始されます。",
        "ar": "الجولات المصحوبة بمرشد تبدأ يوميًا الساعة 2 مساءً."
    },
    "emergency": {
        "ko": "비상시에는 직원에게 연락하거나 119에 전화하세요.",
        "en": "In case of emergency, contact staff or call 119.",
        "zh-CN": "紧急情况请联系工作人员或拨打 119。",
        "ja": "緊急時は職員に連絡するか、119に電話してください。",
        "ar": "في حالة الطوارئ، اتصل بالموظفين أو اتصل برقم 119."
    },
    "thank_you": {
        "ko": "방문해 주셔서 감사합니다. 좋은 하루 되세요!",
        "en": "Thank you for visiting. Have a great day!",
        "zh-CN": "感谢您的参观。祝您愉快！",
        "ja": "ご来館ありがとうございました。良い一日をお過ごしください！",
        "ar": "شكرًا لزيارتكم. أتمنى لكم يومًا سعيدًا!"
    }
}

# ------------- 3) Free‑form translation -------------
translator = Translator()

def translate(text: str, target: str):
    """Translate arbitrary text to target language code."""
    try:
        res = translator.translate(text, dest=target)
        return res.text
    except Exception as e:
        return f"Translation error: {str(e)}"

# ------------- Flask API -------------
app = Flask(__name__)

@app.route("/translate", methods=["POST"])
def api_translate():
    data = request.json
    text = data.get("text")
    target = data.get("target", "en")
    if not text:
        return jsonify({"error": "No text provided"}), 400
    try:
        translated = translate(text, target)
        return jsonify({"translated": translated, "original": text, "target": target})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/phrase/<lang_code>", methods=["GET"])
def api_phrasebook(lang_code):
    if lang_code not in {"ko", "en", "zh-CN", "ja", "ar"}:
        return jsonify({"error": "Unsupported language"}), 400
    phrases = {k: v[lang_code] for k, v in PHRASEBOOK.items()}
    return jsonify(phrases)

@app.route("/phrase/<lang_code>/<phrase_key>", methods=["GET"])
def api_single_phrase(lang_code, phrase_key):
    if lang_code not in {"ko", "en", "zh-CN", "ja", "ar"}:
        return jsonify({"error": "Unsupported language"}), 400
    if phrase_key not in PHRASEBOOK:
        return jsonify({"error": "Phrase not found"}), 404
    return jsonify({"phrase": PHRASEBOOK[phrase_key][lang_code]})

# ------------- 4) Audio output -------------
@app.route("/audio", methods=["POST"])
def api_audio():
    data = request.json
    text = data.get("text")
    lang = data.get("lang", "en")
    if not text:
        return jsonify({"error": "No text provided"}), 400
    try:
        tts = gTTS(text=text, lang=lang)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        filename = f"{uuid.uuid4()}.mp3"
        return send_file(buf, mimetype="audio/mpeg", download_name=filename, as_attachment=True)
    except Exception as e:
        return jsonify({"error": f"Audio generation failed: {str(e)}"}), 500

@app.route("/phrase/<lang_code>/<phrase_key>/audio", methods=["GET"])
def api_phrase_audio(lang_code, phrase_key):
    if lang_code not in {"ko", "en", "zh-CN", "ja", "ar"}:
        return jsonify({"error": "Unsupported language"}), 400
    if phrase_key not in PHRASEBOOK:
        return jsonify({"error": "Phrase not found"}), 404
    
    text = PHRASEBOOK[phrase_key][lang_code]
    try:
        tts = gTTS(text=text, lang=lang_code)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        filename = f"{phrase_key}_{lang_code}.mp3"
        return send_file(buf, mimetype="audio/mpeg", download_name=filename, as_attachment=True)
    except Exception as e:
        return jsonify({"error": f"Audio generation failed: {str(e)}"}), 500

# ------------- Web Interface -------------
@app.route("/")
def index():
    html = """
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>미술관 통역기 - Museum Translator</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                color: #333;
            }
            .container {
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            h1 {
                text-align: center;
                color: #4a5568;
                margin-bottom: 30px;
                font-size: 2.5em;
            }
            .section {
                margin-bottom: 30px;
                padding: 20px;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
                background: #f7fafc;
            }
            .section h2 {
                color: #2d3748;
                margin-bottom: 15px;
                border-bottom: 2px solid #667eea;
                padding-bottom: 5px;
            }
            select, input, textarea, button {
                width: 100%;
                padding: 12px;
                margin: 8px 0;
                border: 1px solid #cbd5e0;
                border-radius: 8px;
                font-size: 16px;
                box-sizing: border-box;
            }
            button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                cursor: pointer;
                font-weight: bold;
                transition: transform 0.2s;
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            }
            .result {
                margin-top: 15px;
                padding: 15px;
                background: #e6fffa;
                border-radius: 8px;
                border-left: 4px solid #38b2ac;
            }
            .phrase-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 10px;
                margin-top: 15px;
            }
            .phrase-item {
                background: white;
                padding: 10px;
                border-radius: 8px;
                border: 1px solid #e2e8f0;
                cursor: pointer;
                transition: all 0.2s;
            }
            .phrase-item:hover {
                background: #f0fff4;
                border-color: #48bb78;
            }
            .audio-btn {
                background: #48bb78;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 12px;
                margin-top: 5px;
            }
            .status {
                text-align: center;
                padding: 10px;
                background: #c6f6d5;
                border-radius: 8px;
                margin-bottom: 20px;
                color: #22543d;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏛️ 미술관 통역기</h1>
            <div class="status">✅ Museum Translator Online</div>
            
            <div class="section">
                <h2>🌐 자유 번역 (Free Translation)</h2>
                <textarea id="translateText" placeholder="번역할 텍스트를 입력하세요..." rows="3"></textarea>
                <select id="targetLang">
                    <option value="en">English</option>
                    <option value="ko">한국어</option>
                    <option value="zh-CN">中文</option>
                    <option value="ja">日本語</option>
                    <option value="ar">العربية</option>
                </select>
                <button onclick="translateText()">번역하기</button>
                <div id="translateResult" class="result" style="display: none;"></div>
            </div>
            
            <div class="section">
                <h2>📚 자주 묻는 질문 (Common Phrases)</h2>
                <select id="phraseLang" onchange="loadPhrases()">
                    <option value="en">English</option>
                    <option value="ko">한국어</option>
                    <option value="zh-CN">中文</option>
                    <option value="ja">日本語</option>
                    <option value="ar">العربية</option>
                </select>
                <div id="phraseGrid" class="phrase-grid"></div>
            </div>
        </div>

        <script>
            async function translateText() {
                const text = document.getElementById('translateText').value;
                const target = document.getElementById('targetLang').value;
                
                if (!text) {
                    alert('텍스트를 입력해주세요.');
                    return;
                }
                
                try {
                    const response = await fetch('/translate', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ text, target })
                    });
                    
                    const data = await response.json();
                    
                    if (data.error) {
                        document.getElementById('translateResult').innerHTML = `❌ 오류: ${data.error}`;
                    } else {
                        document.getElementById('translateResult').innerHTML = 
                            `<strong>번역 결과:</strong><br>${data.translated}`;
                    }
                    
                    document.getElementById('translateResult').style.display = 'block';
                } catch (error) {
                    document.getElementById('translateResult').innerHTML = `❌ 오류: ${error.message}`;
                    document.getElementById('translateResult').style.display = 'block';
                }
            }
            
            async function loadPhrases() {
                const lang = document.getElementById('phraseLang').value;
                
                try {
                    const response = await fetch(`/phrase/${lang}`);
                    const phrases = await response.json();
                    
                    const grid = document.getElementById('phraseGrid');
                    grid.innerHTML = '';
                    
                    Object.entries(phrases).forEach(([key, text]) => {
                        const item = document.createElement('div');
                        item.className = 'phrase-item';
                        item.innerHTML = `
                            <div><strong>${key.replace('_', ' ').toUpperCase()}</strong></div>
                            <div>${text}</div>
                            <button class="audio-btn" onclick="playAudio('${key}', '${lang}')">🔊 듣기</button>
                        `;
                        grid.appendChild(item);
                    });
                } catch (error) {
                    console.error('Phrases loading error:', error);
                }
            }
            
            async function playAudio(phraseKey, lang) {
                try {
                    const response = await fetch(`/phrase/${lang}/${phraseKey}/audio`);
                    if (response.ok) {
                        const blob = await response.blob();
                        const audio = new Audio(URL.createObjectURL(blob));
                        audio.play();
                    }
                } catch (error) {
                    console.error('Audio error:', error);
                }
            }
            
            // 초기 로드
            loadPhrases();
        </script>
    </body>
    </html>
    """
    return render_template_string(html)

# Health check
@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "Museum Translator",
        "version": "1.0.0",
        "features": ["phrasebook", "translation", "audio"]
    })

if __name__ == "__main__":
    print("🏛️ Museum Translator Starting...")
    print("📚 Available endpoints:")
    print("  - GET  /                    - Web interface")
    print("  - POST /translate           - Free translation")
    print("  - GET  /phrase/<lang>       - Get all phrases")
    print("  - GET  /phrase/<lang>/<key> - Get single phrase")
    print("  - POST /audio               - Generate audio")
    print("  - GET  /health              - Health check")
    print("\n🌐 Web interface: http://localhost:5000")
    print("🔊 Audio features enabled")
    print("📱 QR-friendly endpoints ready")
    
    app.run(host="0.0.0.0", port=5000, debug=True) 