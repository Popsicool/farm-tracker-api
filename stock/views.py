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
from django.shortcuts import get_object_or_404
# Create your views here.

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