from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Movie
from .models import ShowTime
from django.shortcuts import render, get_object_or_404
from django.shortcuts import redirect
import random
from .models import Booking
import uuid

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            messages.error(request, "User not found")
            return redirect('login')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)

            return redirect('home')  # later change to home page
        else:
            messages.error(request, "Invalid credentials")

    return render(request, 'popcorn/login.html')


def signup_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            return render(request, 'popcorn/signup.html', {
                'error': "Passwords do not match"
            })

        if User.objects.filter(email=email).exists():
            return render(request, 'popcorn/signup.html', {
                'error': "Email already registered"
            })

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name
        )
        login(request, user)
        messages.success(request, "Account created successfully")
        return redirect('home')

    return render(request, 'popcorn/signup.html')

def logout_view(request):
    logout(request)
    return render(request, 'popcorn/logout.html')

@login_required(login_url='login')
def home_view(request):
    featured_movies = Movie.objects.filter(is_featured=True)
    now_showing = Movie.objects.filter(status='now')
    coming_soon = Movie.objects.filter(status='soon')

    return render(request, 'popcorn/home.html', {
        'featured_movies': featured_movies,
        'now_showing': now_showing,
        'coming_soon': coming_soon
    })

@login_required(login_url='login')
def now_showing_view(request):
    movies = Movie.objects.filter(status='now').prefetch_related('showtimes')
    return render(request, 'popcorn/now_showing.html', {
        'movies': movies
    })

@login_required(login_url='login')
def coming_soon_view(request):
    movies = Movie.objects.filter(status='soon').order_by('release_date')

    return render(request, 'popcorn/coming_soon.html', {
        'movies': movies
    })
@login_required(login_url='login')
def book_ticket_view(request, show_id):
    show = get_object_or_404(ShowTime, id=show_id)

    return render(request, 'popcorn/book_ticket.html', {
        'show': show,
        'movie': show.movie
    })

def landing_page(request):
    return render(request, 'popcorn/landing_page.html')

@login_required(login_url='login')
def seating_view(request, show_id):
    show = get_object_or_404(ShowTime, id=show_id)
    booked_seats = show.booked_seats.split(",") if show.booked_seats else []

    return render(request, 'popcorn/seating.html', {
        'show': show,
        'movie': show.movie,
        'booked_seats': booked_seats
    })

@login_required(login_url='login')
def payment_method_view(request):
    if request.method == "POST":
        request.session['show_id'] = request.POST.get('show_id')
        request.session['movie_title'] = request.POST.get('movie_title')
        request.session['show_date'] = request.POST.get('show_date')
        request.session['show_time'] = request.POST.get('show_time')
        request.session['selected_seats'] = request.POST.get('selected_seats')
        request.session['total_amount'] = request.POST.get('total_amount')

    return render(request, 'popcorn/payment_method.html', {
        'movie_title': request.session.get('movie_title'),
        'show_date': request.session.get('show_date'),
        'show_time': request.session.get('show_time'),
        'selected_seats': request.session.get('selected_seats'),
        'total_amount': request.session.get('total_amount'),
        'ticket_count': len(request.session.get('selected_seats', '').split(','))
    })

from django.contrib.auth.models import Group

def create_customer_user(username, email, password):
    user = User.objects.create_user(username=username, email=email, password=password)
    customer_group = Group.objects.get(name='Customer')
    user.groups.add(customer_group)
    user.save()

@login_required(login_url='login')
def success_payment(request):
    show_id = request.session.get("show_id")
    selected_seats = request.session.get("selected_seats")
    total_amount = request.session.get("total_amount")

    booking = None

    if show_id and selected_seats:
        show = ShowTime.objects.get(id=show_id)
        movie = show.movie

        seats_cleaned = [s.strip() for s in selected_seats.split(",")]

        # Update booked seats
        existing = [s.strip() for s in show.booked_seats.split(",")] if show.booked_seats else []
        show.booked_seats = ",".join(set(existing + seats_cleaned))
        show.save()

        # ✅ STORE booking object
        booking = Booking.objects.create(
            user=request.user,
            movie=movie,
            show=show,
            seats=",".join(seats_cleaned),
            seat_count=len(seats_cleaned),
            amount_paid=total_amount,
            payment_mode="UPI",
            payment_status="Completed"
        )

    return render(request, 'popcorn/success_payment.html', {
        'transaction_id': booking.booking_id if booking else '',
        'total_amount': booking.amount_paid if booking else '',
        'payment_mode': booking.payment_mode if booking else '',
        'status': booking.payment_status if booking else '',
    })

@login_required(login_url='login')
def ticket_confirmation_view(request):
    booking = Booking.objects.filter(user=request.user).order_by('-created_at').first()

    if not booking:
        messages.error(request, "No booking found")
        return redirect('home')

    return render(request, 'popcorn/ticket_confirmation.html', {
        'booking': booking
    })
