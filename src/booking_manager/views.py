"""
Представления сервиса бронирования.

Каждое представление принимает HttpRequest и возвращает HttpResponse.
"""

from django.contrib.auth.decorators import login_required
from django.db.models.query import Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from account.models import Barber
from booking_manager.forms import BookingForm, CommentForm, ProductBookingFormSet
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


@login_required
def booking_new(request):
    """Страница создания нового бронирования."""
    if not hasattr(request.user, "client"):
        return redirect("booking_manager:home")
    # if this is a POST request we need to process the form data
    if request.method == "POST":
        # create a form instance and populate it with data from the request:
        form = BookingForm(request.POST)
        formset = ProductBookingFormSet(request.POST)
        # check whether it's valid:
        if form.is_valid() and formset.is_valid():
            booking = form.save(commit=False)
            booking.barbershop = booking.barber.barbershop
            booking.client = request.user.client
            booking.save()
            formset.instance = booking
            objects = formset.save(commit=False)
            for obj in objects:
                obj.total_price = obj.product.price * obj.quantity
                obj.save()
            return redirect("booking_manager:bookings")
    # if a GET (or any other method) we'll create a blank form
    else:
        form = BookingForm()
        formset = ProductBookingFormSet()
    return render(
        request,
        "booking_manager/booking_new.html",
        {"form": form, "formset": formset},
    )


@login_required
def booking_detail(request, pk):
    """Страница с деталями бронирования."""
    if not hasattr(request.user, "client"):
        return redirect("booking_manager:home")
    # if this is a POST request we need to process the form data
    booking = get_object_or_404(
        Booking.objects.select_related(
            "client__user", "barber__user", "booking_service"
        ).prefetch_related(
            Prefetch("product_bookings", queryset=ProductBooking.objects.select_related("product"))
        ),
        pk=pk,
    )
    if request.method == "POST":
        if hasattr(booking, "comment"):
            return redirect("booking_manager:booking_detail", pk=booking.pk)
        # create a form instance and populate it with data from the request:
        form = CommentForm(request.POST)
        # check whether it's valid:
        if form.is_valid():
            Comment.objects.create(
                booking=booking,
                text=form.cleaned_data["text"],
                client=request.user.client,
                rating=form.cleaned_data["rating"],
                barber=booking.barber,
            )
            return redirect("booking_manager:booking_detail", pk=booking.pk)
    else:
        form = CommentForm()
    return render(
        request, "booking_manager/booking_detail.html", {"booking": booking, "form": form}
    )
