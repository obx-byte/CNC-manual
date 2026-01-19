from django.urls import path
from .views import convert_base64_to_mp3

urlpatterns = [
    path("convert/", convert_base64_to_mp3, name="convert_base64_to_mp3"),
]
