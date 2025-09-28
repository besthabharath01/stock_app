from django.db import models

# Create your models here.
class StockData(models.Model):
    symbol = models.CharField(max_length=10)
    data = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)
