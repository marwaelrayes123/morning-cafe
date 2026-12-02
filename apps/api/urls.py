from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("coffees/", views.CoffeeListView.as_view(), name="coffee_list"),
    path("coffees/<slug:slug>/", views.CoffeeDetailView.as_view(), name="coffee_detail"),
    path("options/", views.MenuOptionsView.as_view(), name="options"),
    path("orders/", views.OrderCreateView.as_view(), name="order_create"),
    path("orders/quote/", views.QuoteView.as_view(), name="order_quote"),
    path("orders/<str:number>/", views.OrderDetailView.as_view(), name="order_detail"),
]
