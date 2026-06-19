from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=100)
    birth_date = models.DateField()
    phone = models.CharField(max_length=20)
    email = models.EmailField(max_length=100)
    
    def __str__(self):
        return self.full_name

class Application(models.Model):
    TRANSPORT_CHOICES = [
        ('автобус', 'Автобус'),
        ('электробус', 'Электробус'),
        ('трамвай', 'Трамвай'),
    ]
    
    PAYMENT_CHOICES = [
        ('наличные', 'Наличные'),
        ('банковская карта', 'Банковская карта'),
        ('онлайн перевод', 'Онлайн перевод'),
    ]
    
    STATUS_CHOICES = [
        ('Новая', 'Новая'),
        ('Идет обучение', 'Идет обучение'),
        ('Обучение завершено', 'Обучение завершено'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    transport_type = models.CharField(max_length=50, choices=TRANSPORT_CHOICES)
    start_date = models.DateField()
    payment_method = models.CharField(max_length=50, choices=PAYMENT_CHOICES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Новая')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Заявка #{self.id} - {self.user.username}"

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='reviews')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Отзыв от {self.user.username}"