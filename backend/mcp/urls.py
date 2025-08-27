from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tools', views.ToolViewSet)
router.register(r'tool-calls', views.ToolCallViewSet)
router.register(r'tool-sessions', views.ToolSessionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('execute/', views.ExecuteToolView.as_view({'post': 'create'}), name='execute-tool'),
    path('function-call/', views.FunctionCallView.as_view({'post': 'create'}), name='function-call'),
] 