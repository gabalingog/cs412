# File: project/admin.py
# Author: Gab Alingog (galingog@bu.edu), 12/09/2026
# Description: Registers the models

from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Category)
admin.site.register(Profile)
admin.site.register(Listing)
admin.site.register(Claim)