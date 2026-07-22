from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class SignupForm(UserCreationForm):
    name = forms.CharField(max_length=255, required=True)
    phone_number = forms.CharField(max_length=15, required=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'name', 'phone_number', 'password1', 'password2']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if not phone.isdigit():
            raise forms.ValidationError('Phone number must contain digits only.')
        if CustomUser.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError('This phone number is already registered.')
        return phone


class OTPVerifyForm(forms.Form):
    code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={'placeholder': 'Enter 6-digit code', 'autocomplete': 'one-time-code'}),
    )


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)


class LoginOTPRequestForm(forms.Form):
    username = forms.CharField(max_length=150)
    phone_number = forms.CharField(max_length=15)

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        phone = cleaned_data.get('phone_number')
        if username and phone:
            try:
                user = CustomUser.objects.get(username=username, phone_number=phone)
                cleaned_data['user'] = user
            except CustomUser.DoesNotExist:
                raise forms.ValidationError('No account found with that username and phone number.')
        return cleaned_data
