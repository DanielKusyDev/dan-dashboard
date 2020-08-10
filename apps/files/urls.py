from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import cms_views, cms_api_views

app_name = "files"

router = DefaultRouter()
router.register("images", cms_api_views.ImageViewSet, "images")
router.register("files", cms_api_views.FileViewSet, "files")
router.register("videos", cms_api_views.VideosViewSet, "videos")

urlpatterns = [
    path("images/", cms_views.GalleryView.as_view(), name="images"),
    path("videos/", cms_views.VideoGalleryView.as_view(), name="videos"),
    path("files/", cms_views.FilesView.as_view(), name="files"),
    path("api/cms/", include((router.urls, "apps.files"), namespace="cms_api"))
]
