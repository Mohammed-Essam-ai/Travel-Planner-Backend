from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    ROLE_CHOICES = (
        ('traveler', 'Traveler'),
        ('tour_guide', 'Tour Guide'),
    )

    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile')

    role = models.CharField(max_length=20,default='traveler',choices=ROLE_CHOICES)


class TravelerProfile(models.Model):

    user_profile = models.OneToOneField(UserProfile,on_delete=models.CASCADE,related_name='traveler_profile')

    profile_image = models.URLField(blank=True,null=True)

    country = models.CharField(max_length=100, blank=True)

    bio = models.TextField(blank=True)

   

class TourGuideProfile(models.Model):

    LANGUAGE_CHOICES = [
    ('ar', 'Arabic'),
    ('en', 'English'),
    ('fr', 'French'),
    ('de', 'German'),
    ('es', 'Spanish'),
    ('it', 'Italian'),
    ('pt', 'Portuguese'),
    ('ru', 'Russian'),
    ('zh', 'Chinese'),
    ('ja', 'Japanese'),
    ('ko', 'Korean'),
    ('tr', 'Turkish'),
    ('hi', 'Hindi'),
    ]

    INTEREST_CHOICES = [
        ('ballets', 'Ballets'),
        ('beaches', 'Beaches'),
        ('caverns_caves', 'Caverns & Caves'),
        ('flea_street_markets', 'Flea & Street Markets'),
        ('historic_sites', 'Historic Sites'),
        ('history_museums', 'History Museums'),
        ('national_parks', 'National Parks'),
        ('nature_wildlife_areas', 'Nature & Wildlife Areas'),
        ('neighborhoods', 'Neighborhoods'),
        ('points_of_interest_landmarks', 'Points of Interest & Landmarks'),
        ('religious_sites', 'Religious Sites'),
        ('spas', 'Spas'),
        ('speciality_museums', 'Speciality Museums'),
        ('volcanos', 'Volcanos'),
        ('water_parks', 'Water Parks'),
        ('waterfalls', 'Waterfalls'),
        ('temple', 'Temple'),
        ('beach', 'Beach'),
        ('park', 'Park'),
        ('museum', 'Museum'),
        ('market', 'Market'),
    ]

    user_profile = models.OneToOneField(UserProfile,on_delete=models.CASCADE,related_name='tourguide_profile')

    bio = models.TextField(blank=True)
    
    languages = models.JSONField(default=list, blank=True)

    interests = models.JSONField(default=list, blank=True)

    preferred_budget = models.PositiveIntegerField(null=True,blank=True)
    
    phone=models.CharField(max_length=20, blank=True)

