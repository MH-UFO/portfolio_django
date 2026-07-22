from django.urls import path
from .views import SignupView, VerifyOTPView, LoginView, LogoutView, LoginOTPRequestView, LoginVerifyOTPView

app_name = 'authentication'

urlpatterns = [
    path('signup/', SignupView.as_view(), name='signup'),
    path('verify/', VerifyOTPView.as_view(), name='verify_otp'),
    path('login/', LoginView.as_view(), name='login'),
    path('login/otp/', LoginOTPRequestView.as_view(), name='login_otp'),
    path('login/otp/verify/', LoginVerifyOTPView.as_view(), name='login_verify_otp'),
    path('logout/', LogoutView.as_view(), name='logout'),
]
