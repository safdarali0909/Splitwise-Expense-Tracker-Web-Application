from django.urls import path
from . import views
urlpatterns = [
    path('travel/', views.travel_dashboard, name='travel_dashboard'),
    path('create-trip/', views.create_trip, name='create_trip'),
    path('trip/<int:trip_id>/', views.trip_detail, name='trip_detail'),
    path('trip/<int:trip_id>/add-friend/', views.add_friend, name='add_friend'),
    path('trip/<int:trip_id>/add-expense/', views.add_expense, name='add_expense'),
]