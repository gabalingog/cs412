# File: project/models.py
# Author: Gab Alingog (galingog@bu.edu), 12/09/2026
# Description: Data models of the application and its relationship to one another

from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Category(models.Model):
    '''Stores the category of the item listed ie. furniture'''
    name = models.TextField(blank=False)

    def __str__(self):
        '''String representation'''
        return self.name

# class Neighborhood(models.Model):
#     '''Stores the neighborhood of the item listed ie. Allston for filtering location'''
#     name = models.TextField()

class Profile(models.Model):
    '''Stores the credentials of the user'''
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='project_profile')
    first_name = models.TextField(blank=False)
    last_name = models.TextField(blank=False)
    email = models.TextField(blank=True) # blank for now to test
    phone = models.TextField(blank=True)

    def __str__(self):
        '''String representation'''
        return f'{self.first_name} {self.last_name}'

class Listing(models.Model):
    '''Stores the listing details of the item'''
    poster = models.ForeignKey(Profile, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.TextField(blank=False)
    description = models.TextField(blank=False)
    image = models.ImageField(blank=False)
    address = models.TextField(blank=False)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    date_posted = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('claimed', 'Claimed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')

    def __str__(self):
        '''String representation'''
        return f'{self.poster} posted {self.category} item {self.title} {self.description} at {self.address}'

class Claim(models.Model):
    '''Stores users who are en route to the listing and status'''
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    claimer = models.ForeignKey(Profile, on_delete=models.CASCADE)
    en_route = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = [
        ('on the way', 'On the way'),
        ('claimed', 'Claimed'),
        ('cancelled', 'Cancelled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='on the way')

    def __str__(self):
        '''String representation'''
        return f'{self.claimer} {self.status} {self.listing}'
    