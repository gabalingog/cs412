# File: project/forms.py
# Author: Gab Alingog (galingog@bu.edu), 12/09/2026
# Description: Forms connected to views.py and the fields it can access

from django import forms
from .models import *
from django.contrib.auth.forms import UserCreationForm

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

class CreateAccountForm(UserCreationForm):
    '''Create a new account for the website'''
    first_name = forms.CharField()
    last_name = forms.CharField()
    email = forms.EmailField(required=False)

    field_order = ['first_name', 'last_name', 'email', 'username', 'password1', 'password2']