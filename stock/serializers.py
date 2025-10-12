from rest_framework import serializers
from stock.models import (
    Stock,
    Expenses,
    Mortality,
    EXPENSES_CATEGORY,
    MORTALITY_REASON,
    MORTALITY_TIME,
    BREED_TYPES
)
from django.shortcuts import get_object_or_404
class StockSerializer(serializers.ModelSerializer):
    breed = serializers.ChoiceField(choices=[x[0] for x in BREED_TYPES])
    batch_id = serializers.CharField(max_length=40)
    stock_quantity = serializers.IntegerField()
    current_quantity = serializers.IntegerField(read_only=True)
    mortality = serializers.IntegerField(read_only=True)
    age = serializers.SerializerMethodField(read_only=True)
    supplier = serializers.CharField(max_length=250)
    created_at = serializers.DateField()
    total_expenses = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    purchase_cost = serializers.DecimalField(max_digits=10, decimal_places=2)
    class Meta:
        model = Stock
        fields = ["id", "breed", "batch_id", "stock_quantity", "total_expenses",
                  "purchase_cost","current_quantity", "mortality", "age", "supplier", "status",
                  "created_at"]
        read_only_fields = ['id', "age", "status"]
    def get_mortality(self, obj):
        return 10
    def get_age(self, obj):
        return 10
    def create(self, validated_data):
        validated_data['current_quantity'] = validated_data['stock_quantity']
        validated_data['total_expenses'] = validated_data['purchase_cost']
        return super().create(validated_data)


class ExpensesSerializer(serializers.ModelSerializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    note = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    supplier = serializers.CharField(max_length=250)
    receipt = serializers.CharField(max_length=250, required=False, allow_null=True, allow_blank=True)
    batch = serializers.CharField(read_only=True, source="batch.batch_id")
    batch_id = serializers.UUIDField(write_only=True)
    category = serializers.ChoiceField(choices=[x[0] for x in EXPENSES_CATEGORY])
    created_at = serializers.DateField()
    class Meta:
        model = Expenses
        fields = ["id", "amount", "supplier", "note", "batch","batch_id","category", "receipt", "created_at"]
    def create(self, validated_data):
        batch_id = validated_data.pop('batch_id')
        batch = get_object_or_404(Stock, id=batch_id)
        validated_data['batch'] = batch
        batch.total_expenses += validated_data.get("amount")
        batch.save()
        return super().create(validated_data)
class MortalitySerializer(serializers.ModelSerializer):
    batch = serializers.CharField(read_only=True, source="batch.batch_id")
    batch_id = serializers.UUIDField(write_only=True)
    quantity = serializers.IntegerField()
    quantity_left = serializers.IntegerField(read_only=True)
    new_cost_per_bird = serializers.DecimalField(max_digits=10, decimal_places=2,read_only=True)
    reason = serializers.ChoiceField(choices = [x[0] for x in MORTALITY_REASON])
    time = serializers.ChoiceField(choices = [x[0] for x in MORTALITY_TIME])
    note = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    recorded_by = serializers.CharField(read_only=True, source="recorded_by.fullname")
    created_at = serializers.DateField()
    class Meta:
        model = Mortality
        fields = ["id","batch", "batch_id", "quantity", "quantity_left","new_cost_per_bird",
                   "reason", "time","note", "recorded_by", "created_at"]
        write_only_field = ["recorded_by"]
    def create(self, validated_data):
        request = self.context.get('request')
        batch_id = validated_data.pop('batch_id')
        quantity = validated_data.get('quantity')
        batch = get_object_or_404(Stock, id=batch_id)
        quantity_left = batch.current_quantity - quantity
        batch.current_quantity = quantity_left
        batch.save()
        validated_data['batch'] = batch
        validated_data['quantity_left'] = quantity_left
        validated_data['new_cost_per_bird'] = round(batch.total_expenses / quantity_left, 2)
        validated_data['recorded_by'] = request.user
        return super().create(validated_data)

