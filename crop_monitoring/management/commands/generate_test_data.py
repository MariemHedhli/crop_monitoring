"""
Commande Django pour générer automatiquement des données de test
(lectures de capteurs, anomalies, recommandations) pour une ferme.
"""
import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from crop_monitoring.models import FarmProfile, FieldPlot, SensorReading, AnomalyEvent, AgentRecommendation
from crop_monitoring.services import detect_anomaly_for_reading, generate_recommendation


class Command(BaseCommand):
    help = 'Génère des données de test (lectures, anomalies, recommandations) pour une ferme'

    def add_arguments(self, parser):
        parser.add_argument(
            '--farm-id',
            type=int,
            help='ID de la ferme pour laquelle générer les données',
        )
        parser.add_argument(
            '--plot-id',
            type=int,
            help='ID de la parcelle (si non spécifié, utilise la première parcelle de la ferme)',
        )
        parser.add_argument(
            '--count',
            type=int,
            default=20,
            help='Nombre de lectures à générer (défaut: 20)',
        )
        parser.add_argument(
            '--anomaly-rate',
            type=float,
            default=0.3,
            help='Taux d\'anomalies (0.0-1.0, défaut: 0.3 = 30%%)',
        )

    def handle(self, *args, **options):
        farm_id = options['farm_id']
        plot_id = options.get('plot_id')
        count = options['count']
        anomaly_rate = options['anomaly_rate']

        # Trouver la ferme
        if not farm_id:
            farms = FarmProfile.objects.all()
            if not farms.exists():
                self.stdout.write(self.style.ERROR('Aucune ferme trouvée. Créez d\'abord une ferme via l\'admin.'))
                return
            farm = farms.first()
            self.stdout.write(self.style.WARNING(f'Aucun --farm-id spécifié, utilisation de la première ferme: {farm.id}'))
        else:
            try:
                farm = FarmProfile.objects.get(pk=farm_id)
            except FarmProfile.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Ferme avec ID {farm_id} non trouvée.'))
                return

        # Trouver ou créer une parcelle
        if plot_id:
            try:
                plot = FieldPlot.objects.get(pk=plot_id, farm=farm)
            except FieldPlot.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Parcelle avec ID {plot_id} non trouvée pour cette ferme.'))
                return
        else:
            plots = farm.plots.all()
            if plots.exists():
                plot = plots.first()
                self.stdout.write(self.style.WARNING(f'Aucun --plot-id spécifié, utilisation de la première parcelle: {plot.id}'))
            else:
                # Créer une parcelle par défaut
                plot = FieldPlot.objects.create(
                    farm=farm,
                    crop_variety='Variété Test',
                    area_hectares=1.0
                )
                self.stdout.write(self.style.SUCCESS(f'Parcelle créée automatiquement: {plot.id}'))

        self.stdout.write(self.style.SUCCESS(f'Génération de {count} lectures pour la ferme "{farm.name}" (parcelle {plot.id})...'))

        sensors = ['moisture', 'temperature', 'humidity']
        anomalies_created = 0
        recommendations_created = 0

        for i in range(count):
            sensor_type = random.choice(sensors)
            base_time = timezone.now() - timedelta(hours=count-i)

            # Déterminer si on crée une anomalie
            is_anomaly = random.random() < anomaly_rate

            if sensor_type == 'moisture':
                if is_anomaly:
                    # Anomalie: valeur trop basse ou trop élevée
                    if random.random() < 0.5:
                        value = random.uniform(20, 34)  # Trop basse
                    else:
                        value = random.uniform(81, 95)  # Trop élevée
                else:
                    value = random.uniform(40, 70)  # Normal
            elif sensor_type == 'temperature':
                if is_anomaly:
                    if random.random() < 0.5:
                        value = random.uniform(5, 9)  # Trop basse
                    else:
                        value = random.uniform(33, 40)  # Trop élevée
                else:
                    value = random.uniform(18, 30)  # Normal
            else:  # humidity
                if is_anomaly:
                    if random.random() < 0.5:
                        value = random.uniform(15, 29)  # Trop basse
                    else:
                        value = random.uniform(86, 95)  # Trop élevée
                else:
                    value = random.uniform(45, 75)  # Normal

            # Créer la lecture
            reading = SensorReading.objects.create(
                plot=plot,
                sensor_type=sensor_type,
                value=round(value, 2),
                source='management_command',
                timestamp=base_time
            )

            # Détecter l'anomalie automatiquement
            anomaly = detect_anomaly_for_reading(reading)
            if anomaly:
                anomalies_created += 1
                # Générer la recommandation automatiquement
                recommendation = generate_recommendation(anomaly)
                if recommendation:
                    recommendations_created += 1

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Génération terminée!\n'
            f'   - Lectures créées: {count}\n'
            f'   - Anomalies détectées: {anomalies_created}\n'
            f'   - Recommandations générées: {recommendations_created}'
        ))









