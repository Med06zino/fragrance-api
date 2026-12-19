from django.db import models
from apps.core.models import TimeStampedModel


class WhatsAppConfig(TimeStampedModel):
    number = models.CharField(max_length=30, help_text='Numéro international sans +, ex: 221771234567')
    default_message = models.TextField(blank=True, default='Bonjour MOMO FRAGRANCE, je souhaite des informations.')
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'WhatsApp Configuration'

    def __str__(self):
        return self.number
