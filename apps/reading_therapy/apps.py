from django.apps import AppConfig

class ReadingtherapyConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.reading_therapy'
    verbose_name = '阅读疗法管理'

    def ready(self):
        import apps.reading_therapy.signals
