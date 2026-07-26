import requests

# Eskiz tokeningiz bo'lsa shu yerga qo'yasiz, bo'lmasa test rejimida ishlaydi
ESKIZ_TOKEN = "YOUR_ESKIZ_TOKEN_HERE"

def send_sms_via_eskiz(phone_number, message_text):
    """
    Eskiz.uz API orqali SMS yuborish
    """
    url = "https://notify.eskiz.uz/api/message/sms/send"
    
    headers = {
        "Authorization": f"Bearer {ESKIZ_TOKEN}"
    }
    
    payload = {
        "mobile_phone": phone_number.replace("+", "").replace(" ", ""),
        "message": message_text,
        "from": "4546",
        "callback_url": ""
    }
    
    try:
        if ESKIZ_TOKEN == "YOUR_ESKIZ_TOKEN_HERE":
            print(f"\n[TEST SMS] Kimgа: {phone_number} | Matn: {message_text}\n")
            return {"status": "success", "message": "Test rejimida bajarildi"}
            
        response = requests.post(url, data=payload, headers=headers)
        return response.json()
    except Exception as e:
        print(f"SMS xatolik: {e}")
        return None