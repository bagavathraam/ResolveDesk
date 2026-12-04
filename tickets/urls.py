from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_ticket, name='create_ticket'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('detail/<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('agent-dashboard/', views.agent_dashboard, name='agent_dashboard'),
    path('agent-ticket/<int:ticket_id>/',views.agent_ticket_detail,name='agent_ticket_detail'),
    path('admin/assign-tickets/', views.assign_ticket, name='assign_ticket'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/all-tickets/', views.admin_all_tickets, name='admin_all_tickets'),
    path('api/tickets/', views.ticket_list_api, name='ticket_list_api'),
    path('api/tickets/<int:pk>/', views.ticket_detail_api, name='ticket_detail_api'),
    path('api/tickets/<int:pk>/comments/',views.ticket_comments_api,name='ticket_comments_api'),
    path('api/tickets/<int:pk>/history/',views.ticket_status_history_api,name='ticket_status_history_api'),

]