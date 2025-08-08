from django.contrib import admin
from django.urls import path
from userauth import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home, name='home'),
    path('loginn/', views.loginn, name='loginn'),
    path('signup/', views.signup, name='signup'),
    path('logoutt/', views.logoutt, name='logoutt'),
    path('upload', views.upload, name='upload'),
    path('like-post/<int:id>/', views.likes, name='like-post'),
    # Removed invalid path with '#' - use a proper path instead:
    path('post/<int:id>/', views.home_post, name='home-post'),

    path('explore/', views.explore, name='explore'),
    path('profile/<str:id_user>/', views.profile, name='profile'),
    path('delete/<int:id>/', views.delete, name='delete'),
    path('search-results/', views.search_results, name='search_results'),
    path('follow', views.follow, name='follow'),
    path('post-job/', views.post_job, name='post_job'),
    path('jobs/', views.view_jobs, name='view_jobs'),
    path('profile/', views.profile_view, name='profile_view'),
    path('settings/', views.settings_view, name='settings'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('admin/', admin.site.urls),  # add admin route if missing
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
