from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIRequestFactory

from .models import Product
from .views import ProductListView


class ProductListViewTests(TestCase):
    def test_first_request_uses_database_and_second_uses_redis_cache(self):
        Product.objects.create(name="Widget", price="12.50")
        cached_products = [{"id": 1, "name": "Widget", "price": "12.50"}]
        request_factory = APIRequestFactory()
        output = StringIO()

        with (
            patch("products.views.cache.get", side_effect=[None, cached_products]),
            patch("products.views.cache.set") as cache_set,
            redirect_stdout(output),
        ):
            first_response = ProductListView.as_view()(request_factory.get("/products/"))
            second_response = ProductListView.as_view()(request_factory.get("/products/"))

        self.assertEqual(first_response.data, cached_products)
        self.assertEqual(second_response.data, cached_products)
        cache_set.assert_called_once_with("all_products", cached_products, timeout=300)
        self.assertEqual(
            output.getvalue().splitlines(),
            ["Data from Database", "Data from Redis"],
        )

    def test_empty_result_is_still_a_cache_hit(self):
        request_factory = APIRequestFactory()
        output = StringIO()

        with (
            patch("products.views.cache.get", side_effect=[None, []]),
            patch("products.views.cache.set") as cache_set,
            redirect_stdout(output),
        ):
            ProductListView.as_view()(request_factory.get("/products/"))
            ProductListView.as_view()(request_factory.get("/products/"))

        self.assertEqual(
            output.getvalue().splitlines(),
            ["Data from Database", "Data from Redis"],
        )
        cache_set.assert_called_once_with("all_products", [], timeout=300)
