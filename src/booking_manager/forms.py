from datetime import timedelta

from django import forms
from django.utils import timezone

from booking_manager.models import Booking, BookingService, ProductBooking


class CommentForm(forms.Form):
    text = forms.CharField(
        label="Комментарий",
        widget=forms.Textarea,
    )
    rating = forms.IntegerField(
        label="Оценка",
        min_value=1,
        max_value=5,
    )


class BookingForm(forms.ModelForm):
    visit_time = forms.DateTimeField(
        label="Время визита",
        required=True,
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    def clean_visit_time(self):
        visit_time = self.cleaned_data.get("visit_time")
        if visit_time < timezone.now():
            raise forms.ValidationError("Время визита не может быть в прошлом.")
        return visit_time

    def clean(self):
        cleaned_data = super().clean()
        visit_time = cleaned_data.get("visit_time")
        barber = cleaned_data.get("barber")
        booking_service = cleaned_data.get("booking_service")
        if barber and visit_time and booking_service:
            if booking_service.duration_minutes is None:
                raise forms.ValidationError("Длительность услуги не указана.")
            new_end = visit_time + timedelta(minutes=booking_service.duration_minutes)
            bookings = Booking.objects.filter(barber=barber, is_active=True).select_related(
                "booking_service"
            )
            for booking in bookings:
                if booking.booking_service.duration_minutes is None or booking.visit_time is None:
                    continue
                existing_start = booking.visit_time
                existing_end = booking.visit_time + timedelta(
                    minutes=booking.booking_service.duration_minutes
                )
                if visit_time < existing_end and existing_start < new_end:
                    raise forms.ValidationError("Время визита уже занято.")
        return cleaned_data

    class Meta:
        model = Booking
        fields = ["name", "visit_time", "booking_service", "barber"]


class BookingServiceForm(forms.ModelForm):
    duration_minutes = forms.IntegerField(
        label="Продолжительность (минуты)",
        required=True,
        min_value=1,
        error_messages={"required": "Поле обязательно для заполнения."},
    )

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is None or price <= 0:
            raise forms.ValidationError("Цена должна быть положительным числом.")
        return price

    class Meta:
        model = BookingService
        fields = ["name", "category", "price", "duration_minutes", "is_active", "description"]
        widgets = {"description": forms.Textarea(attrs={"cols": 40, "rows": 10})}


class ProductBookingForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()
        product = cleaned_data.get("product")
        quantity = cleaned_data.get("quantity")
        if product is not None and quantity is None:
            raise forms.ValidationError("Укажите количество товара.")
        if product and quantity is not None and quantity <= 0:
            raise forms.ValidationError("Количество должно быть положительным числом.")
        if quantity and product:
            if product.amount is None:
                raise forms.ValidationError(
                    "Извините, данный товар в настоящее время недоступен для заказа."
                )
            if quantity > product.amount:
                raise forms.ValidationError("Данное количество товара недоступно для заказа.")
        return cleaned_data

    class Meta:
        model = ProductBooking
        fields = ["product", "quantity"]


ProductBookingFormSet = forms.inlineformset_factory(
    Booking,
    ProductBooking,
    form=ProductBookingForm,
    extra=3,
    fields=["product", "quantity"],
    can_delete=True,
)
