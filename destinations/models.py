from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Transportation(models.Model):
    name = models.CharField(max_length=100,unique=True)
    def __str__(self):
        return self.name


class Interest(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str(self):
        return self.name

class Place(models.Model):
    name = models.CharField(max_length=255)
    country=models.CharField(max_length=255)
    address = models.TextField()
    region=models.CharField(max_length=255)
    city=models.CharField(max_length=255)
    continent=models.CharField(max_length=255)
    interests = models.ManyToManyField(
        Interest,
        related_name="places"
    )
    rating = models.FloatField(default=0)
    image_url = models.URLField(max_length=1000, blank=True, null=True)
    transport = models.FloatField(default=0.0)
    hotel = models.FloatField(default=0.0)
    activities = models.FloatField(default=0.0)
    total_cost = models.FloatField(default=0.0)

class FavouritePlace(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favourite_places")
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name="favourited_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "favourite_places"
        constraints = [
            models.UniqueConstraint(fields=["user", "place"], name="unique_user_favourite_place")
        ]

    def __str__(self):
        return f"{self.user} - {self.place}"


class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="place_feedbacks")
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name="feedbacks")
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Feedback by {self.user} for {self.place}"

class Budget(models.Model):
    name = models.CharField(max_length=100,unique=True)
    def __str(self):
        return self.name

class TripType(models.Model):
    name = models.CharField(max_length=100,unique=True)
    def __str(self):
        return self.name  



class Trip(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='trips')
    tour_guide_id = models.PositiveBigIntegerField(null=True,blank=True)
    itinerary = models.JSONField(default=list)
    trip_cost = models.JSONField(default=dict)
    places = models.ManyToManyField(Place,related_name='trips',blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"Trip {self.id} - {self.user}"
