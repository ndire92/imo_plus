# accounts/urls.py
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.signup_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Sliders gérés par le propriétaire connecté
    path('sliders/', views.slider_list, name='slider_list'),
    path('sliders/add/', views.slider_add, name='slider_add'),
    path('sliders/<int:pk>/edit/', views.slider_edit, name='slider_edit'),
    path('sliders/<int:pk>/delete/', views.slider_delete, name='slider_delete'),
]
