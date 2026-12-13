from django.urls import path
from django.contrib.auth import views as auth_views
from django.urls import path, include
from .views import *
# from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

app_name = 'users'

urlpatterns=[
    path('token/', TokenObtainPairView.as_view()), # get acces , refresh token
    path('token/refresh/', TokenRefreshView.as_view()), # get new access token
    # ---------------------------------
    path('register/', RegisterView.as_view()), # register all users  
    path('me/',MyProfileView.as_view()), # get the profile data for all users
    path('user/update/', UpdateUserView.as_view()), # update email and password
    path('update-traveler-profile/',UpdateTravelerProfileView.as_view(),name='update-traveler-profile'),
    path('update-tour-guide-profile/',UpdateTourGuideProfileView.as_view(),name='update-tour-guide-profile'),
    path('tour-guides/',get_tour_guides) # get all tour guides
]
