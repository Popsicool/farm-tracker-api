from django.shortcuts import render
from stock.serializers import(
    StockSerializer, ExpensesSerializer, MortalitySerializer
)
from rest_framework import generics, status, views, filters
from rest_framework.response import Response
from stock.models import Stock, Mortality, Expenses, EXPENSES_CATEGORY, MORTALITY_REASON, MORTALITY_TIME
from django.db.models import Sum, Count, Q, F, DecimalField, FloatField
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from datetime import timedelta, date
from django.db.models import Sum, Avg
from django.utils.timezone import now
from django.shortcuts import get_object_or_404
# Create your views here.




class DashBoardView(views.APIView):
    """
    Returns summarized data for farm dashboard:
    - Active batches
    - Total birds, mortality stats, and average cost per bird
    - Weekly expenses breakdown
    - Expense categories, mortality reasons, and times
    """

    def get(self, request):
        # ---- Basic choice lists ----
        categories = [x[0] for x in EXPENSES_CATEGORY]
        mortality_reasons = [x[0] for x in MORTALITY_REASON]
        mortality_times = [x[0] for x in MORTALITY_TIME]

        # ---- Active batches ----
        batches = Stock.objects.filter(status="ACTIVE")
        batch_details = [
            {
                "id": str(batch.id),
                "batch_id": batch.batch_id,
                "breed": batch.breed,
                "stock_quantity": batch.stock_quantity,
                "current_quantity": batch.current_quantity,
                "total_expenses": float(batch.total_expenses),
                "purchase_cost": float(batch.purchase_cost),
                "supplier": batch.supplier,
            }
            for batch in batches
        ]

        # ---- Stock totals ----
        total_birds = batches.aggregate(total=Sum("stock_quantity"))["total"] or 0
        current_birds = batches.aggregate(current=Sum("current_quantity"))["current"] or 0
        total_mortality = total_birds - current_birds
        mortality_rate = (total_mortality / total_birds * 100) if total_birds > 0 else 0

        # ---- Average cost per bird ----
        avg_cost_per_bird = 0
        if batches.exists():
            total_expenses_sum = batches.aggregate(total=Sum("total_expenses"))["total"] or 0
            if current_birds > 0:
                avg_cost_per_bird = round(total_expenses_sum / current_birds, 2)

        # ---- Weekly expense breakdown ----
        today = date.today()
        one_week_ago = today - timedelta(days=7)
        weekly_expenses = (
            Expenses.objects.filter(created_at__range=[one_week_ago, today])
            .values("created_at", "category")
            .annotate(total=Sum("amount"))
            .order_by("created_at")
        )

        weekly_expenses_data = []
        for w in weekly_expenses:
            weekly_expenses_data.append({
                "date": w["created_at"],
                "category": w["category"],
                "amount": float(w["total"])
            })

        # ---- Overall expenses summary ----
        total_expenses = Expenses.objects.aggregate(total=Sum("amount"))["total"] or 0
        weekly_average_expense = (
            Expenses.objects.filter(created_at__range=[one_week_ago, today])
            .aggregate(avg=Avg("amount"))["avg"] or 0
        )

        top_expense_category = (
            Expenses.objects.values("category")
            .annotate(total=Sum("amount"))
            .order_by("-total")
            .first()
        )
        top_expense_category_name = top_expense_category["category"] if top_expense_category else None

        # ---- Response ----
        data = {
            "categories": categories,
            "mortality_reasons": mortality_reasons,
            "mortality_times": mortality_times,
            "batches": batch_details,
            "summary": {
                "total_birds": total_birds,
                "current_birds": current_birds,
                "mortality_rate": round(mortality_rate, 2),
                "average_cost_per_bird": avg_cost_per_bird,
                "total_expenses": float(total_expenses),
                "weekly_average_expense": float(weekly_average_expense),
                "top_expense_category": top_expense_category_name,
            },
            "weekly_expenses": weekly_expenses_data,
        }

        return Response(data, status=status.HTTP_200_OK)

class StockView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = StockSerializer
    def get_queryset(self):
        queryset = Stock.objects.all().order_by("-created_at")
        search_param = self.request.query_params.get('search', None)
        status_param = self.request.query_params.get('status', None)
        if search_param:
            queryset = queryset.filter(Q(breed__icontains=search_param) | Q(batch_id__icontains=search_param) | Q(customer__lastname__icontains=search_param) | Q(customer__email__icontains=search_param))
        if status_param:
            queryset = queryset.filter(status=status_param)
        return queryset.distinct()
    def post(self, request):
        data = request.data
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        quantity = serializer.validated_data.get("quantity")
        serializer.save(current_quantity=quantity)
        return Response(data=serializer.data, status=201)
    
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description='search by batch name',
                              type=openapi.TYPE_STRING, required=False),
            openapi.Parameter('status', openapi.IN_QUERY, description='Filter by status',
                              type=openapi.TYPE_STRING, enum=['ACTIVE', 'COMPLETED'], required=False)
        ]
    )
    def get(self, request):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response(data=serializer.data, status=200)


class ExpensesView(generics.GenericAPIView):
    serializer_class = ExpensesSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        queryset = Expenses.objects.all().order_by("-created_at")
        category_param = self.request.query_params.get('category', None)
        if category_param:
            queryset = queryset.filter(status=category_param)
        return queryset.distinct()


    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('category', openapi.IN_QUERY, description='Filter by category',
                              type=openapi.TYPE_STRING, enum=[x[0] for x in EXPENSES_CATEGORY], required=False)
        ]
    )
    def get(self, request):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response(data=serializer.data, status=200)
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data, status=201)


class MortalityView(generics.GenericAPIView):
    serializer_class = MortalitySerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        queryset = Mortality.objects.all().order_by("-created_at")
        return queryset.distinct()
    def get(self, request):
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response(data=serializer.data, status=200)
    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data, status=201)