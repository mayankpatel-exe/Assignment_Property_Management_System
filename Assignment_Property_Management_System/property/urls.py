from django.urls import path
from .views import PropertyView, UnitView

urlpatterns = [
    path('', PropertyView.as_view(), name='property-list-create'),
    path('<int:property_id>/', PropertyView.as_view(), name='property-detail'),
    path('<int:property_id>/units/', UnitView.as_view(), name='property-unit-create'),
]

units_urlpatterns = [
    path('', UnitView.as_view(), name='unit-list'),
]
