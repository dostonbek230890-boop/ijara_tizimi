from django.contrib import admin
from .models import Equipment, Customer, Rental, RentalItem

class RentalItemInline(admin.TabularInline):
    model = RentalItem
    extra = 1

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone_number', 'passport_series', 'birth_date')
    search_fields = ('full_name', 'phone_number', 'passport_series')

@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'daily_price', 'total_quantity', 'rented_quantity', 'available_quantity', 'is_available')
    search_fields = ('name',)

@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'start_date', 'total_amount', 'is_active')
    list_filter = ('is_active', 'start_date')
    inlines = [RentalItemInline]