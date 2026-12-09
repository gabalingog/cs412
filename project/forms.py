from django import forms
from .models import *

class CreateListingForm(forms.ModelForm):
    '''Create a new listing and/or a new category'''
    class Meta:
        model = Listing
        fields = ['category', 'title', 'description', 'image', 'address']

class UpdateListingForm(forms.ModelForm):
    '''Update an existing listing'''
    class Meta:
        model = Listing
        fields = ['category', 'title', 'description', 'image', 'address', 'status']

class CreateClaimForm(forms.ModelForm):
    '''Create a new claim to a listing'''
    class Meta:
        model = Claim
        fields = []

class UpdateClaimForm(forms.ModelForm):
    '''Update an existing claim'''
    class Meta:
        model = Claim
        fields = ['status']

class CreateCategoryForm(forms.ModelForm):
    '''Create a new category for items'''
    class Meta:
        model = Category
        fields = ['name']