from django import forms

from account.models import Barber
from booking_manager.models import Booking


class CommentForm(forms.Form):
    barber = forms.ModelChoiceField(Barber.objects.all())
    rating = forms.IntegerField(
        widget=forms.NumberInput(attrs={"min": 1, "max": 5}),
        min_value=1,
        max_value=5,
    )
    text = forms.CharField(widget=forms.Textarea)


class BookingForm(forms.ModelForm):
    visit_time = forms.DateTimeField(
        required=True,
        label="Время визита",
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = Booking
        fields = ["name", "visit_time", "booking_service", "barber"]
