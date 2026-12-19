from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel
from apps.products.models import ProductVariant


class Cart(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='cart'
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)

    def __str__(self):
        return f"Cart {self.user_id or self.session_key}"

    @property
    def total_amount(self):
        return sum(item.subtotal for item in self.items.select_related('variant'))

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(TimeStampedModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'variant')

    @property
    def subtotal(self):
        return self.variant.effective_price * self.quantity

    @property
    def unit_price(self):
        return self.variant.effective_price

    def __str__(self):
        return f"{self.variant} x {self.quantity}"
