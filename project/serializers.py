from rest_framework import serializers
from .models import *

class ListingSerializer(serializers.ModelSerializer):
    '''Serializer for the Listing model, specified which model/fields to send to the API'''
    class Meta:
        model = Listing
        fields = ['id', 'title', 'description', 'image', 'address', 'latitude', 'longitude']