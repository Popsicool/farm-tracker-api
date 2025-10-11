from django.contrib import admin
from stock.models import Stock, Expenses, Mortality
# Register your models here.

admin.site.register(Stock)
admin.site.register(Expenses)
admin.site.register(Mortality)