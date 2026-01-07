from typing import Optional

from .models import SensorReading, AnomalyEvent, AgentRecommendation


THRESHOLDS = {
    'moisture': {'min': 35.0, 'max': 80.0},
    'temperature': {'min': 10.0, 'max': 32.0},
    'humidity': {'min': 30.0, 'max': 85.0},
}


def detect_anomaly_for_reading(reading: SensorReading) -> Optional[AnomalyEvent]:
    sensor_type = reading.sensor_type
    if sensor_type not in THRESHOLDS:
        return None

    limits = THRESHOLDS[sensor_type]
    value = reading.value
    if value < limits['min']:
        severity = 'high' if (limits['min'] - value) > 5 else 'medium'
        return AnomalyEvent.objects.create(
            plot=reading.plot,
            sensor_type=sensor_type,
            anomaly_type=f"{sensor_type}_too_low",
            severity=severity,
            model_confidence=0.75,
            reading=reading,
        )
    if value > limits['max']:
        severity = 'high' if (value - limits['max']) > 5 else 'medium'
        return AnomalyEvent.objects.create(
            plot=reading.plot,
            sensor_type=sensor_type,
            anomaly_type=f"{sensor_type}_too_high",
            severity=severity,
            model_confidence=0.75,
            reading=reading,
        )
    return None


def generate_recommendation(anomaly: AnomalyEvent) -> Optional[AgentRecommendation]:
    templates = {
        'moisture_too_low': (
            "Inspect irrigation for leaks or blockages; water the plot promptly.",
            "Soil moisture dropped below target; likely irrigation issue.",
        ),
        'moisture_too_high': (
            "Reduce watering and check drainage to prevent root issues.",
            "Soil moisture above safe range; risk of over-irrigation.",
        ),
        'temperature_too_low': (
            "Consider frost protection measures if conditions persist.",
            "Temperature below safe range; potential cold stress.",
        ),
        'temperature_too_high': (
            "Increase shading/ventilation and ensure adequate watering.",
            "Temperature above safe range; potential heat stress.",
        ),
        'humidity_too_low': (
            "Adjust irrigation or misting to raise humidity.",
            "Humidity below target; plants may experience transpiration stress.",
        ),
        'humidity_too_high': (
            "Improve airflow and reduce watering to lower humidity.",
            "Humidity above target; risk of fungal issues.",
        ),
    }

    action, explanation = templates.get(
        anomaly.anomaly_type,
        ("Inspect field conditions and sensors.", "Anomaly detected; verify on-site."),
    )

    return AgentRecommendation.objects.create(
        anomaly_event=anomaly,
        recommended_action=action,
        explanation_text=explanation,
        confidence=min(1.0, anomaly.model_confidence + 0.1),
    )










