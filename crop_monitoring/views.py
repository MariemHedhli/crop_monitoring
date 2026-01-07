
from datetime import datetime

from django.shortcuts import render
from rest_framework import status, viewsets
from rest_framework.response import Response

from .models import SensorReading, AnomalyEvent, AgentRecommendation, FieldPlot, FarmProfile
from .serializers import SensorReadingSerializer, AnomalyEventSerializer, AgentRecommendationSerializer
from .services import detect_anomaly_for_reading, generate_recommendation

class SensorReadingViewSet(viewsets.ModelViewSet):
    queryset = SensorReading.objects.all()
    serializer_class = SensorReadingSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        plot_id = self.request.query_params.get('plot')
        since = self.request.query_params.get('since')

        if plot_id:
            queryset = queryset.filter(plot_id=plot_id)
        if since:
            try:
                parsed = datetime.fromisoformat(since)
                queryset = queryset.filter(timestamp__gte=parsed)
            except ValueError:
                pass
        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reading = serializer.save()

        anomaly = detect_anomaly_for_reading(reading)
        recommendation = generate_recommendation(anomaly) if anomaly else None

        data = serializer.data
        if anomaly:
            data['anomaly'] = AnomalyEventSerializer(anomaly).data
        if recommendation:
            data['recommendation'] = AgentRecommendationSerializer(recommendation).data

        headers = self.get_success_headers(serializer.data)
        return Response(data, status=status.HTTP_201_CREATED, headers=headers)

class AnomalyEventViewSet(viewsets.ModelViewSet):
    queryset = AnomalyEvent.objects.all()
    serializer_class = AnomalyEventSerializer

class AgentRecommendationViewSet(viewsets.ModelViewSet):
    queryset = AgentRecommendation.objects.all()
    serializer_class = AgentRecommendationSerializer


def dashboard(request):

    farm_id = request.GET.get('farm_id')
    owner = request.GET.get('owner')
    anomaly_type = request.GET.get('anomaly_type')
    
    
    farms_qs = FarmProfile.objects.all()
    plots_qs = FieldPlot.objects.select_related('farm')
    readings_qs = SensorReading.objects.select_related('plot__farm')
    anomalies_qs = AnomalyEvent.objects.select_related('plot__farm')
    recommendations_qs = AgentRecommendation.objects.select_related('anomaly_event__plot__farm')
    
    # Appliquer les filtres
    if farm_id:
        farms_qs = farms_qs.filter(id=farm_id)
        plots_qs = plots_qs.filter(farm_id=farm_id)
        readings_qs = readings_qs.filter(plot__farm_id=farm_id)
        anomalies_qs = anomalies_qs.filter(plot__farm_id=farm_id)
        recommendations_qs = recommendations_qs.filter(anomaly_event__plot__farm_id=farm_id)
    
    if owner:
        farms_qs = farms_qs.filter(owner__icontains=owner)
        plots_qs = plots_qs.filter(farm__owner__icontains=owner)
        readings_qs = readings_qs.filter(plot__farm__owner__icontains=owner)
        anomalies_qs = anomalies_qs.filter(plot__farm__owner__icontains=owner)
        recommendations_qs = recommendations_qs.filter(anomaly_event__plot__farm__owner__icontains=owner)
    
    if anomaly_type:
        anomalies_qs = anomalies_qs.filter(anomaly_type=anomaly_type)
        recommendations_qs = recommendations_qs.filter(anomaly_event__anomaly_type=anomaly_type)
        # Filtrer aussi les lectures pour ne montrer que celles qui ont déclenché ce type d'anomalie
        readings_qs = readings_qs.filter(anomalies__anomaly_type=anomaly_type).distinct()
    
    farms = farms_qs[:10]
    plots = plots_qs[:20]
    readings = readings_qs[:50]
    anomalies = anomalies_qs[:50]
    recommendations = recommendations_qs[:50]
    
    owners_stats_list = []
    # Utiliser les querysets filtrés au lieu de tous les objets
    filtered_farms = farms_qs
    owners_dict = {}
    for farm in filtered_farms:
        owner_name = farm.owner
        if owner_name not in owners_dict:
            owners_dict[owner_name] = {
                'name': owner_name,
                'farms_count': 0,
                'plots_count': 0,
                'readings_count': 0,
                'anomalies_count': 0,
                'recommendations_count': 0,
            }
        owners_dict[owner_name]['farms_count'] += 1
        # Utiliser les querysets filtrés
        owners_dict[owner_name]['plots_count'] += plots_qs.filter(farm=farm).count()
        owners_dict[owner_name]['readings_count'] += readings_qs.filter(plot__farm=farm).count()
        owners_dict[owner_name]['anomalies_count'] += anomalies_qs.filter(plot__farm=farm).count()
        owners_dict[owner_name]['recommendations_count'] += recommendations_qs.filter(anomaly_event__plot__farm=farm).count()
    
    owners_stats_list = list(owners_dict.values())
    
    # Statistiques par type d'anomalie (format liste pour template) - AVEC FILTRES
    anomaly_types_stats_list = []
    # Utiliser le queryset filtré au lieu de tous les objets
    filtered_anomalies = anomalies_qs
    anomaly_types_dict = {}
    for anomaly in filtered_anomalies:
        anom_type = anomaly.anomaly_type
        if anom_type not in anomaly_types_dict:
            anomaly_types_dict[anom_type] = 0
        anomaly_types_dict[anom_type] += 1
    
    anomaly_types_stats_list = [{'type': k, 'count': v} for k, v in anomaly_types_dict.items()]
    
    # Liste de toutes les fermes pour le filtre
    all_farms_list = FarmProfile.objects.all().order_by('name')
    all_owners = FarmProfile.objects.values_list('owner', flat=True).distinct().order_by('owner')
    all_anomaly_types = AnomalyEvent.objects.values_list('anomaly_type', flat=True).distinct().order_by('anomaly_type')
    
    
    context = {
        'farms': farms,
        'plots': plots,
        'readings': readings,
        'anomalies': anomalies,
        'recommendations': recommendations,
        'owners_stats': owners_stats_list,
        'anomaly_types_stats': anomaly_types_stats_list,
        'all_farms': all_farms_list,
        'all_owners': all_owners,
        'all_anomaly_types': all_anomaly_types,
        'current_farm_id': farm_id,
        'current_owner': owner,
        'current_anomaly_type': anomaly_type,
    }
    return render(request, 'dashboard.html', context)

