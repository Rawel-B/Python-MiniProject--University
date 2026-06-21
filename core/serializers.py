from rest_framework_mongoengine.serializers import DocumentSerializer
from rest_framework import serializers
from .models import Product
from .models import Component
from .models import Stock
from .models import User
from .models import Ticket
from .models import Sales
        
class StockSerializer(DocumentSerializer):
    class Meta:
        model = Stock
        fields = '__all__'
        
class ProductSerializer(DocumentSerializer):
    class Meta:
        model = Product
        fields = '__all__'
        
# class ComponentSerializer(DocumentSerializer):
#     stock_ref = StockSerializer(read_only=True) # Get All Stocks
#     class Meta:
#         model = Component
#         fields = ['id', 'stock_ref', 'stock_item', 'quantity_needed', 'notes']

class UserSerializer(DocumentSerializer):
    id = serializers.CharField(source='pk', read_only=True)

    class Meta:
        model = User
        fields = '__all__'
        
class TicketSerializer(DocumentSerializer):
    id = serializers.CharField(source='pk', read_only=True)
    
    class Meta:
        model = Ticket
        fields = '__all__'
        
class SalesSerializer(DocumentSerializer):
    class Meta:
        model = Sales
        fields = '__all__'