import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from collections import defaultdict
from .models import Equipment, Rental


def send_eskiz_sms(phone_number, message_text):
    """Eskiz.uz API orqali SMS yuborish funksiyasi"""
    try:
        # 1. Token olish
        auth_url = "https://notify.eskiz.uz/api/auth/login"
        auth_payload = {
            'email': getattr(settings, 'ESKIZ_EMAIL', ''),
            'password': getattr(settings, 'ESKIZ_PASSWORD', '')
        }
        auth_response = requests.post(auth_url, data=auth_payload, timeout=5)
        
        if auth_response.status_code == 200:
            token = auth_response.json().get('data', {}).get('token')
        else:
            return False, "Eskiz.uz avtorizatsiya xatosi (Login/parol xato)."

        # Raqamni to'g'ri formatga keltirish (faqat raqamlardan iborat qilish, masalan: 998901234567)
        clean_phone = ''.join(filter(str.isdigit, str(phone_number)))
        if clean_phone.startswith('8'):
            clean_phone = '998' + clean_phone[1:]
        elif not clean_phone.startswith('998'):
            clean_phone = '998' + clean_phone

        # 2. SMS yuborish
        send_url = "https://notify.eskiz.uz/api/message/sms/send"
        headers = {'Authorization': f'Bearer {token}'}
        sms_payload = {
            'mobile_phone': clean_phone,
            'message': message_text,
            'from': '4546',  # Eskiz.uz default nickname (yoki o'zingizning nickingiz)
            'callback_url': ''
        }
        
        sms_response = requests.post(send_url, data=sms_payload, headers=headers, timeout=5)
        if sms_response.status_code == 200:
            return True, "SMS muvaffaqiyatli yuborildi."
        else:
            return False, f"SMS yuborishda xatolik: {sms_response.text}"
            
    except Exception as e:
        return False, f"Tarmoq xatosi: {str(e)}"


@login_required(login_url='/admin/login/')
def dashboard(request):
    equipments = Equipment.objects.all()
    active_rentals = Rental.objects.filter(is_active=True).select_related('customer')
    
    # Mijozlar bo'yicha ulardagi uskunalarni guruhlash
    customer_rentals = defaultdict(list)
    for rental in active_rentals:
        customer_rentals[rental.customer].append(rental)
    
    customer_grouped_list = [
        {'customer': customer, 'rentals': rentals}
        for customer, rentals in customer_rentals.items()
    ]

    # MONITORING VA MOLIYAVIY HISOB-KITOB
    now = timezone.now()
    monthly_rentals = Rental.objects.filter(start_date__month=now.month, start_date__year=now.year)
    yearly_rentals = Rental.objects.filter(start_date__year=now.year)

    monthly_income = sum(getattr(r, 'total_amount', 0) for r in monthly_rentals)
    yearly_income = sum(getattr(r, 'total_amount', 0) for r in yearly_rentals)

    # MONITORING GRAFIGI
    chart_labels = []
    chart_data = []

    for eq in equipments:
        chart_labels.append(eq.name)
        count = 0
        if hasattr(eq, 'rentalitem_set'):
            count = eq.rentalitem_set.count()
        elif hasattr(eq, 'items'):
            count = eq.items.count()
        elif hasattr(eq, 'rentals'):
            count = eq.rentals.count()
        chart_data.append(count)

    context = {
        'equipments': equipments,
        'rentals': active_rentals,
        'customer_grouped_list': customer_grouped_list,
        'monthly_income': monthly_income,
        'yearly_income': yearly_income,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'rentals/dashboard.html', context)


# Qo'lda SMS yuborish funksiyasi (Yangi shablon va murojaat raqami bilan)
@login_required(login_url='/admin/login/')
def send_manual_sms(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id)
    customer = rental.customer
    
    # Uskuna nomlarini shakllantirish
    equipment_names = []
    if hasattr(rental, 'items') and rental.items.all():
        equipment_names = [f"{item.equipment.name} ({item.quantity} ta)" for item in rental.items.all()]
    elif hasattr(rental, 'rentalitem_set') and rental.rentalitem_set.all():
        equipment_names = [f"{item.equipment.name} ({item.quantity} ta)" for item in rental.rentalitem_set.all()]
    elif getattr(rental, 'equipment', None):
        equipment_names = [rental.equipment.name]
    
    eq_text = ", ".join(equipment_names) if equipment_names else "Uskuna"
    total_price = getattr(rental, 'total_amount', 0)

    # SHABLON MATNI (Murojaat uchun raqam kiritildi)
    sms_text = (
        f"Hormang, {customer.full_name}! Siz ijaraga olgan uskuna: {eq_text}. "
        f"Bugungi kunga kelib jami ijara summasi: {total_price:,.0f} so'm. "
        f"Murojaat uchun: +998906758888"
    )

    # SMS yuborish
    success, response_msg = send_eskiz_sms(customer.phone_number, sms_text)
    
    if success:
        messages.success(request, f"{customer.full_name}ga SMS yuborildi!")
    else:
        messages.warning(request, f"SMS yuborilmadi ({response_msg}). Matn: {sms_text}")

    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


# Ijarani yakunlash
@login_required(login_url='/admin/login/')
def finish_rental(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id)
    rental.is_active = False
    rental.save()
    messages.success(request, f"{rental.customer.full_name}ning ijarasi yakunlandi.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

# Uskuna sonini 1 taga oshirish (+)
@login_required(login_url='/admin/login/')
def increase_equipment_quantity(request, equipment_id):
    equipment = get_object_or_404(Equipment, id=equipment_id)
    equipment.total_quantity += 1
    equipment.save()
    messages.success(request, f"{equipment.name} miqdori 1 taga oshirildi!")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

# Uskuna sonini 1 taga kamaytirish (-)
@login_required(login_url='/admin/login/')
def decrease_equipment_quantity(request, equipment_id):
    equipment = get_object_or_404(Equipment, id=equipment_id)
    if equipment.total_quantity > 0:
        equipment.total_quantity -= 1
        equipment.save()
        messages.info(request, f"{equipment.name} miqdori 1 taga kamaytirildi.")
    else:
        messages.error(request, "Uskuna soni 0 dan kam bo'la olmaydi!")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

# Uskunani o'chirish
@login_required(login_url='/admin/login/')
def delete_equipment(request, equipment_id):
    equipment = get_object_or_404(Equipment, id=equipment_id)
    name = equipment.name
    try:
        equipment.delete()
        messages.warning(request, f"{name} ombor bazasidan olib tashlandi!")
    except Exception:
        messages.error(request, f"{name} uskunasi faol ijaralarga bog'langan bo'lishi mumkin. Avval ijarasini yakunlang.")
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))