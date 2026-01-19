"""
URL configuration for the Accounts app.
Defines URL patterns for account-related views such as logout.
"""

from django.urls import path
from . import views

urlpatterns = [
    path("logout", views.SignOut, name="logout"),
]
