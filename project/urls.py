# File: project/urls.py
# Author: Gab Alingog (galingog@bu.edu), 12/09/2026
# Description: URL patterns for website navigation

from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('listings', ListingView.as_view(), name='listings'),
    path('listing/<int:pk>', ListingDetailView.as_view(), name='listing_detail'),
    path('listing/create_listing', CreateListingView.as_view(), name='create_listing'),
    path('listing/<int:pk>/update', UpdateListingView.as_view(), name='update_listing'),
    path('listing/<int:pk>/delete', DeleteListingView.as_view(), name='delete_listing'),
    path('listing/<int:pk>/directions', CreateClaimView.as_view(), name='directions'),
    path('claim/<int:pk>/update', UpdateClaimView.as_view(), name='update_claim'),
    path('api/listings', ListingAPIView.as_view(), name='api_listings'),
    path('map', MapView.as_view(), name='map'),
    path('login/', auth_views.LoginView.as_view(template_name='project/login.html'), name='project_login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='project_logout'),
    path('category/create', CreateCategoryView.as_view(), name='create_category'),
    path('profile', ProfileView.as_view(), name='user_profile'),
    path('leaderboard', LeaderboardView.as_view(), name='leaderboard'),
    path('create_account/', CreateAccountView.as_view(), name='create_account'),
]