"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from core.views import login, logout, authenticate, getAuthenticatedUser, generateToken
from core.views import getAllProducts, deleteSelectedProduct
from core.views import getAllStocks, getStocksByNumber, deleteSelectedStock
from core.views import getAllAdmins, getAllWorkers, getAllManagers, getUserById, deleteSelectedUser, updateCurrentUser
from core.views import getAllTickets, openNewTicket, updateCurrentTicket
from core.views import getAllSalesStats, getSalesStats

urlpatterns = [
    #=============> Auth <=============#
    path('api/auth/login/', login),
    path('api/auth/logout/', logout),
    path('api/auth/auth/', authenticate),
    path('api/auth/currentuser/', getAuthenticatedUser),
    path('api/auth/generatetoken/', generateToken),
    #=============> Products <=============#
    path('api/products/', getAllProducts),
    path('api/products/deletebyid/<str:id>/', deleteSelectedProduct),
    #=============> Stocks <=============#
    path('api/stocks/', getAllStocks),
    path('api/stocks/number/<str:number>/', getStocksByNumber),
    path('api/stocks/deletebyid/<str:id>/', deleteSelectedStock),
    #=============> Users <=============#
    path("api/user/admins/", getAllAdmins),
    path("api/user/workers/", getAllWorkers),
    path("api/user/managers/", getAllManagers),
    path("api/user/currentuser/<str:id>/", getUserById),
    path("api/user/deletebyid/<str:id>/", deleteSelectedUser),
    path("api/user/updatebyemail/<str:email>/", updateCurrentUser),
    #=============> Tickets <=============#
    path("api/user/tickets/", getAllTickets),
    path("api/user/openticket/", openNewTicket),
    path("api/user/updateticket/<str:id>/", updateCurrentTicket),
    #=============> Sales <=============#
    path("api/sales/", getAllSalesStats),
    path("api/sales/stats/", getSalesStats),
]
