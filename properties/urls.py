# properties/urls.py
from django.urls import path
from . import views

app_name = 'properties'

urlpatterns = [
    path('', views.property_list, name='property_list'),
    path('add/', views.property_create, name='property_add'),
    path('<int:pk>/', views.property_detail, name='property_detail'),
    path('<int:pk>/edit/', views.property_edit, name='property_edit'),
    path('<int:pk>/delete/', views.property_delete, name='property_delete'),
    path('<int:pk>/contact/', views.contact_agent, name='contact_agent'),
    path('image/<int:pk>/delete/', views.delete_image, name='delete_image'),
    path('estimation/', views.estimation, name='estimation'),
    path('construction/', views.construction, name='construction'),
    path('conseils-juridiques/', views.conseils_juridiques, name='conseils_juridiques'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]
