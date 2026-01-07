
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class FarmProfile(TimeStampedModel):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200, blank=True)
    owner = models.CharField(max_length=100)
    size_hectares = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    crop_type = models.CharField(max_length=100, blank=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.owner})"


class FieldPlot(TimeStampedModel):
    farm = models.ForeignKey(FarmProfile, on_delete=models.CASCADE, related_name='plots')
    crop_variety = models.CharField(max_length=100, blank=True)
    area_hectares = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    def __str__(self) -> str:
        return f"Plot {self.id} - {self.farm.name}"


class SensorReading(TimeStampedModel):
    SENSOR_CHOICES = [
        ('moisture', 'Moisture'),
        ('temperature', 'Temperature'),
        ('humidity', 'Humidity'),
    ]

    plot = models.ForeignKey(FieldPlot, on_delete=models.CASCADE, related_name='readings')
    sensor_type = models.CharField(max_length=20, choices=SENSOR_CHOICES)
    value = models.FloatField()
    source = models.CharField(max_length=50, default='simulator')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self) -> str:
        return f"{self.plot_id} {self.sensor_type} {self.value}"


class AnomalyEvent(TimeStampedModel):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    plot = models.ForeignKey(FieldPlot, on_delete=models.CASCADE, related_name='anomalies')
    sensor_type = models.CharField(max_length=20, choices=SensorReading.SENSOR_CHOICES)
    anomaly_type = models.CharField(max_length=100)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    model_confidence = models.FloatField(default=0.0)
    reading = models.ForeignKey(SensorReading, on_delete=models.CASCADE, related_name='anomalies', null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self) -> str:
        return f"{self.plot_id} {self.anomaly_type} ({self.severity})"


class AgentRecommendation(TimeStampedModel):
    anomaly_event = models.ForeignKey(AnomalyEvent, on_delete=models.CASCADE, related_name='recommendations')
    recommended_action = models.TextField()
    explanation_text = models.TextField()
    confidence = models.FloatField(default=0.5)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Recommendation for anomaly {self.anomaly_event_id}"



