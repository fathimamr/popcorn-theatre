from django.contrib import admin
from .models import Movie, ShowTime
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Booking

class CustomUserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'is_staff', 'is_superuser')
    list_filter = ('is_staff', 'is_superuser', 'groups')
    search_fields = ('username', 'email')
    ordering = ('username',)

# Unregister default User admin
admin.site.unregister(User)

# Register customized User admin
admin.site.register(User, CustomUserAdmin)

class ShowTimeInline(admin.TabularInline):
    model = ShowTime
    extra = 1



@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'is_featured')
    list_filter = ('status', 'is_featured')
    search_fields = ('title',)
    inlines = [ShowTimeInline]

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'booking_id',
        'movie',
        'user',
        'seat_count',
        'amount_paid',
        'payment_mode',
        'created_at'
    )

    list_filter = ('movie', 'payment_mode', 'created_at')
    search_fields = ('booking_id', 'user__username', 'movie__title')