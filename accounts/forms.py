from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CustomUser(UserCreationForm):
    username = forms.CharField(
        label="نام کاربری",
        help_text="برای ورود به سیستم نام کاربری خود را وارد کنید"
    )
    password1 = forms.CharField(
        label="گذرواژه",
        widget=forms.PasswordInput,
        help_text="گذرواژه خود را وارد کنید"
    )
    password2 = forms.CharField(
        label="تکرار گذرواژه",
        widget=forms.PasswordInput,
        help_text="گذرواژه خود را دوباره وارد کنید"
    )

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']
