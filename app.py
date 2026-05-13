from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
from dotenv import load_dotenv
import os
import time
import re

load_dotenv()

app = Flask(__name__)
CORS(app)

client = Groq(api_key=os.getenv('GROQ_API_KEY'))

def call_groq_with_retry(prompt, max_retries=3):
    """Call Groq API with retry logic"""
    models = ["llama-3.1-8b-instant", "llama-3.3-70b-versatile", "gemma2-9b-it"]
    
    for model in models:
        for attempt in range(max_retries):
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "أنت مسوق محترف في وسائل التواصل الاجتماعي متخصص في كتابة منشورات جذابة باللغة العربية."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
                return response.choices[0].message.content
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) * 2  # Exponential backoff: 2, 4, 8 seconds
                    print(f"Error with model {model}, attempt {attempt + 1}. Retrying in {wait_time} seconds... Error: {str(e)}")
                    time.sleep(wait_time)
                else:
                    print(f"Failed with model {model} after {max_retries} attempts")
                    continue
    
    raise Exception("فشل في الاتصال بـ Groq API بعد عدة محاولات")

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.get_json()
        
        product = data.get('product', '')
        platform = data.get('platform', '')
        tone = data.get('tone', '')
        
        if not product or not platform or not tone:
            return jsonify({'error': 'يرجى توفير جميع البيانات المطلوبة'}), 400
        
        # Platform mapping to Arabic
        platform_names = {
            'facebook': 'فيسبوك',
            'instagram': 'إنستغرام',
            'tiktok': 'تيك توك'
        }
        
        # Tone mapping to Arabic
        tone_names = {
            'formal': 'رسمي',
            'comedy': 'كوميدي',
            'persuasive': 'مقنع'
        }
        
        platform_ar = platform_names.get(platform, platform)
        tone_ar = tone_names.get(tone, tone)
        
        # Professional Arabic prompt
        prompt = f"""اكتب 3 بوستات سوشيال ميديا بالعربي لـ "{product}" على منصة {platform} بنبرة {tone}.

القواعد:
- اكتب البوست الأول فقط عن فائدة المنتج
- اكتب البوست الثاني فقط عن العاطفة والقصة  
- اكتب البوست الثالث فقط CTA يدعو للتفاعل
- افصل بين كل بوست بـ ---
- لا تكتب عناوين أو أرقام، البوست مباشرة
- كل بوست من 3-5 أسطر مع هاشتاقات في النهاية"""
        
        # Call Groq API with retry logic
        content = call_groq_with_retry(prompt)
        
        # Split into 3 posts
        posts = [p.strip() for p in content.split('---') if p.strip()]
        posts = posts[:3]
        
        # Remove headers from posts
        posts = [re.sub(r'\*\*(البوست|بوست)\s+(الأول|الثاني|الثالث)\*\*\s*\n*', '', p).strip() for p in posts]
        
        return jsonify({'posts': posts})
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': f'حدث خطأ في التوليد: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
