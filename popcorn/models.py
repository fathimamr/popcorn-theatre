from django.db import models
from django.contrib.auth.models import User
import uuid


class Movie(models.Model):
    STATUS_CHOICES = [
        ('now', 'Now Showing'),
        ('soon', 'Coming Soon'),
    ]

    title = models.CharField(max_length=200)

    description = models.TextField(
        blank=True,
        help_text="Shown in the home page hero section and movie details"
    )

    genre = models.CharField(
        max_length=100,
        blank=True
    )

    duration = models.CharField(
        max_length=50,
        blank=True,
        help_text="Example: 2h 15m"
    )

    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        null=True,
        blank=True
    )

    poster = models.URLField(
        help_text="Poster image URL"
    )

    release_date = models.DateField(
        null=True,
        blank=True,
        help_text="Required for Coming Soon movies"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES
    )

    is_featured = models.BooleanField(
        default=False,
        help_text="Mark only ONE movie as featured (Home hero section)"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class ShowTime(models.Model):
    SHOW_CATEGORIES = [
        ('Morning Show', 'Morning Show'),
        ('First Show', 'First Show'),
        ('Second Show', 'Second Show'),
        ('Evening Show', 'Evening Show'),
    ]

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='showtimes'
    )

    category = models.CharField(
        max_length=50,
        choices=SHOW_CATEGORIES
    )

    time = models.CharField(
        max_length=20,
        help_text="Example: 10:00 AM"
    )

    show_date = models.DateField()

    booked_seats = models.TextField(blank=True)

    def __str__(self):
        return f"{self.movie.title} - {self.category} - {self.time}"

class Booking(models.Model):
    booking_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE
    )

    show = models.ForeignKey(
        ShowTime,
        on_delete=models.CASCADE
    )

    seats = models.CharField(max_length=100)   # "B1,B2,B3"
    seat_count = models.PositiveIntegerField()
    amount_paid = models.DecimalField(max_digits=8, decimal_places=2)

    payment_mode = models.CharField(max_length=50, default="UPI")
    payment_status = models.CharField(max_length=20, default="Completed")

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.booking_id:
            self.booking_id = "TKT-" + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.booking_id} - {self.user.username}"