from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'vector-stores', views.VectorStoreViewSet)
router.register(r'embeddings', views.EmbeddingViewSet)
router.register(r'search-queries', views.SearchQueryViewSet)
router.register(r'rag-sessions', views.RAGSessionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('search/', views.SemanticSearchView.as_view({'post': 'create'}), name='semantic-search'),
    path('chromadb-status/', views.SemanticSearchView.as_view({'get': 'chromadb_status'}), name='chromadb-status'),
    path('chat/', views.RAGChatView.as_view({'post': 'create'}), name='rag-chat'),
    path('embed/', views.EmbedTextView.as_view({'post': 'create'}), name='embed-text'),
] 