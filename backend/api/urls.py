from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from .views import (
    CategoryViewSet,
    ContactMessageViewSet,
    CustomTokenObtainPairView,
    MeView,
    MenuItemViewSet,
    NewsletterSubscriberViewSet,
    RegisterView,
    ReviewViewSet,
)

router = DefaultRouter()
router.register('categories', CategoryViewSet, basename='category')
router.register('menu', MenuItemViewSet, basename='menuitem')
router.register('reviews', ReviewViewSet, basename='review')
router.register('contact', ContactMessageViewSet, basename='contactmessage')
router.register('newsletter', NewsletterSubscriberViewSet, basename='newslettersubscriber')

urlpatterns = [
    # JWT auth
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='auth-login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='auth-token-refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='auth-token-verify'),
    path('auth/me/', MeView.as_view(), name='auth-me'),

    # Resources
    path('', include(router.urls)),
]
