from django.db import models
from django.utils import timezone


class PageView(models.Model):
    session_id = models.CharField('Session ID', max_length=64)
    path = models.CharField('Página', max_length=500)
    ip_address = models.GenericIPAddressField('IP', null=True, blank=True)
    country = models.CharField('País', max_length=100, blank=True)
    city = models.CharField('Cidade', max_length=100, blank=True)
    device_type = models.CharField('Dispositivo', max_length=20, blank=True)
    browser = models.CharField('Navegador', max_length=100, blank=True)
    os = models.CharField('Sistema operacional', max_length=100, blank=True)
    referrer = models.URLField('Referrer', blank=True, max_length=500)
    user_agent = models.TextField('User Agent', blank=True)
    time_on_page = models.PositiveIntegerField('Tempo na página (seg)', default=0)
    is_unique = models.BooleanField('Visita única', default=True)
    timestamp = models.DateTimeField('Data/hora', default=timezone.now)

    class Meta:
        verbose_name = 'Visualização de página'
        verbose_name_plural = 'Visualizações de página'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['path']),
            models.Index(fields=['session_id']),
            models.Index(fields=['country']),
        ]

    def __str__(self):
        return f'{self.path} — {self.timestamp.strftime("%d/%m/%Y %H:%M")}'


class DailyStats(models.Model):
    date = models.DateField('Data', unique=True)
    total_views = models.PositiveIntegerField('Total de visualizações', default=0)
    unique_visitors = models.PositiveIntegerField('Visitantes únicos', default=0)
    avg_time_on_page = models.FloatField('Tempo médio (seg)', default=0)

    class Meta:
        verbose_name = 'Estatística diária'
        verbose_name_plural = 'Estatísticas diárias'
        ordering = ['-date']

    def __str__(self):
        return f'{self.date} — {self.unique_visitors} visitantes'
