from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'documents', views.DocumentViewSet)
router.register(r'collections', views.DocumentCollectionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('upload/', views.DocumentUploadView.as_view({'post': 'create'}), name='document-upload'),
    path('process/<int:pk>/', views.ProcessDocumentView.as_view({'get': 'retrieve'}), name='process-document'),
] 