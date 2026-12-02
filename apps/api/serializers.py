"""Serializers (DTOs): validate API input and shape API output. Money is sent as a string ("48.00")."""

from rest_framework import serializers

from apps.menu.models import Coffee, CoffeeVariant, MilkOption, Size, Syrup
from apps.orders.models import Order

MONEY = {"max_digits": 7, "decimal_places": 2}


# --- Menu ------------------------------------------------------------------------


class CoffeeSerializer(serializers.ModelSerializer):
    from_price = serializers.DecimalField(**MONEY, read_only=True)

    class Meta:
        model = Coffee
        fields = ["slug", "name", "description", "is_iced", "from_price"]


class CoffeeVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoffeeVariant
        fields = ["slug", "name", "description", "price", "contains_milk", "allows_syrup", "is_iced"]


class CoffeeDetailSerializer(serializers.ModelSerializer):
    variants = CoffeeVariantSerializer(source="available_variants", many=True, read_only=True)

    class Meta:
        model = Coffee
        fields = ["slug", "name", "description", "is_iced", "variants"]


class MilkOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MilkOption
        fields = ["slug", "name", "price", "is_plant_based"]


class SyrupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Syrup
        fields = ["slug", "name", "price"]


class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ["slug", "name", "volume_ml", "price"]


# --- Orders ----------------------------------------------------------------------


class OrderSelectionSerializer(serializers.Serializer):
    """What the customer picked, as slugs. Milk and syrup are optional."""

    variant = serializers.SlugField()
    size = serializers.SlugField()
    milk = serializers.SlugField(required=False, allow_blank=True, default="")
    syrup = serializers.SlugField(required=False, allow_blank=True, default="")


class PriceLineSerializer(serializers.Serializer):
    label = serializers.CharField()
    amount = serializers.DecimalField(**MONEY)


class QuoteSerializer(serializers.Serializer):
    lines = PriceLineSerializer(many=True)
    total = serializers.DecimalField(**MONEY)


class OrderSerializer(serializers.ModelSerializer):
    lines = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "number",
            "status",
            "coffee_name",
            "variant_name",
            "milk_name",
            "syrup_name",
            "size_name",
            "lines",
            "total",
            "created_at",
        ]

    def get_lines(self, order: Order) -> list[dict]:
        lines = [{"label": label, "amount": amount} for label, amount in order.price_lines]
        return PriceLineSerializer(lines, many=True).data
