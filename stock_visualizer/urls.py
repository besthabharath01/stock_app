from django.urls import path
from django.urls import path
from . import views
from .views import stock_visualizer
from .views_auth import register_view, login_view, logout_view

app_name = 'stock_visualizer'

urlpatterns = [
    path('', views.stock_visualizer, name='stock_visualizer'),
    path('', stock_visualizer, name='stock_home'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    
]


