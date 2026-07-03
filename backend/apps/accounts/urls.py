from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import MeView

urlpatterns = [
    # POST {username, password} -> {access, refresh}
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    # POST {refresh} -> {access}  (call this when the access token expires)
    path('login/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('me/', MeView.as_view(), name='me'),
]