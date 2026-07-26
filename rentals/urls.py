from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('finish/<int:rental_id>/', views.finish_rental, name='finish_rental'),
    path('sms/<int:rental_id>/', views.send_manual_sms, name='send_manual_sms'),
    
    # Yangi qo'shiladigan yo'llar:
    path('equipment/<int:equipment_id>/add/', views.increase_equipment_quantity, name='increase_equipment'),
    path('equipment/<int:equipment_id>/sub/', views.decrease_equipment_quantity, name='decrease_equipment'),
    path('equipment/<int:equipment_id>/delete/', views.delete_equipment, name='delete_equipment'),
]