from django.urls import path
from .views import MemberView, ContractView

members_urlpatterns = [
    path('', MemberView.as_view(), name='member-list-create'),
]

contracts_urlpatterns = [
    path('', ContractView.as_view(), name='contract-list-create'),
]
