from django import forms

from account.models import Barber
from booking_manager.models import Booking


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
    barber = forms.ModelChoiceField(label="Барбер", queryset=Barber.objects.all())


class BookingForm(forms.ModelForm):
    visit_time = forms.DateTimeField(
        label="Время визита",
        required=True,
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = Booking
        fields = ["name", "visit_time", "booking_service", "barber", "client"]
