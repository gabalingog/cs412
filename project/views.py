from django.shortcuts import render
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import *
from .forms import *
import requests
from django.urls import reverse

# Create your views here.
def coordinates(address):
    '''Connected to OpenStreetMap API to geocode the address'''
    try:
        response = requests.get(
            'https://nominatim.openstreetmap.org/search',
            params = {'q': address + ', Boston, MA', 'format': 'json', 'limit': 1},
            headers = {'User-Agent': 'curb-alert'},
            timeout = 5,
        )
        results = response.json() # returns empty if none was found
        if results: # exists
            return float(results[0]['lat']), float(results[0]['lon']) # longitude, latitude
    except requests.RequestException:
        pass # no pin created
    return None, None # fallback

class ListingView(ListView):
    model = Listing
    template_name = 'project/listings.html'
    context_object_name = 'listings'

    def get_queryset(self):
        available = Listing.objects.filter(status='available')
        # available = Listing.objects.all()
        category = self.request.GET.get('category')

        if category: #exists
            available = available.filter(category=category)

        # search
        q = self.request.GET.get('q')
        if q:
            available = available.filter(title__icontains=q)
        return available
    
    def get_context_data(self, **kwargs):
        '''Data for filtering'''
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        # user selected filtering
        context['sel_category'] = self.request.GET.get('category', '')
        context['sel_q'] = self.request.GET.get('q', '')
        return context

class ListingDetailView(DetailView):
    model = Listing
    template_name = 'project/listing_detail.html'
    context_object_name = 'listing'

    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        # every claim for the listing
        context['claims'] = Claim.objects.filter(listing=self.object)
        # count the 'on the way' status
        context['on_the_way'] = Claim.objects.filter(listing=self.object, status='on the way').count()
        return context

class CreateListingView(CreateView):
    '''Creates a new listing with a form and saves the listing with map coordinates'''
    form_class = CreateListingForm
    template_name = 'project/create_listing_form.html'

    def form_valid(self, form):
        '''Converts the user inputted address into coordinates for the map'''
        form.instance.latitude, form.instance.longitude = coordinates(form.instance.address)
        return super().form_valid(form) # saves
    
    def get_success_url(self):
        '''Redirect to the page of new listing'''
        return reverse('listing_detail', kwargs={'pk':self.object.pk})

class UpdateListingView(UpdateView):
    '''Update an existing listing'''
    model = Listing
    form_class = UpdateListingForm
    template_name = 'project/update_listing_form.html'

    # same as CreateListingView
    def form_valid(self, form):
        '''Converts the user inputted address into coordinates for the map'''
        form.instance.latitude, form.instance.longitude = coordinates(form.instance.address)
        return super().form_valid(form) # saves
    
    def get_success_url(self):
        '''Redirect to the page of new listing'''
        return reverse('listing_detail', kwargs={'pk':self.object.pk})