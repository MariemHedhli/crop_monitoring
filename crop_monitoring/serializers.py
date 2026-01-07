
from rest_framework import serializers
from .models import SensorReading, AnomalyEvent, AgentRecommendation


class SensorReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorReading
        fields = '__all__'
        read_only_fields = ('timestamp', 'created_at', 'updated_at')

    def validate(self, attrs):
        sensor_type = attrs.get('sensor_type')
        value = attrs.get('value')

        # Basic threshold validation to avoid garbage data
        thresholds = {
            'moisture': (0, 100),
            'temperature': (-20, 60),
            'humidity': (0, 100),
        }
        if sensor_type in thresholds:
            low, high = thresholds[sensor_type]
            if value is not None and not (low <= value <= high):
                raise serializers.ValidationError(
                    f"Value {value} out of plausible range [{low}, {high}] for {sensor_type}"
                )
        return attrs


class AnomalyEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnomalyEvent
        fields = '__all__'
        read_only_fields = ('timestamp', 'created_at', 'updated_at')


class AgentRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentRecommendation
        fields = '__all__'
        read_only_fields = ('timestamp', 'created_at', 'updated_at')

