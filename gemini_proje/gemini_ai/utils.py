from datetime import datetime, timedelta
from django.utils import timezone
from bson import ObjectId
from pymongo import MongoClient, DESCENDING
import os

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = "gemini_ai"

class MongoDBClient:
    def __init__(self):
        try:
            self.client = MongoClient(MONGODB_URI)
            self.db = self.client[DATABASE_NAME]
            self.users = self.db["users"]
            self.chat_history = self.db["chat_history"]
            self.conversations = self.db["conversations"]
            
            # İndexler oluştur
            self.chat_history.create_index([("user_id", 1)])
            self.chat_history.create_index([("conversation_id", 1)])
            self.chat_history.create_index([("timestamp", -1)])
            
            print("MongoDB bağlantısı başarılı.")
        except Exception as e:
            print(f"MongoDB bağlantısı sırasında hata oluştu: {e}")
            
    def create_user(self, username, email, password):
        try:
            # Kullanıcı zaten var mı kontrol et
            if self.users.find_one({"$or": [{"username": username}, {"email": email}]}):
                return False, "Bu kullanıcı adı veya email zaten kullanımda"
            
            user = {
                "username": username,
                "email": email,
                "password": password,  # Gerçek uygulamada şifreyi hashleyin!
                "created_at": datetime.now(),
                "last_login": None,
                "total_messages": 0,
                "total_conversations": 0
            }
            self.users.insert_one(user)
            return True, "Kullanıcı başarıyla oluşturuldu"
        except Exception as e:
            return False, f"Kullanıcı oluşturma hatası: {str(e)}"
            
    def verify_user(self, username, password):
        try:
            user = self.users.find_one({
                "username": username,
                "password": password  # Gerçek uygulamada hash kontrolü yapın!
            })
            if user:
                # Son giriş zamanını ve yeni oturum başlat
                conversation_id = str(ObjectId())
                self.users.update_one(
                    {"_id": user["_id"]},
                    {
                        "$set": {
                            "last_login": datetime.now(),
                            "current_conversation_id": conversation_id
                        }
                    }
                )
                
                # Yeni konuşma oluştur
                self.conversations.insert_one({
                    "conversation_id": conversation_id,
                    "user_id": str(user["_id"]),
                    "start_time": datetime.now(),
                    "end_time": None,
                    "message_count": 0
                })
                
                return True, user
            return False, None
        except Exception as e:
            return False, None
            
    def save_chat_history(self, user_id, message, response):
        try:
            # Kullanıcının mevcut oturum ID'sini al
            user = self.users.find_one({"_id": ObjectId(user_id)})
            conversation_id = user.get("current_conversation_id")
            
            chat = {
                "user_id": user_id,
                "conversation_id": conversation_id,
                "message": message,
                "response": response,
                "timestamp": datetime.now(),
                "message_type": "chat",
                "metadata": {
                    "message_length": len(message),
                    "response_length": len(response),
                    "has_code": "```" in response
                }
            }
            
            # Sohbet geçmişini kaydet
            self.chat_history.insert_one(chat)
            
            # Kullanıcı ve konuşma istatistiklerini güncelle
            self.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$inc": {"total_messages": 1}}
            )
            
            self.conversations.update_one(
                {"conversation_id": conversation_id},
                {
                    "$inc": {"message_count": 1},
                    "$set": {"end_time": datetime.now()}
                }
            )
            
            return True
        except Exception as e:
            print(f"Sohbet kaydı hatası: {e}")
            return False
            
    def get_user_chat_history(self, user_id, limit=50):
        try:
            # Kullanıcının mevcut oturum ID'sini al
            user = self.users.find_one({"_id": ObjectId(user_id)})
            conversation_id = user.get("current_conversation_id")
            
            # Mevcut oturumdaki mesajları getir
            current_conversation = list(self.chat_history.find(
                {"conversation_id": conversation_id}
            ).sort("timestamp", DESCENDING).limit(limit))
            
            # Kullanıcı istatistiklerini getir
            stats = {
                "total_messages": user.get("total_messages", 0),
                "total_conversations": self.conversations.count_documents({"user_id": user_id}),
                "current_conversation_messages": len(current_conversation)
            }
            
            return current_conversation, stats
        except Exception as e:
            print(f"Sohbet geçmişi alma hatası: {e}")
            return [], {}
            
    def get_all_conversations(self, user_id):
        try:
            conversations = list(self.conversations.find(
                {"user_id": user_id}
            ).sort("start_time", DESCENDING))
            
            for conv in conversations:
                conv["message_preview"] = self.chat_history.find_one(
                    {"conversation_id": conv["conversation_id"]},
                    sort=[("timestamp", DESCENDING)]
                )
            
            return conversations
        except Exception as e:
            print(f"Konuşma geçmişi alma hatası: {e}")
            return [] 