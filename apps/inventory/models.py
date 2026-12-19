from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel
from apps.products.models import ProductVariant


class StockMovement(TimeStampedModel):
    REASON_CHOICES = [
        ('in', 'Entrée'),
        ('out', 'Sortie'),
        ('adjustment', 'Ajustement'),
        ('order', 'Commande'),
        ('return', 'Retour'),
    ]

    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, related_name='stock_movements')
    quantity = models.IntegerField(help_text='Positif pour entrée, négatif pour sortie')
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    note = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='stock_movements'
    )

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            new_qty = self.variant.stock_quantity + self.quantity
            self.variant.stock_quantity = max(new_qty, 0)
            self.variant.save(update_fields=['stock_quantity', 'updated_at'])

    @staticmethod
    def low_stock_product_ids(threshold=5):
        return list(
            ProductVariant.objects.filter(is_active=True, stock_quantity__lte=threshold)
            .values_list('product_id', flat=True)
            .distinct()
        )

    def __str__(self):
        return f"{self.variant} ({self.quantity})"
