from django.db import models
from django.utils import timezone
from django.db.models import Sum
import math

class Equipment(models.Model):
    name = models.CharField(max_length=100, verbose_name="Uskuna nomi")
    daily_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Kunlik narxi")
    total_quantity = models.PositiveIntegerField(default=1, verbose_name="Ombordagi jami soni (dona)")
    is_available = models.BooleanField(default=True, verbose_name="Mavjudmi")
    image = models.ImageField(upload_to='equipments/', blank=True, null=True, verbose_name="Uskuna rasmi")

    class Meta:
        verbose_name = "Uskuna"
        verbose_name_plural = "📦 Uskunalar ombori"

    @property
    def rented_quantity(self):
        rented = self.rentalitem_set.filter(rental__is_active=True).aggregate(total=Sum('quantity'))['total']
        return rented if rented else 0

    @property
    def available_quantity(self):
        available = self.total_quantity - self.rented_quantity
        return max(0, available)

    def __str__(self):
        return f"{self.name} (Bo'sh: {self.available_quantity}/{self.total_quantity})"

class Customer(models.Model):
    full_name = models.CharField(max_length=150, verbose_name="F.I.SH (Familiya Ism Sharif)")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Tug'ilgan sana")
    phone_number = models.CharField(max_length=20, verbose_name="Telefon raqam")
    passport_series = models.CharField(max_length=20, verbose_name="Pasport seriya va raqami")
    client_image = models.ImageField(upload_to='clients/', blank=True, null=True, verbose_name="Mijoz/Pasport rasmi")

    class Meta:
        verbose_name = "Mijoz"
        verbose_name_plural = "👥 Mijozlar bazasi"

    def __str__(self):
        return f"{self.full_name} ({self.passport_series})"

class Rental(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name="Mijoz")
    start_date = models.DateTimeField(default=timezone.now, verbose_name="Boshlangan vaqti")
    is_active = models.BooleanField(default=True, verbose_name="Faolmi")

    class Meta:
        verbose_name = "Ijara shartnomasi"
        verbose_name_plural = "📋 Ijaralar ro'yxati"

    @property
    def days_rented(self):
        now = timezone.now()
        hours_passed = (now - self.start_date).total_seconds() / 3600
        if hours_passed <= 6:
            return 0.5
        else:
            half_days = math.ceil(hours_passed / 12)
            return half_days / 2.0

    @property
    def total_amount(self):
        total = sum(item.total_price for item in self.items.all())
        return total

    def __str__(self):
        return f"Ijara #{self.id} - {self.customer.full_name}"

class RentalItem(models.Model):
    rental = models.ForeignKey(Rental, on_delete=models.CASCADE, related_name='items', verbose_name="Ijara")
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name="Uskuna")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Soni (dona)")

    class Meta:
        verbose_name = "Ijara uskunasi"
        verbose_name_plural = "Ijara uskunasi"

    @property
    def total_price(self):
        return float(self.rental.days_rented) * float(self.equipment.daily_price) * self.quantity

    def __str__(self):
        return f"{self.equipment.name} x {self.quantity}"