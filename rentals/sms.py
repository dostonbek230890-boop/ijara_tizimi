import requests

# Eskiz.uz ma'lumotlari (Akkaunt ochilgach to'ldiriladi)
ESKIZ_EMAIL = 'sizning_emailingiz@gmail.com'
ESKIZ_PASSWORD = 'sizning_parolingiz'

# SMS rejimi: False - test rejimi (ekranga chiqarish), True - real SMS yuborish
USE_REAL_SMS = False

def get_eskiz_token():
    """Eskiz API dan avtorizatsiya tokenini olish"""
    if not USE_REAL_SMS:
        return None

    url = "https://notify.eskiz.uz/api/auth/login"
    payload = {
        'email': ESKIZ_EMAIL,
        'password': ESKIZ_PASSWORD
    }
    try:
        response = requests.post(url, data=payload, timeout=5)
        if response.status_code == 200:
            return response.json()['data']['token']
    except Exception as e:
        print(f"Token olishda xatolik: {e}")
    return None

def send_sms_notification(phone_number, message_text):
    """SMS yuborish umumiy funksiyasi"""
    if not USE_REAL_SMS:
        # Test rejimida konsolga ham yozib qo'yadi
        print(f"[TEST SMS] Phone: {phone_number} | Message: {message_text}")
        return True, "Test rejimi: SMS tayyorlandi."

    token = get_eskiz_token()
    if not token:
        return False, "Eskiz API token olinmadi. Login/parolni tekshiring."

    url = "https://notify.eskiz.uz/api/message/sms/send"
    clean_phone = phone_number.replace('+', '').replace(' ', '').replace('-', '')
    
    headers = {'Authorization': f'Bearer {token}'}
    payload = {
        'mobile_phone': clean_phone,
        'message': message_text,
        'from': '4546',
        'callback_url': ''
    }

    try:
        response = requests.post(url, headers=headers, data=payload, timeout=5)
        if response.status_code == 200:
            return True, "SMS muvaffaqiyatli yuborildi!"
        else:
            return False, f"SMS provayder xatosi: {response.status_code}"
    except Exception as e:
        return False, f"Tarmoq xatoligi: {e}"