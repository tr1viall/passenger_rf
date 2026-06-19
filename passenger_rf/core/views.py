from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import models
from .forms import RegistrationForm, LoginForm, ApplicationForm, ReviewForm
from .models import Application, Review, Profile

def register(request):
    if request.user.is_authenticated:
        return redirect('profile')
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['login'],
                password=form.cleaned_data['password']
            )
            
            Profile.objects.create(
                user=user,
                full_name=form.cleaned_data['full_name'],
                birth_date=form.cleaned_data['birth_date'],
                phone=form.cleaned_data['phone'],
                email=form.cleaned_data['email']
            )
            
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('login')
    else:
        form = RegistrationForm()
    
    return render(request, 'register.html', {'form': form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect('profile')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['login']
            password = form.cleaned_data['password']
            
            if username == 'Admin26' and password == 'Demo20':
                if not User.objects.filter(username='Admin26').exists():
                    User.objects.create_superuser('Admin26', 'admin@passenger.rf', 'Demo20')
                user = authenticate(request, username='Admin26', password='Demo20')
                if user:
                    login(request, user)
                    return redirect('admin_panel')
            
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect('profile')
            else:
                messages.error(request, 'Неверный логин или пароль')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def profile(request):
    applications = request.user.applications.all().order_by('-created_at')
    reviews = request.user.reviews.all()
    
    can_review = False
    for app in applications.filter(status='Обучение завершено'):
        if not Review.objects.filter(application=app, user=request.user).exists():
            can_review = True
            break
    
    if request.method == 'POST' and 'review_submit' in request.POST:
        app_id = request.POST.get('application_id')
        text = request.POST.get('text')
        if app_id and text:
            application = get_object_or_404(Application, id=app_id, user=request.user)
            if application.status == 'Обучение завершено':
                Review.objects.create(
                    user=request.user,
                    application=application,
                    text=text
                )
                messages.success(request, 'Отзыв добавлен!')
                return redirect('profile')
    
    return render(request, 'profile.html', {
        'applications': applications,
        'reviews': reviews,
        'can_review': can_review,
    })

@login_required
def create_application(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, 'Заявка создана!')
            return redirect('profile')
    else:
        form = ApplicationForm()
    
    return render(request, 'application.html', {'form': form})

@login_required
def admin_panel(request):
    if not request.user.is_superuser:
        messages.error(request, 'Доступ запрещен')
        return redirect('profile')
    
    applications = Application.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    search = request.GET.get('search')
    if search:
        applications = applications.filter(
            models.Q(user__profile__full_name__icontains=search) |
            models.Q(user__username__icontains=search)
        )
    
    if request.method == 'POST':
        app_id = request.POST.get('application_id')
        new_status = request.POST.get('status')
        if app_id and new_status:
            app = get_object_or_404(Application, id=app_id)
            app.status = new_status
            app.save()
            messages.success(request, f'Статус заявки #{app_id} изменен')
            return redirect('admin_panel')
    
    paginator = Paginator(applications, 5)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    
    stats = {
        'total': Application.objects.count(),
        'new': Application.objects.filter(status='Новая').count(),
        'in_progress': Application.objects.filter(status='Идет обучение').count(),
        'completed': Application.objects.filter(status='Обучение завершено').count(),
    }
    
    return render(request, 'admin_panel.html', {
        'page_obj': page_obj,
        'stats': stats,
        'current_status': status_filter,
        'search': search,
    })