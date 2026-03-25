from django.contrib import admin
from django.urls import path
from revoraapp import views
from django.http import HttpResponse

urlpatterns = [
    path('', views.index, name='revoraapp'),
    path('contact', views.contact, name='contact'),
    path('services', views.services, name='services'),  
    path('about', views.about, name='about'),
    path('signup/', views.signup, name='signup'),
    path('signin/', views.signin, name='signin'),
    path('signout/', views.signout, name='signout'),
    path('post_details/',views.post_user_details, name='post_details'),
    path('success/', views.success, name='success'),
    path('posts/', views.user_posts, name='user_posts'),
    path('create_post/', views.create_post, name='create_post'),
    path('create_job/', views.create_job, name='create_job'),
    path('apply_job/<int:job_id>/', views.apply_job, name='apply_job'),
    path('applicant/<int:application_id>/', views.applicant_profile, name='applicant_profile'),
    path('follow_company/<int:company_id>/', views.follow_company, name='follow_company'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('inbox/', views.inbox, name='inbox'),
    path('chat/<int:user_id>/', views.chat_thread, name='chat_thread'),
]
