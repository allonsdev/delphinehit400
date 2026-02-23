from django.contrib import admin
from .models  import *

@admin.register(Pig)
class PigAdmin(admin.ModelAdmin):
    list_display = ("pig_id", "breed_type", "pig_type", "age", "weight", "farm_location")
    search_fields = ("pig_id", "breed_type", "pig_type", "farm_location")
    list_filter = ("breed_type", "pig_type")

@admin.register(HealthData)
class HealthDataAdmin(admin.ModelAdmin):
    list_display = ("pig", "temperature", "heart_rate", "respiratory_rate", "activity_level", "feeding_behavior", "recorded_at")
    search_fields = ("pig__pig_id",)
    list_filter = ("recorded_at",)

@admin.register(DiseasePrediction)
class DiseasePredictionAdmin(admin.ModelAdmin):
    list_display = ("pig", "predicted_label", "confidence_score", "created_at")
    search_fields = ("pig__pig_id", "predicted_label")
    list_filter = ("created_at", "predicted_label")


@admin.register(EnvironmentalData)
class EnvironmentalDataAdmin(admin.ModelAdmin):
    list_display = ("ambient_temperature", "humidity", "air_quality", "recorded_at")
    list_filter = ("air_quality", "recorded_at")
    ordering = ("-recorded_at",)

@admin.register(AutomatedFeeder)
class AutomatedFeederAdmin(admin.ModelAdmin):
    list_display = ("feed_type", "feed_quantity", "feed_time", "feeder_status")
    list_filter = ("feeder_status", "feed_type", "feed_time")
    ordering = ("-feed_time",)