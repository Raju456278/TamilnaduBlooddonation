from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy

from .forms import AdminAuthenticationForm, RegisterForm, UserProfileForm
from .models import UserProfile


class CustomLoginView(LoginView):
	template_name = 'accounts/login.html'
	next_page = reverse_lazy('dashboard:home')


class AdminLoginView(LoginView):
	template_name = 'accounts/login.html'
	form_class = AdminAuthenticationForm
	next_page = reverse_lazy('dashboard:admin_dashboard')


def logout_view(request):
	logout(request)
	return render(request, 'accounts/logout.html')


def register(request):
	form = RegisterForm(request.POST or None, request.FILES or None)
	if request.method == 'POST' and form.is_valid():
		user = form.save()
		# Create or update user profile with profile picture
		profile, created = UserProfile.objects.get_or_create(user=user)
		profile.phone_number = form.cleaned_data['phone_number']
		if 'profile_picture' in request.FILES:
			profile.profile_picture = request.FILES['profile_picture']
		profile.save()
		login(request, user)
		return redirect('dashboard:home')
	return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
	profile, created = UserProfile.objects.get_or_create(user=request.user)
	
	if request.method == 'POST':
		form = UserProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
		if form.is_valid():
			form.save()
			return redirect('accounts:profile')
	else:
		form = UserProfileForm(instance=profile, user=request.user)
	
	return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})
