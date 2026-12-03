from django.shortcuts import render
from django.views.generic import TemplateView, ListView, DetailView
from .models import *

# Create your views here.
class ListingView(ListView):
    model = Listing
    template_name = 'project/listings.html'
    context_object_name = 'listings'

    def get_queryset(self):
        available = Listing.objects.filter(status='available')
        category = self.request.GET.get('category')

        if category: #exists
            available = available.filter(category=category)
        return available

class ListingDetailView(DetailView):
    model = Listing
    template_name = 'project/listing_detail.html'
    context_object_name = 'listing'