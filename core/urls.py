import debug_toolbar
from django.conf import settings
from django.conf.urls import url
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import path, include
from django_js_reverse.views import urls_js
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions


def get_debug_urls():
    patterns = []
    if settings.DEBUG:
        schema_view = get_schema_view(
            openapi.Info(
                title="CMS API",
                default_version='v1',
                description="CMS REST API",
            ),
            public=False,
            permission_classes=(permissions.IsAuthenticated,),
        )

        patterns = [
            path('__debug__/', include(debug_toolbar.urls)),
            url(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
            url(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
            url(r'^redoc/$', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc')
        ]

    return patterns


urlpatterns = [
    *get_debug_urls(),
    *staticfiles_urlpatterns(),
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),

    path('api-auth/', include('rest_framework.urls')),
    url(r'^jsreverse/$', urls_js, name='js_reverse'),

    path("", include("apps.cms.urls", namespace="cms")),
    path("auth/", include("apps.dan_auth.urls", namespace="dan_auth")),
    path("users/", include("apps.users.urls", namespace="users")),
    path("mails/", include("apps.mails.urls", namespace="mails")),
    path("files/", include("apps.files.urls", namespace="files")),
]

handler403 = "apps.cms.views.handler403"
handler404 = "apps.cms.views.handler404"
handler500 = "apps.cms.views.handler500"
handler503 = "apps.cms.views.handler503"
