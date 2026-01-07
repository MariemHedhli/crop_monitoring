from django.contrib import admin
from django.core.management import call_command
from django.utils.html import format_html

from .models import FarmProfile, FieldPlot, SensorReading, AnomalyEvent, AgentRecommendation


@admin.register(FarmProfile)
class FarmProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'owner', 'location', 'size_hectares', 'crop_type', 'created_at', 'generate_data_button')
    search_fields = ('name', 'owner', 'location')
    actions = ['generate_test_data_action']

    def generate_data_button(self, obj):
        return format_html(
            '<a class="button" href="/admin/crop_monitoring/farmprofile/{}/generate-data/">Générer données</a>',
            obj.id
        )
    generate_data_button.short_description = 'Actions'

    def generate_test_data_action(self, request, queryset):
        """Action admin pour générer des données de test"""
        for farm in queryset:
            call_command('generate_test_data', farm_id=farm.id, count=20, anomaly_rate=0.3)
        self.message_user(request, f'Données générées pour {queryset.count()} ferme(s).')
    generate_test_data_action.short_description = 'Générer des données de test (20 lectures)'


@admin.register(FieldPlot)
class FieldPlotAdmin(admin.ModelAdmin):
    list_display = ('id', 'farm', 'crop_variety', 'area_hectares', 'created_at')
    list_filter = ('farm',)


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ('id', 'plot', 'sensor_type', 'value', 'source', 'timestamp')
    list_filter = ('sensor_type', 'plot')
    search_fields = ('plot__farm__name',)


@admin.register(AnomalyEvent)
class AnomalyEventAdmin(admin.ModelAdmin):
    list_display = ('id', 'plot', 'sensor_type', 'anomaly_type', 'severity', 'model_confidence', 'timestamp')
    list_filter = ('sensor_type', 'severity')


@admin.register(AgentRecommendation)
class AgentRecommendationAdmin(admin.ModelAdmin):
    list_display = ('id', 'anomaly_event', 'confidence', 'timestamp')
    list_filter = ('confidence',)

