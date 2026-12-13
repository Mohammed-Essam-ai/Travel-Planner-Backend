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
    path('make-trip/',make_trip), #POST
    path('save-trip/',save_trip),
    path('get-trips/',get_user_trips,name='get_user_trips'),
    path('get-trip/<int:trip_id>/',get_trip_details,name='get_trip_details'),
    path('places/<int:place_id>/feedback/',place_feedback,name='place-feedback'), # GET, POST
    path('countries/',get_countries), # GET
    path('interests/',get_interests),# GET
]
