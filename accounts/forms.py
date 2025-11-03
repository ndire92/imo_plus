from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from properties.models import Slider

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class SliderForm(forms.ModelForm):
    class Meta:
        model = Slider
        fields = ['image', 'title', 'subtitle', 'active']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'border rounded-lg p-2 w-full',
                'placeholder': 'Titre du slider'
            }),
            'subtitle': forms.TextInput(attrs={
                'class': 'border rounded-lg p-2 w-full',
                'placeholder': 'Sous-titre (optionnel)'
            }),
            'active': forms.CheckboxInput(attrs={
                'class': 'form-checkbox text-blue-600'
            }),
        }