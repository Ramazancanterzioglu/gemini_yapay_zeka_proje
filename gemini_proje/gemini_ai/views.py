import google.generativeai as genai
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.conf import settings
from .utils import MongoDBClient
import json
import traceback
from functools import wraps

# MongoDB bağlantısını oluştur
db = MongoDBClient()

# API Anahtarını Yükle
try:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    print("API anahtarı başarıyla yapılandırıldı.")
    
    # Mevcut modelleri listele
    print("Kullanılabilir modeller:")
    for m in genai.list_models():
        print(f"- {m.name}")
        
except Exception as e:
    print(f"API yapılandırma hatası: {e}")

# Gemini modelini başlat
try:
    # Doğru model adını kullan
    model = genai.GenerativeModel('gemini-1.5-pro')
    print("Model başarıyla başlatıldı.")
except Exception as e:
    print(f"Model başlatma hatası: {e}")
    model = None

def login_required(f):
    @wraps(f)
    def decorated_function(request, *args, **kwargs):
        if 'user_id' not in request.session:
            return redirect('gemini_ai:login')
        return f(request, *args, **kwargs)
    return decorated_function

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        success, message = db.create_user(username, email, password)
        if success:
            return redirect('gemini_ai:login')
        else:
            return render(request, 'gemini_ai/register.html', {'error': message})
    
    return render(request, 'gemini_ai/register.html')

def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        success, user = db.verify_user(username, password)
        if success:
            request.session['user_id'] = str(user['_id'])
            request.session['username'] = user['username']
            return redirect('gemini_ai:chat')
        else:
            return render(request, 'gemini_ai/login.html', {'error': 'Geçersiz kullanıcı adı veya şifre'})
    
    return render(request, 'gemini_ai/login.html')

def logout(request):
    request.session.flush()
    return redirect('gemini_ai:login')

@login_required
def conversations(request):
    user_id = request.session['user_id']
    conversations = db.get_all_conversations(user_id)
    return render(request, 'gemini_ai/conversations.html', {'conversations': conversations})

@login_required
@csrf_protect
def chat_with_gemini(request):
    if request.method == "POST":
        try:
            if model is None:
                error_msg = "Model başlatılamadı. Lütfen API anahtarınızı kontrol edin."
                print(error_msg)
                return JsonResponse({"error": error_msg}, status=500)

            user_input = request.POST.get("user_input", "").strip()
            print(f"Kullanıcı girişi: {user_input}")
            
            if not user_input:
                return JsonResponse({
                    "error": "Lütfen bir mesaj girin."
                }, status=400)

            # Gemini API'ye istek gönder
            try:
                print("Gemini API'ye istek gönderiliyor...")
                response = model.generate_content(user_input)
                print("API yanıtı alındı.")
                
                if response and hasattr(response, 'text'):
                    # Sohbet geçmişini kaydet
                    db.save_chat_history(
                        request.session['user_id'],
                        user_input,
                        response.text
                    )
                    
                    print(f"API yanıtı: {response.text[:100]}...")
                    return JsonResponse({"response": response.text})
                else:
                    error_msg = "API'den geçerli bir yanıt alınamadı."
                    print(error_msg)
                    return JsonResponse({"error": error_msg}, status=500)

            except Exception as api_error:
                error_msg = f"API hatası: {str(api_error)}"
                print(error_msg)
                print("Detaylı hata:", traceback.format_exc())
                return JsonResponse({"error": error_msg}, status=500)

        except Exception as e:
            error_msg = f"Genel hata: {str(e)}"
            print(error_msg)
            print("Detaylı hata:", traceback.format_exc())
            return JsonResponse({"error": error_msg}, status=500)

    # Kullanıcının sohbet geçmişini ve istatistiklerini al
    chat_history, stats = db.get_user_chat_history(request.session['user_id'])
    return render(request, "gemini_ai/chat.html", {
        'chat_history': chat_history,
        'stats': stats
    })
