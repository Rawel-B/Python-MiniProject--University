from rest_framework.decorators import (
    api_view, authentication_classes, permission_classes
)
from rest_framework.response import Response
from rest_framework import status
from .models import Stock, Product, Component, User, Ticket, Sales
from .serializers import StockSerializer
from .serializers import ProductSerializer
# from .serializers import ComponentSerializer
from .serializers import UserSerializer
from .serializers import TicketSerializer
from .serializers import SalesSerializer
import re
import jwt
from django.conf import settings
import traceback
from rest_framework.permissions import IsAuthenticated
from core.middleware.authentication import JWTCookieAuthentication
from django.views.decorators.csrf import csrf_exempt
from mongoengine.queryset.visitor import Q
import datetime
from django.db.models import Sum, F

#=============> Auth <=============#
@api_view(['POST'])
@csrf_exempt
#@authentication_classes([JWTCookieAuthentication])
#@permission_classes([IsAuthenticated])
def login(request):
    try:
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response({
                'success': False,
                'message': 'Email and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        email_regex = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
        if not re.match(email_regex, email):
            return Response({
                'success': False,
                'message': 'Please provide a valid email address'
            }, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects(email=email).first()

        if not user:
            return Response({
                'success': False,
                'message': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)

        print(f"selected user : {user.email} with id : {user.id}")

        is_valid = user.check_password(password)
        if not is_valid:
            return Response({
                'success': False,
                'message': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)
            
        expires = datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        
        access_token = jwt.encode({
            'id': str(user.id),
            'name': user.name,
            'email': user.email,
            'role': user.role,
            'exp': expires,
        }, settings.JWT_SECRET, algorithm="HS256")

        response = Response({
            'success': True,
            'user': {
                'id': str(user.id),
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'exp': expires,
            },
            'accessToken': access_token
        }, status=status.HTTP_200_OK)

        response.set_cookie('token', access_token, max_age=24*60*60, httponly=True, secure=settings.SECURE_COOKIE, samesite='Strict')
        return response

    except Exception as e:
        print('Login error:', e)
        traceback.print_exc()
        return Response({
            'success': False,
            'message': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
@api_view(['POST'])
def logout(request):
    try:
        print("logging out...")
        response = Response({
            'success': True,
            'message': 'Logged out successfully'
        }, status=status.HTTP_200_OK)

        response.delete_cookie('token')

        return response

    except Exception as e:
        traceback.print_exc()
        print('Logout error:', e)
        return Response({
            'success': False,
            'message': 'Error during logout'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def authenticate(view_func):
    """
    Decorator to authenticate JWT token
    """
    def _wrapped_view(request, *args, **kwargs):
        try:
            token = request.COOKIES.get('token')

            if not token:
                return Response({'success': False, 'message': 'Authentication required'}, status=401)

            decoded = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
            request.user_id = decoded["id"]

            user = User.objects.filter(id=decoded["id"]).first()
            if not user:
                return Response({'success': False, 'message': 'User not found'}, status=401)

            request.user = user
            return view_func(request, *args, **kwargs)

        except jwt.ExpiredSignatureError:
            return Response({'success': False, 'message': 'Session expired'}, status=401)
        except jwt.InvalidTokenError:
            return Response({'success': False, 'message': 'Invalid token'}, status=401)
        except Exception as e:
            print('Authentication error:', e)
            return Response({'success': False, 'message': 'Authentication failed'}, status=500)

    return _wrapped_view

@api_view(['GET'])
@authenticate
def getAuthenticatedUser(request):
    try:
        return Response({
            'message': 'Authenticated successfully',
            'user': {
                'id': str(request.user.id),
                'name': request.user.name,
                'email': request.user.email,
                'role': request.user.role,
                'tasks': request.user.tasks,
            }
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print('Error in getAuthenticatedUser:', e)
        return Response({'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authenticate
def generateToken(request):
    try:
        user = request.user
        print("generating token for user : {user.email}")
        
        expires = datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        
        access_token = jwt.encode({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role,
            'exp': expires
        }, settings.JWT_SECRET, algorithm="HS256")

        response = Response({
            'success': True,
            'accessToken': access_token
        }, status=200)

        response.set_cookie('token', access_token, max_age=24*60*60, httponly=True, secure=settings.SECURE_COOKIE, samesite='Strict')

        return response

    except Exception as e:
        print("Token generation error:", e)
        return Response({'success': False, 'message': 'Token generation failed'}, status=500)
    
#=============> Products <=============#
@api_view(['GET'])
def getAllProducts(request):
    try:
        print("fetching products...")
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        #print("Fetched stocks:", serializer.data)
        
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(e)
        return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['DELETE'])
def deleteSelectedProduct(request, id):
    try:
        print(f"deleting product with id : {id}")
        
        if not id:
            return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            product = Product.objects.get(id=id)
        except Product.DoesNotExist:
            return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        deleted_data = ProductSerializer(product).data
        product.delete()

        return Response({
            "message": "Product removed successfully",
            "deletedProduct": deleted_data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print("Delete error:", e)
        return Response({
            "message": "Failed to delete product",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#=============> Stocks <=============#
@api_view(['GET'])
@authentication_classes([])
@permission_classes([])
def getAllStocks(request):
    try:
        stocks = Stock.objects.all()
        serializer = StockSerializer(stocks, many=True)
        print("Fetched stocks:", serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(e)
        return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def getStocksByNumber(request, number):
    try:
        stocks = Stock.objects(number=number)
        serializer = StockSerializer(stocks, many=True)
        print("Fetched stocks:", serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(e)
        return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['DELETE'])
def deleteSelectedStock(request, id):
    try:
        if not id:
            return Response({"message": "Stock ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            stock = Stock.objects.get(id=id)
        except Stock.DoesNotExist:
            return Response({"message": "Stock not found"}, status=status.HTTP_404_NOT_FOUND)

        deleted_data = StockSerializer(stock).data
        stock.delete()

        return Response({
            "message": "Stock removed successfully",
            "deletedStock": deleted_data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print("Delete error:", e)
        return Response({
            "message": "Failed to delete stock",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#=============> Users <=============#
@api_view(['GET'])
def getAllAdmins(request):
    try:
        users = User.objects.filter(role="admin")
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(e)
        return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def getAllWorkers(request):
    try:
        users = User.objects.filter(role__in=["worker", "unauthorized"])
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(e)
        return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def getAllManagers(request):
    try:
        users = User.objects.filter(role="manager")
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(e)
        return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
#@JWTCookieAuthentication
def getUserById(request, id):
    try:
        print(f"getting user with id: {id}")
        user = User.objects.get(id=id)
    except User.DoesNotExist:
        return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = UserSerializer(user)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['DELETE'])
def deleteSelectedUser(request, id):
    try:
        print("deleting user...")
        if not id:
            return Response({"message": "User ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        print("user with current id : {id}")
        try:
            user = User.objects.get(id=id)
        except User.DoesNotExist:
            return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        deleted_data = UserSerializer(user).data
        user.delete()

        return Response({
            "message": "User removed successfully",
            "deletedUser": deleted_data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print("Delete error:", e)
        return Response({
            "message": "Failed to delete user",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PUT'])
def updateCurrentUser(request, email):
    try:
        print("update started...")
        print("req params:", email)
        print("req body:", request.data)
        updates = request.data

        if not email:
            return Response({"message": "email is required"}, status=status.HTTP_400_BAD_REQUEST)

        allowed_updates = ['email', 'name', 'phoneNumber', 'city', 'state', 'country', 'role', 'permission']
        update_fields = {field: updates[field] for field in allowed_updates if field in updates}

        print("update fields:", update_fields)

        # updated_user = User.objects.filter(email=email).update(**update_fields)
        updated_user = User.objects.get(email=email)
        print(f"user to update : {updated_user.email}")
        
        for field, value in update_fields.items():
            setattr(updated_user, field, value)
        updated_user.save()

        if not updated_user:
            return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        #user = User.objects.get(email=email)
        serializer = UserSerializer(updated_user)

        return Response({
            "message": "User updated successfully",
            "updatedUser": serializer.data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print("Update error:", e)
        return Response({
            "message": "Failed to update user",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
#=============> Tickets <=============#
@api_view(['GET'])
def getAllTickets(request):
    try:
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('pageSize', 20))
        sort = request.GET.get('sort', 'createdAt')
        search = request.GET.get('search', '')

        skip = (page - 1) * page_size
        search_filter = Q()

        if search:
            search_filter = Q(email__icontains=search) | Q(subject__icontains=search)

        tickets = Ticket.objects.filter(search_filter).order_by(sort)[skip:skip + page_size]
        total = Ticket.objects.filter(search_filter).count()
        print(f"total tickets found : {total}")
        
        serializer = TicketSerializer(tickets, many=True)

        return Response({ "tickets": serializer.data, "total": total }, status=status.HTTP_200_OK)

    except Exception as e:
        print(e)
        return Response({ "message": str(e) }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def openNewTicket(request):
    try:
        print("received body when sending ticket:", request.data)
        email = request.data.get('email')
        subject = request.data.get('subject')
        message = request.data.get('message')
        type = request.data.get('type', 'Other')

        if not email or not subject or not message:
            return Response({ "message": "Missing required fields." }, status=status.HTTP_400_BAD_REQUEST)

        ticket = Ticket(email=email, subject=subject, type=type, message=message)
        ticket.save()

        serializer = TicketSerializer(ticket)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    except Exception as e:
        print(e)
        return Response({ "message": "Failed to create support ticket." }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PUT'])
def updateCurrentTicket(request, id):
    try:
        status_value = request.data.get('status')

        if not id or not status_value:
            return Response({ "message": "Ticket ID and status are required" }, status=status.HTTP_400_BAD_REQUEST)

        print(f"updating ticket {id} with status: {status_value}")

        try:
            ticket = Ticket.objects.get(id=id)
        except Ticket.DoesNotExist:
            return Response({ "message": "Ticket not found" }, status=status.HTTP_404_NOT_FOUND)

        ticket.status = status_value
        ticket.save()
        serializer = TicketSerializer(ticket)

        return Response({
            "message": f"Ticket status updated to {status_value} successfully",
            "ticket": serializer.data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print("Update error:", e)
        return Response({
            "message": "Failed to update ticket",
            "error": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#=============> Sales <=============#
@api_view(['GET'])
def getAllSalesStats(request):
    try:
        print("getting sales stats...")
        # sales = Sales.objects.all()
        sales = Sales.objects(Q(productId__ne=None))
        serializer = SalesSerializer(sales, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        print(e)
        return Response({ "message": str(e) }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def getSalesStats(request):
    try:
        total_sales = Sales.objects.count()
        print("Total Sales:", total_sales)

        revenue_agg = list(Sales.objects.aggregate([
            {"$project": {"total": {"$multiply": ["$price", "$quantity"]}}},
            {"$group": {"_id": None, "totalRevenue": {"$sum": "$total"}}}
        ]))
        total_revenue = revenue_agg[0]['totalRevenue'] if revenue_agg else 0
        print("Total Revenue:", total_revenue)

        total_products = Product.objects.count()
        print("Total Products:", total_products)

        stock_agg = list(Stock.objects.aggregate([
            {"$project": {"total": {"$multiply": ["$price", "$quantity"]}}},
            {"$group": {"_id": None, "inventoryValue": {"$sum": "$total"}}}
        ]))
        inventory_value = stock_agg[0]['inventoryValue'] if stock_agg else 0

        total_workers = User.objects.filter(role="worker").count()
        print("Total Workers:", total_workers)

        return Response({
            "totalRevenue": total_revenue,
            "totalSales": total_sales,
            "totalProducts": total_products,
            "totalWorkers": total_workers,
            "inventoryValue": inventory_value
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print("Error fetching dashboard stats:", e)
        return Response({ "error": "Failed to fetch dashboard stats" }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)