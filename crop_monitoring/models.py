
from django.db import models

class FarmProfile(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    owner = models.CharField(max_length=100)

class FieldPlot(models.Model):
    farm = models.ForeignKey(FarmProfile, on_delete=models.CASCADE)
    crop_type = models.CharField(max_length=100)

class SensorReading(models.Model):
    plot = models.ForeignKey(FieldPlot, on_delete=models.CASCADE)
    sensor_type = models.CharField(max_length=50)  # moisture, temperature, humidity
    value = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

class AnomalyEvent(models.Model):
    plot = models.ForeignKey(FieldPlot, on_delete=models.CASCADE)
    anomaly_type = models.CharField(max_length=100)
    severity = models.CharField(max_length=50)
    model_confidence = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

class AgentRecommendation(models.Model):
    anomaly_event = models.ForeignKey(AnomalyEvent, on_delete=models.CASCADE)
    recommended_action = models.TextField()
    explanation_text = models.TextField()
    confidence = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)


