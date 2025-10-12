from django.urls import path
from .views import (
    StockView, MortalityView, ExpensesView
)

urlpatterns = [
    path("stock/", StockView.as_view()),
    path("mortality/", MortalityView.as_view()),
    path("expenses/", ExpensesView.as_view())
]