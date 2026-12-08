from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Property, Unit
from .serializers import PropertySerializer, UnitSerializer

# Create your views here.

class PropertyView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request,property_id=None):
        # if there is no property id given then return all the properties
        # if property id is given then check if there is property or not
        try:
            if property_id is None:
                properties = Property.objects.all()
                serializer = PropertySerializer(properties, many=True)
                return Response(serializer.data)
            else:
                try:
                    property = Property.objects.get(id=property_id)
                    serializer = PropertySerializer(property)
                    return Response(serializer.data)
                except Property.DoesNotExist:
                    return Response({'error': 'Property not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self,request):
        # create the new property
        serializer = PropertySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UnitView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self,request,property_id):
        # create a unit under the given property
        try:
            property = Property.objects.get(id=property_id)
        except Property.DoesNotExist:
            return Response({'error': 'Property not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = UnitSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(property=property)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self,request):
        # return all units, 
        # can filter by status like ?status=available
        units = Unit.objects.all()
        status_filter = request.query_params.get('status')
        if status_filter:
            units = units.filter(status=status_filter)
        serializer = UnitSerializer(units, many=True)
        return Response(serializer.data)
