from django.db import models

class Pig(models.Model):
    BREED_CHOICES = [
        ("Large White", "Large White"),
        ("Landrace", "Landrace"),
        ("Duroc", "Duroc"),
        ("Hampshire", "Hampshire"),
        ("Other", "Other"),
    ]

    PIG_TYPE_CHOICES = [
        ("Breeder", "Breeder"),
        ("Meat", "Meat"),
    ]

    pig_id = models.CharField(max_length=50, unique=True)
    breed_type = models.CharField(max_length=50, choices=BREED_CHOICES, default="Other")
    pig_type = models.CharField(max_length=50, choices=PIG_TYPE_CHOICES, default="Meat")
    age = models.IntegerField()
    weight = models.FloatField()
    farm_location = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.pig_id} - {self.breed_type} - {self.pig_type}"

class HealthData(models.Model):
    pig = models.ForeignKey(Pig, on_delete=models.CASCADE)
    temperature = models.FloatField()
    heart_rate = models.IntegerField()
    respiratory_rate = models.IntegerField()
    activity_level = models.FloatField()
    feeding_behavior = models.FloatField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Health Data for {self.pig.pig_id} at {self.recorded_at}"

class DiseasePrediction(models.Model):
    pig = models.ForeignKey(Pig, on_delete=models.CASCADE)
    predicted_label = models.CharField(max_length=50)
    confidence_score = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prediction for {self.pig.pig_id}: {self.predicted_label} ({self.confidence_score * 100:.2f}%)"


class EnvironmentalData(models.Model):
    ambient_temperature = models.FloatField(null=True, blank=True, help_text="Temperature of the surrounding environment in Celsius")
    humidity = models.FloatField(null=True, blank=True, help_text="Percentage of humidity in the environment")
    air_quality = models.CharField(max_length=50, null=True, blank=True, help_text="Air quality index or status (e.g., Good, Moderate, Poor)")
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Environmental Data for {self.pig.pig_id} at {self.recorded_at}"
    
    
class AutomatedFeeder(models.Model):
    feed_type = models.CharField(max_length=50, null=True, blank=True, help_text="Type of feed (e.g., Corn, Pellets, Soybean)")
    feed_quantity = models.FloatField(null=True, blank=True, help_text="Amount of feed dispensed in kg")
    feed_time = models.DateTimeField(auto_now_add=True, help_text="Time when feed was dispensed")
    feeder_status = models.CharField(max_length=50, null=True, blank=True, help_text="Status of feeder (e.g., Working, Needs Refill, Malfunction)")

    def __str__(self):
        return f"Feeding Log for {self.pig.pig_id} at {self.feed_time}"