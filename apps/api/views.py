"""API views: thin, like the web views. Read input -> call a service -> serialize the result."""

from collections.abc import Mapping

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.menu.services import MenuService
from apps.ordering.builder import DraftError
from apps.orders.models import Order
from apps.orders.services import OrderService, PricedDraft

from .exceptions import InvalidOrderError
from .serializers import (
    CoffeeDetailSerializer,
    CoffeeSerializer,
    MilkOptionSerializer,
    OrderSelectionSerializer,
    OrderSerializer,
    QuoteSerializer,
    SizeSerializer,
    SyrupSerializer,
)


class CoffeeListView(APIView):
    """GET /api/v1/coffees/ - coffee types on the menu, each with its lowest price."""

    def get(self, request: Request) -> Response:
        return Response(CoffeeSerializer(MenuService.coffees(), many=True).data)


class CoffeeDetailView(APIView):
    """GET /api/v1/coffees/<slug>/ - one coffee type with its variants."""

    def get(self, request: Request, slug: str) -> Response:
        coffee = get_object_or_404(MenuService.coffee_with_variants(), slug=slug)
        return Response(CoffeeDetailSerializer(coffee).data)


class MenuOptionsView(APIView):
    """GET /api/v1/options/ - milks, syrups and sizes."""

    def get(self, request: Request) -> Response:
        return Response(
            {
                "milks": MilkOptionSerializer(MenuService.milks(), many=True).data,
                "syrups": SyrupSerializer(MenuService.syrups(), many=True).data,
                "sizes": SizeSerializer(MenuService.sizes(), many=True).data,
            }
        )


class QuoteView(APIView):
    """POST /api/v1/orders/quote/ - price a selection. Nothing is saved."""

    def post(self, request: Request) -> Response:
        priced = _price_selection(request.data)
        return Response(QuoteSerializer(priced.quote).data)


class OrderCreateView(APIView):
    """POST /api/v1/orders/ - place a pending order (payment comes next)."""

    def post(self, request: Request) -> Response:
        order = OrderService.place_order(_price_selection(request.data))
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    """GET /api/v1/orders/<number>/ - one order."""

    def get(self, request: Request, number: str) -> Response:
        order = get_object_or_404(Order, number=number)
        return Response(OrderSerializer(order).data)


def _price_selection(data: Mapping[str, object]) -> PricedDraft:
    """Validate the input shape, then let the service apply the menu rules and price it."""
    selection = OrderSelectionSerializer(data=data)
    selection.is_valid(raise_exception=True)
    chosen = selection.validated_data
    try:
        return OrderService.prepare(
            variant_slug=chosen["variant"],
            milk_slug=chosen["milk"] or None,
            size_slug=chosen["size"],
            syrup_slug=chosen["syrup"] or None,
        )
    except DraftError as error:
        raise InvalidOrderError(str(error)) from error
