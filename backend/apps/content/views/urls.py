from apps.content.views.config import SiteConfigView

# add inside urlpatterns:
path('config/', SiteConfigView.as_view(), name='site-config'),