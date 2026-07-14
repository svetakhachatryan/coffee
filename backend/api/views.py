from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Category, ContactMessage, MenuItem, NewsletterSubscriber, Review
from .permissions import IsAdminOrReadOnly, IsOwnerOrAdmin
from .serializers import (
    CategorySerializer,
    ContactMessageSerializer,
    MenuItemSerializer,
    NewsletterSubscriberSerializer,
    RegisterSerializer,
    ReviewSerializer,
    UserSerializer,
)

User = get_user_model()


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ — create a new account (public)."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/auth/me/ — the logged-in user's own profile."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class CustomTokenObtainPairView(TokenObtainPairView):
    """POST /api/auth/login/ — obtain JWT access + refresh tokens."""
    pass


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------
class CategoryViewSet(viewsets.ModelViewSet):
    """/api/categories/ — menu filter tabs (Espresso, Filter, Cold, ...)."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = 'slug'


class MenuItemViewSet(viewsets.ModelViewSet):
    """
    /api/menu/ — coffee menu items.
    Public: list & retrieve. Staff only: create/update/delete.
    Supports ?category=<slug> and ?search=<text>.
    """
    queryset = MenuItem.objects.select_related('category').all()
    serializer_class = MenuItemSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ['category__slug', 'tag', 'is_available']
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'created_at']

    def get_queryset(self):
        qs = super().get_queryset()
        if not (self.request.user and self.request.user.is_staff):
            qs = qs.filter(is_available=True)
        return qs


# ---------------------------------------------------------------------------
# Reviews
# ---------------------------------------------------------------------------
class ReviewViewSet(viewsets.ModelViewSet):
    """
    /api/reviews/ — customer reviews.
    Public: list only approved reviews.
    Authenticated users: create their own review.
    Owner/staff: update or delete.
    """
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrAdmin]

    def get_queryset(self):
        qs = Review.objects.select_related('user').all()
        if self.request.user and self.request.user.is_staff:
            return qs
        return qs.filter(is_approved=True)


# ---------------------------------------------------------------------------
# Contact
# ---------------------------------------------------------------------------
class ContactThrottle(AnonRateThrottle):
    scope = 'contact'


class ContactMessageViewSet(viewsets.ModelViewSet):
    """
    /api/contact/ — 'Send a Message' form.
    Public: create only. Staff: list/retrieve/delete to manage inbox.
    """
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    throttle_classes = [ContactThrottle]

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]


# ---------------------------------------------------------------------------
# Newsletter
# ---------------------------------------------------------------------------
class NewsletterThrottle(AnonRateThrottle):
    scope = 'newsletter'


class NewsletterSubscriberViewSet(viewsets.ModelViewSet):
    """
    /api/newsletter/ — 'Stay in the Loop' form.
    Public: create (subscribe) only. Staff: list/delete to manage list.
    """
    queryset = NewsletterSubscriber.objects.all()
    serializer_class = NewsletterSubscriberSerializer
    throttle_classes = [NewsletterThrottle]
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': 'Subscribed successfully.', 'email': serializer.data['email']},
            status=status.HTTP_201_CREATED,
        )
