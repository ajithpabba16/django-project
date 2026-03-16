from django.urls import path

from . import views

app_name = 'myapp'

urlpatterns = [
    # ── Home ────────────────────────────────────────────────────────────────
    path('', views.index, name='index'),

    # ── Menu ────────────────────────────────────────────────────────────────
    path('menu/', views.menu_list, name='menu_list'),
    path('menu/add/', views.menu_add, name='menu_add'),
    path('menu/<int:item_id>/edit/', views.menu_edit, name='menu_edit'),
    path('menu/<int:item_id>/delete/', views.menu_delete, name='menu_delete'),

    # ── Orders ──────────────────────────────────────────────────────────────
    path('orders/', views.order_list, name='order_list'),
    path('orders/place/', views.order_place, name='order_place'),
    path('orders/<int:order_id>/cancel/', views.order_cancel, name='order_cancel'),
    path('orders/<int:order_id>/status/', views.order_update_status, name='order_update_status'),

    # ── Blog Posts ──────────────────────────────────────────────────────────
    path('blogposts/', views.blogpost_list, name='blogpost_list'),
    path('blogposts/new/', views.blogpost_create, name='blogpost_create'),
    path('blogposts/<int:blogpost_id>/', views.blogpost_detail, name='blogpost_detail'),
    path('blogposts/<int:blogpost_id>/edit/', views.blogpost_edit, name='blogpost_edit'),
    path('blogposts/<int:blogpost_id>/delete/', views.blogpost_delete, name='blogpost_delete'),

    # ── Authentication ───────────────────────────────────────────────────────
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
