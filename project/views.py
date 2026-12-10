# File: project/views.py
# Author: Gab Alingog (galingog@bu.edu), 12/09/2026
# Description: Views for the application pages and API

from django.shortcuts import render
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import *
from .forms import *
import requests
from django.urls import reverse
from urllib.parse import quote # to parse addresses with spaces
from rest_framework import generics
from .serializers import *
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login

# Create your views here.
def coordinates(address):
    '''Connected to OpenStreetMap API to geocode the address'''
    try:
        response = requests.get(
            'https://nominatim.openstreetmap.org/search',
            params = {'q': address, 'format': 'json', 'limit': 1},
            headers = {'User-Agent': 'curb-alert'},
            timeout = 5,
        )
        results = response.json() # returns empty if none was found
        if results: # exists
            return float(results[0]['lat']), float(results[0]['lon']) # longitude, latitude
    except requests.RequestException:
        pass # no pin created
    return None, None # fallback

class ProjectLoginRequiredMixin(LoginRequiredMixin):
    '''Restricts pages to only logged in users, redirects guests to login page'''

    def get_login_url(self):
        '''Redirects back to the login page if user isn't logged in'''
        return reverse('project_login')

class ListingView(ListView):
    '''Displays all the available listings'''
    model = Listing
    template_name = 'project/listings.html'
    context_object_name = 'listings'
    paginate_by = 10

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
    '''Displays the details of one listing'''
    model = Listing
    template_name = 'project/listing_detail.html'
    context_object_name = 'listing'

    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        # every claim for the listing
        context['claims'] = Claim.objects.filter(listing=self.object)
        # count the 'on the way' status
        context['on_the_way'] = Claim.objects.filter(listing=self.object, status='on the way').count()
        context['already_on_the_way'] = False
        # prevents users from "claiming" an item more than once
        if self.request.user.is_authenticated:
            mine = Claim.objects.filter(listing = self.object, claimer = self.request.user.project_profile, status = 'on the way')
            if mine.count() > 0:
                context['already_on_the_way'] = True
        return context

class CreateListingView(ProjectLoginRequiredMixin, CreateView):
    '''Creates a new listing with a form and saves the listing with map coordinates'''
    form_class = CreateListingForm
    template_name = 'project/create_listing_form.html'

    def form_valid(self, form):
        '''Converts the user inputted address into coordinates for the map'''
        form.instance.poster = self.request.user.project_profile
        # Creates the latitude and longitude from the inputted address using OpenStreetMap
        form.instance.latitude, form.instance.longitude = coordinates(form.instance.address)
        return super().form_valid(form) # saves
    
    def get_success_url(self):
        '''Redirect to the page of new listing'''
        return reverse('listing_detail', kwargs={'pk':self.object.pk})

class UpdateListingView(ProjectLoginRequiredMixin, UpdateView):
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
    
    def get_queryset(self):
        '''Only listings by the user can be edited'''
        return Listing.objects.filter(poster = self.request.user.project_profile)

class DeleteListingView(ProjectLoginRequiredMixin, DeleteView):
    '''Delete an existing listing and its claims'''
    model = Listing
    template_name = 'project/delete_listing_form.html'
    context_object_name = 'listing'

    def get_success_url(self):
        '''Redirect to listings page after deleting'''
        return reverse('listings')
    
    def get_queryset(self):
        '''Only listings by the user can be deleted'''
        return Listing.objects.filter(poster = self.request.user.project_profile)

class CreateClaimView(ProjectLoginRequiredMixin, CreateView):
    '''User changes the status and gets the directions to the listing address'''
    form_class = CreateClaimForm
    template_name = 'project/create_claim_form.html'

    def get_context_data(self, **kwargs):
        '''Finds the listing'''
        context = super().get_context_data(**kwargs)
        context['listing'] = Listing.objects.get(pk = self.kwargs['pk'])
        return context
    
    def form_valid(self, form):
        '''Saves the listing to the claim'''
        form.instance.listing = Listing.objects.get(pk = self.kwargs['pk'])
        form.instance.claimer = self.request.user.project_profile
        return super().form_valid(form)
    
    def get_success_url(self):
        '''Redirects to the directions for the listing address'''
        listing = Listing.objects.get(pk = self.kwargs['pk'])
        # Google maps link for searching current location to another
        # quote() parses the addresses to place into a URL
        return 'https://www.google.com/maps/dir/?api=1&destination=' + quote(listing.address)

class UpdateClaimView(ProjectLoginRequiredMixin, UpdateView):
    '''Update an existing claim's status'''
    model = Claim
    form_class = UpdateClaimForm
    template_name = 'project/update_claim_form.html'

    def form_valid(self, form):
        '''Updates also the listing if successful claim; listing unavailable and vice versa if cancelled'''
        listing = form.instance.listing
        # If claimed, listing is claimed
        if form.instance.status == 'claimed':
            listing = form.instance.listing
            listing.status = 'claimed'
            listing.save()
        # If cancelled, listing is back to being available
        elif form.instance.status == 'cancelled':
            listing.status = 'available'
            listing.save()
        return super().form_valid(form) # saves the claim
    
    def get_success_url(self):
        '''Redirect to the listing detail'''
        return reverse('listing_detail', kwargs={'pk': self.object.listing.pk})
    
    def get_queryset(self):
        '''Only claims by the user can be edited'''
        return Claim.objects.filter(claimer = self.request.user.project_profile)
    
class ListingAPIView(generics.ListAPIView):
    '''API returns the listings with map location'''
    serializer_class = ListingSerializer
    pagination_class = None # needs everything

    def get_queryset(self):
        '''Only available listings with latitudes per category'''
        listings = Listing.objects.filter(status = 'available', latitude__isnull = False)
        category = self.request.query_params.get('category')
        if category:
            listings = listings.filter(category = category)
        return listings

class MapView(ProjectLoginRequiredMixin, TemplateView):
    '''Creates the map and takes pins from the API for the listings'''
    template_name = 'project/map.html'
    
    def get_context_data(self, **kwargs):
        '''Filters the data for a specific category'''
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all() # filter
        return context
    
class CreateCategoryView(ProjectLoginRequiredMixin, CreateView):
    '''Create a new category for a listing'''
    form_class = CreateCategoryForm
    template_name = 'project/create_category_form.html'

    def get_success_url(self):
        '''Redirect to the create listing form'''
        return reverse('create_listing')

class ProfileView(ProjectLoginRequiredMixin, TemplateView):
    '''Profile section for the user with listings and claims'''
    template_name = 'project/profile.html'

    def get_context_data(self, **kwargs):
        '''Data that is associated to the profile'''
        context = super().get_context_data(**kwargs)
        profile = self.request.user.project_profile
        context['profile'] = profile
        context['user_listings'] = Listing.objects.filter(poster = profile)
        context['user_claims'] = Claim.objects.filter(claimer = profile)
        return context

class LeaderboardView(ProjectLoginRequiredMixin, TemplateView):
    '''Leaderboard of top posters and top claimers report'''
    template_name = 'project/leaderboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        posters = []
        claimers = []

        for profile in Profile.objects.all():
            posted = Listing.objects.filter(poster = profile).count()
            claimed = Claim.objects.filter(claimer = profile, status = 'claimed').count()
            if posted > 0: # skip people who don't have any
                posters.append({'profile': profile, 'total': posted})
            if claimed > 0:
                claimers.append({'profile': profile, 'total': claimed})
        
        # sort descending order
        posters.sort(key=lambda x: x['total'], reverse=True)
        claimers.sort(key=lambda x: x['total'], reverse=True)
        # top 5
        context['top_posters'] = posters[:5]
        context['top_claimers'] = claimers[:5]
        return context

class HomeView(TemplateView):
    '''Homepage of the application'''
    template_name = 'project/home.html'

    def get_context_data(self, **kwargs):
        '''Breakdown statistics of the website data'''
        context = super().get_context_data(**kwargs)
        context['latest'] = Listing.objects.filter(status='available').order_by('-date_posted')[:3]
        context['claimed'] = Listing.objects.filter(status='claimed').count()
        context['available'] = Listing.objects.filter(status='available').count()
        return context

class CreateAccountView(CreateView):
    '''Create a new user and its profile, then login the user'''
    form_class = CreateAccountForm
    template_name = 'project/create_account_form.html'

    def form_valid(self, form):
        '''Creates a profile and logs the user in'''
        response =  super().form_valid(form)
        Profile.objects.create( # creates a profile with the credentials
            user = self.object,
            first_name=form.cleaned_data['first_name'],
            last_name=form.cleaned_data['last_name'],
            email=form.cleaned_data['email'],
        )
        login(self.request, self.object) # login user
        return response

    def get_success_url(self):
        '''After successful creation, redirects to the home page'''
        return reverse('home')