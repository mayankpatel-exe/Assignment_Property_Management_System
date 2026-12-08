from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Contract, Members
from .serializers import ContractSerializer, MemberSerializer

# Create your views here.

class MemberView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        # return all members
        members = Members.objects.all()
        serializer = MemberSerializer(members, many=True)
        return Response(serializer.data)

    def post(self,request):
        # create a new member
        serializer = MemberSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ContractView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        # return all contracts, if active=true then only active ones
        contracts = Contract.objects.all()
        active = request.query_params.get('active')
        if active is not None and active.lower() in ('true','1','yes'):
            today = timezone.localdate()
            contracts = contracts.filter(start_date__lte=today, end_date__gte=today)
        serializer = ContractSerializer(contracts, many=True)
        return Response(serializer.data)

    def post(self,request):
        # create a new contract and mark the unit as occupied
        serializer = ContractSerializer(data=request.data)
        if serializer.is_valid():
            try:
                contract = serializer.save()
                unit = contract.unit
                unit.status = 'occupied'
                unit.save()
                return Response(ContractSerializer(contract).data, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
