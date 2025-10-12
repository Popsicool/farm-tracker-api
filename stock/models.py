from django.db import models
import uuid# Create your models here.
from authentication.models import User

class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateField()
    updated_at = models.DateTimeField(auto_now=True)
BREED_TYPES = [
    ("LAYER", "Layers"),
    ("BROILER", "Broiler"),
    ("COCKEREL", "Cockerel"),
]

STOCK_STATUS = [
    ("ACTIVE", "Active"),
    ("COMPLETED", "Completed")
]
class Stock(BaseModel):
    breed = models.CharField(max_length=50, choices=BREED_TYPES, default=BREED_TYPES[0][0])
    batch_id = models.CharField(max_length=50)
    stock_quantity = models.IntegerField()
    current_quantity = models.IntegerField()
    total_expenses = models.DecimalField(max_digits=10, decimal_places=2)
    status= models.CharField(choices=STOCK_STATUS, default=STOCK_STATUS[0][0], max_length=15)
    purchase_cost = models.DecimalField(max_digits=10, decimal_places=2)
    supplier = models.CharField(max_length=250, null=True, blank=True)
    def __str__(self):
        return f"{self.breed} == {self.batch_id} == {self.status}"


MORTALITY_TIME = [
    ("MORNING", "Morning"),
    ("AFTERNOON", "Afternoon"),
    ("EVENING", "Evening"),
    ("NIGHT", "Night")
]
MORTALITY_REASON = [
    ("NATURAL-DEATH", "Natural death"),
    ("HEAT-STRESS", "Heat stress"),
    ("PREDATOR-ATTACK", "Predator Attack"),
    ("INJURY", "Injury"),
    ("NUTRITION-DEFICIENCY", "Nutrition Deficiecy"),
    ("UNKNOWN", "Unknown"),
    ("OTHERS", "Others")
]
class Mortality(BaseModel):
    batch = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name="stock_mortality")
    quantity = models.IntegerField()
    quantity_left = models.IntegerField()
    new_cost_per_bird = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.CharField(max_length=100, choices = MORTALITY_REASON, default=MORTALITY_REASON[0][0])
    time = models.CharField(max_length=15, choices = MORTALITY_TIME, default=MORTALITY_TIME[0][0])
    note = models.TextField(null=True, blank=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="record_mortality")
    def __str__(self):
        return f"{self.stock.batch_id} == {self.quantity}"

EXPENSES_CATEGORY = [
    ("FEED", "Feed"),
    ("MEDICINE AND VACCINES", "Medicine and vaccnes"),
    ("LABOUR", "Labour"),
    ("UTILITY", "Utility"),
    ("EQUIPMENT", "Equipment"),
    ("TRANSPORTAION", "Transportation"),
    ("MAINTAINANCE", "Maintainance"),
    ("OTHERS", "Others")
]
class Expenses(BaseModel):
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(null=True, blank=True)
    supplier = models.CharField(max_length=250)
    category = models.CharField(max_length=50, choices=EXPENSES_CATEGORY, default=EXPENSES_CATEGORY[0][0])
    batch = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name="stock_expenses")
    receipt = models.CharField(max_length=100, null=True, blank=True)
    def __str__(self):
        return f"{self.amount} == {self.created_at}"