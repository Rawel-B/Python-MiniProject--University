from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
import jwt
from django.conf import settings
from ..models import User

# def authenticate(view_func):
#     @wraps(view_func)
#     def _wrapped_view(request, *args, **kwargs):
#         token = None
#         auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        
#         if auth_header.startswith("Bearer "):
#             token = auth_header.split(" ")[1]
#         elif "token" in request.COOKIES:
#             token = request.COOKIES.get("token")
        
#         if token:
#             try:
#                 decoded = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
#                 request.user_id = decoded["id"]
#             except jwt.ExpiredSignatureError:
#                 return JsonResponse({"message": "Token expired"}, status=401)
#             except jwt.InvalidTokenError:
#                 return JsonResponse({"message": "Invalid token"}, status=401)
#             except Exception:
#                 return JsonResponse({"message": "Authentication failed"}, status=500)

#         return view_func(request, *args, **kwargs)  # Call The Original View Function

#     return _wrapped_view

class JWTCookieAuthentication(BaseAuthentication):
    def authenticate(self, request):
        token = request.COOKIES.get('token')
        
        if not token:
            return None

        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
            user = User.objects.get(id=payload['id'])
            return (user, None)
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Session expired')
        except (jwt.InvalidTokenError, User.DoesNotExist):
            raise AuthenticationFailed('Invalid token')