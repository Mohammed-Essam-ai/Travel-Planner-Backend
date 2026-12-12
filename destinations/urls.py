from django.urls import path
from .views import *

urlpatterns=[
    path("", home, name="home"),
    path('places/', PlaceListView.as_view(), name='places-list'), # GET
    path('places/top/',TopPlaceListView.as_view()), # GET
    path('places/<int:place_id>',get_place), # GET
    path('options/',get_options), # GET
    path('favourites/', favourite_places, name='favourite-places'), # GET
    path('favourites/<int:place_id>/', favourite_places, name='favourite-place'), # POST, DELETE
    path('recommendations/',get_recommendations),# POST
    path('trip/',get_trip), #POST
    path('countries/',get_countries), # GET
    path('interests/',get_interests),# GET
]
