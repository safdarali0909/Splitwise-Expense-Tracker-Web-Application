from  Home import views 
from django.urls import path

urlpatterns = [
    path('', views.index, name='index'),
    path("personal/", views.Personal, name='personal'),
    path("overview/", views.Overview, name='overview'),
]
