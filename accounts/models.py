from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin principal'),
        ('user', 'Utilisateur'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')

    @property
    def is_admin(self):
        return self.role == 'admin'

    def __str__(self):
        return self.username
