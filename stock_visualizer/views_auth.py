from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout, authenticate

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('stock_visualizer:stock_home')
    else:
        form = UserCreationForm()
    return render(request, 'stock_visualizer/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('stock_visualizer:stock_home')
    else:
        form = AuthenticationForm()
    return render(request, 'stock_visualizer/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('stock_visualizer:login')
