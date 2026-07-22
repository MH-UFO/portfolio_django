import random
from django.utils import timezone
from datetime import timedelta
from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from .models import OTP, CustomUser
from .forms import SignupForm, OTPVerifyForm, LoginForm, LoginOTPRequestForm
from .utils import send_otp_sms


class SignupView(View):
    template_name = 'authentication/signup.html'

    def get(self, request):
        form = SignupForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = SignupForm(request.POST)
        if form.is_valid():
            request.session['pending_user'] = {
                'username': form.cleaned_data['username'],
                'name': form.cleaned_data['name'],
                'phone_number': form.cleaned_data['phone_number'],
                'password': form.cleaned_data['password1'],
            }
            _send_otp(form.cleaned_data['phone_number'])
            return redirect('authentication:verify_otp')
        return render(request, self.template_name, {'form': form})


class VerifyOTPView(View):
    template_name = 'authentication/verify_otp.html'

    def get(self, request):
        if 'pending_user' not in request.session:
            return redirect('authentication:signup')
        form = OTPVerifyForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        if 'pending_user' not in request.session:
            return redirect('authentication:signup')

        form = OTPVerifyForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form})

        pending = request.session['pending_user']
        phone = pending['phone_number']
        entered_code = form.cleaned_data['code']

        try:
            otp = OTP.objects.filter(
                phone_number=phone,
                is_verified=False,
            ).latest('created_at')
        except OTP.DoesNotExist:
            messages.error(request, 'No OTP found. Please sign up again.')
            return redirect('authentication:signup')

        if not otp.can_verify():
            messages.error(request, 'OTP expired or max attempts reached. Please sign up again.')
            del request.session['pending_user']
            return redirect('authentication:signup')

        otp.attempts += 1
        otp.save()

        if not otp.check_code(entered_code):
            remaining = otp.max_attempts - otp.attempts
            messages.error(request, f'Wrong code. {remaining} attempt(s) left.')
            return render(request, self.template_name, {'form': form})

        otp.is_verified = True
        otp.save()

        user = CustomUser.objects.create_user(
            username=pending['username'],
            phone_number=pending['phone_number'],
            password=pending['password'],
            name=pending['name'],
        )

        del request.session['pending_user']
        login(request, user)
        ## why????????????????????????????????
        messages.success(request, 'Account created successfully. Welcome!')
        return redirect('blog:my_blogs')


class LoginView(View):
    template_name = 'authentication/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('blog:my_blogs')
        form = LoginForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'], 
            )
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'blog:my_blogs')
                return redirect(next_url)
            messages.error(request, 'Invalid username or password.')
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    def post(self, request):
        logout(request)
        return redirect('home')


def _send_otp(phone_number):
    code = str(random.randint(100000, 999999))
    expires_at = timezone.now() + timedelta(minutes=2)
    OTP.objects.filter(phone_number=phone_number, is_verified=False).delete()
    OTP.objects.create(phone_number=phone_number, code=code, expires_at=expires_at)
    send_otp_sms(phone_number, code)


class LoginOTPRequestView(View):
    template_name = 'authentication/login_otp_request.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('blog:my_blogs')
        return render(request, self.template_name, {'form': LoginOTPRequestForm()})

    def post(self, request):
        form = LoginOTPRequestForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            request.session['otp_login_user_id'] = user.pk
            _send_otp(user.phone_number)
            return redirect('authentication:login_verify_otp')
        return render(request, self.template_name, {'form': form})


class LoginVerifyOTPView(View):
    template_name = 'authentication/login_verify_otp.html'

    def get(self, request):
        if 'otp_login_user_id' not in request.session:
            return redirect('authentication:login_otp')
        return render(request, self.template_name, {'form': OTPVerifyForm()})

    def post(self, request):
        if 'otp_login_user_id' not in request.session:
            return redirect('authentication:login_otp')

        form = OTPVerifyForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form})

        user_id = request.session['otp_login_user_id']
        try:
            user = CustomUser.objects.get(pk=user_id)
        except CustomUser.DoesNotExist:
            messages.error(request, 'Session expired. Please try again.')
            return redirect('authentication:login_otp')

        try:
            otp = OTP.objects.filter(phone_number=user.phone_number, is_verified=False).latest('created_at')
        except OTP.DoesNotExist:
            messages.error(request, 'No OTP found. Please try again.')
            return redirect('authentication:login_otp')

        if not otp.can_verify():
            messages.error(request, 'OTP expired or max attempts reached. Please try again.')
            del request.session['otp_login_user_id']
            return redirect('authentication:login_otp')

        otp.attempts += 1
        otp.save()

        if not otp.check_code(form.cleaned_data['code']):
            remaining = otp.max_attempts - otp.attempts
            messages.error(request, f'Wrong code. {remaining} attempt(s) left.')
            return render(request, self.template_name, {'form': form})

        otp.is_verified = True
        otp.save()
        del request.session['otp_login_user_id']

        login(request, user)
        next_url = request.GET.get('next', 'blog:my_blogs')
        return redirect(next_url)
