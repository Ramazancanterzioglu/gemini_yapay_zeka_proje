# Gemini AI Chat Application

Bu proje, Google Gemini AI ile konuşma yapabilen Django tabanlı bir web uygulamasıdır.

## Özellikler

- 🔐 Kullanıcı kayıt ve giriş sistemi
- 💬 Gemini AI ile sohbet
- 📝 Sohbet geçmişi kaydı (MongoDB)
- 🎯 Modern ve responsive arayüz

## Kurulum

### 1. Gereksinimler

- Python 3.12+
- MongoDB (local veya cloud)
- Google Gemini API Key

### 2. Projeyi İndirin

```bash
git clone <repository-url>
cd gemini_ai_deneme
```

### 3. Proje Klasörüne Gidin

```bash
cd gemini_proje
```

### 4. Virtual Environment Oluşturun ve Aktifleştirin

**Windows:**
```bash
python -m venv menv
menv\Scripts\activate
```

**Linux/Mac:**
```bash
python -m venv menv
source menv/bin/activate
```

### 5. Bağımlılıkları Yükleyin

Ana klasöre geri dönün ve requirements.txt dosyasını yükleyin:
```bash
cd ..
pip install -r requirements.txt
```

### 6. Environment Variables Ayarlayın

`.env.example` dosyasını `.env` olarak kopyalayın ve kendi değerlerinizi girin:

**Windows:**
```powershell
Copy-Item .env.example .env
```

**Linux/Mac:**
```bash
cp .env.example .env
```

`.env` dosyasını açın ve aşağıdaki değerleri güncelleyin:

```env
# Gemini AI API Key (https://aistudio.google.com/app/apikey adresinden alabilirsiniz)
GEMINI_API_KEY=your_gemini_api_key_here

# Django Secret Key (güvenlik için benzersiz bir key oluşturun)
DJANGO_SECRET_KEY=your_django_secret_key_here

# MongoDB Connection URI
MONGODB_URI=mongodb://localhost:27017
```

### 7. Veritabanı Migrasyonları

```bash
cd gemini_proje
python manage.py migrate
```

### 8. Sunucuyu Başlatın

```bash
python manage.py runserver
```

Tarayıcınızda `http://127.0.0.1:8000` adresine gidin.

## Güvenlik

⚠️ **ÖNEMLİ:** `.env` dosyası asla GitHub'a yüklenmemelidir. Bu dosya `.gitignore` içinde yer alır.

- API anahtarlarınızı ve secret keylerinizi `.env` dosyasında saklayın
- Production ortamında `DEBUG = False` yapın
- Django secret key'i güvenli bir şekilde oluşturun

## API Key Nasıl Alınır?

1. [Google AI Studio](https://aistudio.google.com/app/apikey) adresine gidin
2. Google hesabınızla giriş yapın
3. "Create API Key" butonuna tıklayın
4. Oluşturulan API key'i kopyalayın ve `.env` dosyasına yapıştırın

## Teknolojiler

- **Backend:** Django 5.1.6
- **Database:** MongoDB
- **AI:** Google Gemini API
- **Frontend:** HTML, CSS, JavaScript

## Lisans

Bu proje eğitim amaçlı geliştirilmiştir.

