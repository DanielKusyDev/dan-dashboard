from django.conf import settings

from apps.cms.views import CMSView
from apps.files.mixins import MaxFileSizeViewMixin


class FilesView(MaxFileSizeViewMixin, CMSView):
    perm_rules = {
        "get": "files.view",
        "post": "files.add",
    }
    http_method_names = ["get"]
    template_name = "files/list.html"
    max_size = settings.MAX_FILE_SIZE


class GalleryView(MaxFileSizeViewMixin, CMSView):
    perm_rules = {
        "get": ["images.view_gallery"],
        "post": ["images.add_image"]
    }
    template_name = "images/gallery.html"
    http_method_names = ["get"]
    max_size = settings.MAX_IMAGE_SIZE


class VideoGalleryView(MaxFileSizeViewMixin, CMSView):
    perm_rules = {
        "get": ["videos.view"],
        "post": ["videos.add"]
    }
    template_name = "videos/gallery.html"
    http_method_names = ["get"]
