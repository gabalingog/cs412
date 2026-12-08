from django.urls import path
from django.conf import settings
from .views import *

urlpatterns = [
    path('listings', ListingView.as_view(), name='listings'),
    path('listing/<int:pk>', ListingDetailView.as_view(), name='listing_detail'),
    path('listing/create_listing', CreateListingView.as_view(), name='create_listing'),
]