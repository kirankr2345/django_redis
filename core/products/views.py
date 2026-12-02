from django.shortcuts import render

# Create your views here.
from django.core.cache import cache
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Product
from .serializer import ProductSerializer


class ProductListView(APIView):

    def get(self, request):

        cache_key = "all_products"

        products = cache.get(cache_key)

        if products is not None:
            print("Data from Redis")
            # print(products)
            return Response(products)

        print("Data from Database")

        queryset = Product.objects.all()

        serializer = ProductSerializer(queryset, many=True)

        products = serializer.data

        cache.set(
            cache_key,
            products,
            timeout=10
        )

        return Response(products)