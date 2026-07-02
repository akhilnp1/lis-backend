"""
lab_project/pagination.py
Custom pagination that respects a ?page_size= query param (capped at 100).
This allows templates to request e.g. ?page_size=20 for dropdown lists.
"""
from rest_framework.pagination import PageNumberPagination


class FlexiblePageNumberPagination(PageNumberPagination):
    """PageNumberPagination that allows the client to override page size."""
    page_size = 20
    page_size_query_param = "page_size"   # ?page_size=10 overrides default
    max_page_size = 100
