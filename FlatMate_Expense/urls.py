from django.urls import path
from . import views


app_name = "flatmate" 
urlpatterns = [
    path('', views.redirect_to_group, name='home_redirect'),

    # Show flatmate page for a specific group
    path('group/<int:group_id>/', views.group_home, name='home'),
]