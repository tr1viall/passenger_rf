from django import forms
from django.contrib.auth.models import User
from .models import Application, Review
import re

class RegistrationForm(forms.Form):
    login = forms.CharField(max_length=50)
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput)
    full_name = forms.CharField(max_length=100)
    birth_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    phone = forms.CharField(max_length=20)
    email = forms.EmailField(max_length=100)
    
    def clean_login(self):
        login = self.cleaned_data.get('login')
        if len(login) < 6:
            raise forms.ValidationError('Логин должен содержать минимум 6 символов')
        if not re.match(r'^[a-zA-Z0-9]+$', login):
            raise forms.ValidationError('Логин должен содержать только латинские буквы и цифры')
        if User.objects.filter(username=login).exists():
            raise forms.ValidationError('Пользователь с таким логином уже существует')
        return login
    
    def clean_password(self):
        password = self.cleaned_data.get('password')
        if len(password) < 8:
            raise forms.ValidationError('Пароль должен содержать минимум 8 символов')
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError('Пароли не совпадают')
        return cleaned_data

class LoginForm(forms.Form):
    login = forms.CharField(max_length=50)
    password = forms.CharField(widget=forms.PasswordInput)

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['transport_type', 'start_date', 'payment_method']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
        }

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4}),
        }