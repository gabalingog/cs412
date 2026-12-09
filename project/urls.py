from django.urls import path
from django.conf import settings
from .views import *

urlpatterns = [
    path('listings', ListingView.as_view(), name='listings'),
    path('listing/<int:pk>', ListingDetailView.as_view(), name='listing_detail'),
    path('listing/create_listing', CreateListingView.as_view(), name='create_listing'),
    path('listing/<int:pk>/update', UpdateListingView.as_view(), name='update_listing'),
    path('listing/<int:pk>/delete', DeleteListingView.as_view(), name='delete_listing'),
    path('listing/<int:pk>/directions', CreateClaimView.as_view(), name='directions'),
    path('claim/<int:pk>/update', UpdateClaimView.as_view(), name='update_claim'),
    path('api/listings', ListingAPIView.as_view(), name='api_listings'),
]