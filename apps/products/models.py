from django.db import models
from django.utils.text import slugify
from apps.core.models import TimeStampedModel
from apps.categories.models import Category
from apps.brands.models import Brand


class Product(TimeStampedModel):
    GENDER_CHOICES = [
        ('homme', 'Homme'),
        ('femme', 'Femme'),
        ('mixte', 'Mixte'),
    ]
    CONCENTRATION_CHOICES = [
        ('eau_de_parfum', 'Eau de Parfum'),
        ('eau_de_toilette', 'Eau de Toilette'),
        ('parfum', 'Parfum'),
        ('extrait', 'Extrait'),
        ('brume', 'Brume'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    description = models.TextField()
    short_description = models.CharField(max_length=280, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='mixte')
    concentration = models.CharField(max_length=30, choices=CONCENTRATION_CHOICES, default='eau_de_parfum')
    notes_top = models.CharField(max_length=255, blank=True, help_text='Notes de tête, séparées par des virgules')
    notes_heart = models.CharField(max_length=255, blank=True, help_text='Notes de cœur, séparées par des virgules')
    notes_base = models.CharField(max_length=255, blank=True, help_text='Notes de fond, séparées par des virgules')
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(f"{self.brand.name}-{self.name}")
            slug = base
            i = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def starting_price(self):
        variant = self.variants.filter(is_active=True).order_by('price').first()
        return variant.price if variant else None

    @property
    def main_image(self):
        img = self.images.filter(is_primary=True).first() or self.images.first()
        return img.image.url if img and img.image else None

    def __str__(self):
        return f"{self.brand.name} - {self.name}"


class ProductImage(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-is_primary', 'sort_order', 'id']

    def __str__(self):
        return f"Image {self.product.name}"


class ProductVariant(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    volume_ml = models.PositiveIntegerField()
    sku = models.CharField(max_length=64, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=0, help_text='Prix en FCFA')
    promo_price = models.DecimalField(max_digits=10, decimal_places=0, blank=True, null=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['volume_ml']
        unique_together = ('product', 'volume_ml')

    @property
    def effective_price(self):
        return self.promo_price if self.promo_price is not None else self.price

    @property
    def in_stock(self):
        return self.stock_quantity > 0

    def __str__(self):
        return f"{self.product.name} {self.volume_ml}ml"
