from rest_framework import serializers
from .models import *

class HealthDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = HealthData
        fields = [
            'id', 'pig', 'temperature', 'heart_rate', 'activity_level', 
            'recorded_at'
        ]
        read_only_fields = ['id', 'recorded_at']

class EnvironmentalDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnvironmentalData
        fields = '__all__'

class AutomatedFeederSerializer(serializers.ModelSerializer):
    class Meta:
        model = AutomatedFeeder
        fields = '__all__'

class DiseasePredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiseasePrediction
        fields = '__all__'