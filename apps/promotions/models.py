from django.db import models
from apps.core.models import TimeStampedModel
from apps.products.models import Product


class Promotion(TimeStampedModel):
    DISCOUNT_TYPE = [
        ('percent', 'Pourcentage'),
        ('fixed', 'Montant fixe'),
    ]
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE, default='percent')
    discount_value = models.DecimalField(max_digits=10, decimal_places=0)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    products = models.ManyToManyField(Product, blank=True, related_name='promotions')
    banner_image = models.ImageField(upload_to='promotions/', blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name
