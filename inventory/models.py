from django.db import models


class InventoryItem(models.Model):

    block = models.ForeignKey('hostels.Block', on_delete=models.CASCADE, related_name='inventory_items')
    name = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField(default=0)
    reorder_threshold = models.PositiveIntegerField(default=5, help_text='Alert when quantity falls to or below this level.')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['block', 'name']
        unique_together = ('block', 'name')

    def __str__(self):
        return f'{self.name} ({self.block}) - {self.quantity} in stock'

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_threshold
