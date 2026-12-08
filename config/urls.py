from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from bank import views

handler404 = "bank.views.page_not_found"
handler500 = "bank.views.server_error"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("favicon.ico", RedirectView.as_view(url="/static/favicon.svg", permanent=False)),
    path("", views.home, name="home"),
    path("mcq/", views.mcq_home, name="mcq_home"),
    path("mcq/group/<slug:group_slug>/", views.question_list, name="mcq_group"),
    path("questions/", views.question_list, name="questions"),
    path("written/", views.written_home, name="written_home"),
    path("written/<slug:slug>/", views.written_collection, name="written_collection"),
    path("written/<slug:collection_slug>/<slug:slug>/", views.written_resource, name="written_resource"),
    path("answer/<int:question_id>/", views.submit_answer, name="answer"),
    path("bookmark/<int:question_id>/", views.toggle_bookmark, name="bookmark"),
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="bank/login.html"),
        name="login",
    ),
    path("logout/", views.logout_view, name="logout"),
    path("<path:unmatched_path>", views.page_not_found, name="page_not_found"),
]
