from django.urls import path, include
import farming.views as views  # Explicitly import the views module
from django.urls import path
from .views import *
from django.urls import path, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from .views import *

# Swagger schema view
schema_view = get_schema_view(
    openapi.Info(
        title="Smart Pig Farming API",
        default_version="v1",
        description="API for managing pig health records and disease predictions",
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="admin@example.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Existing Web Views
    path("dashboard/", home, name="home"),
    path("", login_view, name="login"),
    path("tables/", tables, name="tables"),
    path("healthdata/", health_data_view, name="healthdata"),
    path("logout/", logout_view, name="logout"),
    path("pigdatabase/", pig_database, name="pig_database"),
    path("datasetview/", dataset_view, name="dataset_view"),
    path("retrainmodel/", retrain_model, name="retrain_model"),
    path("predictions/", prediction_form, name="predictions"),
    path('add-health-data/', add_health_data, name='add_health_data'),
    path("add_pig/", add_pig, name="add_pig"),

    # API Views
    path("api/dashboard/", home_api, name="home_api"),
    path("api/predict_disease/", predict_disease_api, name="predict_disease_api"),
    path("api/post_health_data/", post_health_data_api, name="post_health_data_api"),
    path("api/get_environmental_data/", views.get_environmental_data_api, name="get_environmental_data_api"),
    path("api/post_environmental_data/", views.post_environmental_data_api, name="post_environmental_data_api"),
    path("api/get_automated_feeder_data/", views.get_automated_feeder_data_api, name="get_automated_feeder_data_api"),
    path("api/post_automated_feeder_data/", views.post_automated_feeder_data_api, name="post_automated_feeder_data_api"),
    path("api/get_disease_predictions/", views.get_disease_predictions_api, name="get_disease_predictions_api"),
    path("api/predict_disease/", views.predict_disease_api, name="predict_disease_api"),

    # Swagger Documentation
    re_path(r"^swagger(?P<format>\.json|\.yaml)$", schema_view.without_ui(cache_timeout=0), name="schema-json"),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
]
