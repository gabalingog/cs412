# File: project/serializers.py
# Author: Gab Alingog (galingog@bu.edu), 12/09/2026
# Description: Converts listings into JSON for the map API

from rest_framework import serializers
from .models import *

class ListingSerializer(serializers.ModelSerializer):
    '''Serializer for the Listing model, specified which model/fields to send to the API'''
    class Meta:
        model = Listing
        fields = ['id', 'title', 'description', 'image', 'address', 'latitude', 'longitude']