from django.urls import path
from . import views


urlpatterns = [

    path('', views.landing_page, name='landing_page'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('home/', views.home_view, name='home'),
    path('now-showing/', views.now_showing_view, name='now_showing'),
    path('coming-soon/', views.coming_soon_view, name='coming_soon'),
    path('logout/', views.logout_view, name='logout'),
    path('book-ticket/<int:show_id>/', views.book_ticket_view, name='book_ticket'),
    path('seating/<int:show_id>/', views.seating_view, name='seating'),
    path('payment-method/', views.payment_method_view, name='payment_method'),
    path('payment/success/', views.success_payment, name='success_payment'),
    path('ticket-confirmation/', views.ticket_confirmation_view, name='ticket_confirmation'),
 ]