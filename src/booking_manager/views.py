"""
Представления сервиса бронирования.

Каждое представление принимает HttpRequest и возвращает HttpResponse.
"""

from django.db.models.query import Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from account.models import Barber
from booking_manager.forms import BookingForm
from booking_manager.models import Booking, Comment, ProductBooking

from .data import SERVICES


def home(request):
    """Главная страница: что это за сервис и какую задачу он решает."""
    return render(request, "booking_manager/home.html")


def service_list(request):
    """Список доступных услуг."""
    return render(request, "booking_manager/services.html", {"services": SERVICES})


def specialist_list(request):
    """Список специалистов, их рейтинг и комментаррии."""
    barbers = Barber.objects.select_related("user").prefetch_related(
        Prefetch("comments", queryset=Comment.objects.select_related("client__user"))
    )
    return render(request, "booking_manager/specialists.html", {"barbers": barbers})


def booking_list(request):
    """Список бронирований, осуществленных клиентами."""
    bookings = Booking.objects.select_related("client__user", "barber__user", "booking_service")
    return render(request, "booking_manager/bookings.html", {"bookings": bookings})


def booking_new(request):
    """Страница создания нового бронирования."""
    # if this is a POST request we need to process the form data
    if request.method == "POST":
        # create a form instance and populate it with data from the request:
        form = BookingForm(request.POST)
        # check whether it's valid:
        if form.is_valid():
            booking = form.save(commit=False)
            booking.barbershop = booking.barber.barbershop
            booking.save()
            return redirect("booking_manager:bookings")
    # if a GET (or any other method) we'll create a blank form
    else:
        form = BookingForm()
    return render(
        request,
        "booking_manager/booking_new.html",
        {"form": form},
    )


def booking_detail(request, pk):
    """Страница с деталями бронирования."""
    booking = get_object_or_404(
        Booking.objects.select_related(
            "client__user", "barber__user", "booking_service"
        ).prefetch_related(
            Prefetch("product_bookings", queryset=ProductBooking.objects.select_related("product"))
        ),
        pk=pk,
    )
    return render(request, "booking_manager/booking_detail.html", {"booking": booking})
