from django.urls import path
from .views import (
    StockView, MortalityView, ExpensesView, DashBoardView
)

urlpatterns = [
    path("stock/", StockView.as_view()),
    path("mortality/", MortalityView.as_view()),
    path("expenses/", ExpensesView.as_view()),
    path("", DashBoardView.as_view())
]