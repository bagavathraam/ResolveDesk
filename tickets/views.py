from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import TicketForm, TicketCommentForm
from .models import Ticket, TicketStatusHistory, TicketComment
from django.contrib.auth import get_user_model
from django.db.models import Count
from django.db.models import Q
from django.core.paginator import Paginator
from datetime import timedelta
from django.utils import timezone
from .email_utils import send_notification_email
from .ai_categorizer import predict_category_with_confidence
from .ai_categorizer import predict_category_with_confidence

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .serializers import TicketSerializer, TicketCommentSerializer, TicketStatusHistorySerializer
from .models import Ticket, TicketComment

from rest_framework.generics import get_object_or_404

from rest_framework.pagination import PageNumberPagination
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse
from drf_spectacular.utils import (extend_schema, extend_schema_view, OpenApiResponse, OpenApiParameter,)

from django.contrib import messages


@login_required
def create_ticket(request):

    if request.method == 'POST':
        form = TicketForm(request.POST)

        if form.is_valid():
            ticket = form.save(commit=False)

            # AI category prediction
            prediction = predict_category_with_confidence(
                ticket.title,
                ticket.description
            )

            # Assign predicted category or fallback category
            ticket.category = prediction['category']

            # Assign ticket to logged-in customer
            ticket.customer = request.user

            # Set SLA based on ticket priority
            sla_hours = {
                'urgent': 2,
                'high': 6,
                'medium': 24,
                'low': 48,
            }

            ticket.sla_deadline = timezone.now() + timedelta(
                hours=sla_hours[ticket.priority]
            )

            # Save ticket
            ticket.save()

            # Create ticket status history
            TicketStatusHistory.objects.create(
                ticket=ticket,
                old_status=None,
                new_status=ticket.status,
                changed_by=request.user
            )

            # Send ticket creation email
            send_notification_email(
                subject='Your Support Ticket Has Been Created',
                message=f'Hello {request.user.username},\n\n'
                        f'Your ticket "{ticket.title}" has been created successfully.\n'
                        f'Ticket ID: {ticket.id}\n'
                        f'Priority: {ticket.priority}\n\n'
                        f'Thank you for contacting ResolveDesk.',
                recipient_email=request.user.email
            )

            # Check whether manual category review is required
            if prediction['needs_review']:
                messages.warning(
                    request,
                    'AI could not confidently identify your ticket category. '
                    'It has been temporarily assigned to General '
                    'and requires manual review.'
                )

            return redirect('my_tickets')

    else:
        form = TicketForm()

    return render(request, 'tickets/create_ticket.html', {
        'form': form
    })

@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(customer=request.user).order_by('-created_at')

    return render(request, 'tickets/my_tickets.html', {
        'tickets': tickets
    })

@login_required
def ticket_detail(request, ticket_id):

    ticket = get_object_or_404(
        Ticket,
        id=ticket_id,
        customer=request.user
    )

    if request.method == 'POST':
        comment_form = TicketCommentForm(request.POST)

        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.ticket = ticket
            comment.sender = request.user
            comment.save()

            return redirect('ticket_detail', ticket_id=ticket.id)

    else:
        comment_form = TicketCommentForm()

    status_history = TicketStatusHistory.objects.filter(
        ticket=ticket
    ).select_related('changed_by')

    comments = TicketComment.objects.filter(
        ticket=ticket
    ).select_related('sender')

    return render(request, 'tickets/ticket_detail.html', {
        'ticket': ticket,
        'status_history': status_history,
        'comments': comments,
        'comment_form': comment_form
    })

@login_required
def agent_dashboard(request):

    if request.user.role not in ['agent', 'admin']:
        return redirect('my_tickets')

    if request.user.role == 'admin':
        tickets = Ticket.objects.all().order_by('-created_at')
    else:
        tickets = Ticket.objects.filter(
            assigned_to=request.user
        ).order_by('-created_at')

    context = {
        'tickets': tickets,
        'open_count': tickets.filter(status='open').count(),
        'progress_count': tickets.filter(status='in_progress').count(),
        'resolved_count': tickets.filter(status='resolved').count(),
    }

    return render(request, 'tickets/agent_dashboard.html', context)

@login_required
def admin_all_tickets(request):

    if request.user.role != 'admin':
        return redirect('my_tickets')

    tickets = Ticket.objects.all().order_by('-created_at')

    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    category_filter = request.GET.get('category', '')

    if search_query:
        tickets = tickets.filter(
            Q(title__icontains=search_query) |
            Q(customer__username__icontains=search_query)
        )

    if status_filter:
        tickets = tickets.filter(status=status_filter)

    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)

    if category_filter:
        tickets = tickets.filter(category=category_filter)  

    # Pagination
    paginator = Paginator(tickets, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Calculate SLA status for each ticket
    
    now = timezone.now()
    
    for ticket in page_obj:
        
        if not ticket.sla_deadline:
            ticket.sla_status = 'Not Set'
            
        elif ticket.sla_breached:
            ticket.sla_status = 'Completed Late'
            
        elif ticket.status in ['resolved', 'closed']:
            ticket.sla_status = 'Completed Within SLA'
            
        elif now > ticket.sla_deadline:
            ticket.sla_status = 'SLA Breached'
            
        else:
            ticket.sla_status = 'Within SLA'

    context = {
        'tickets': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'category_filter': category_filter,
    }

    return render(request, 'tickets/admin_all_tickets.html', context)


@login_required
def agent_ticket_detail(request, ticket_id):

    if request.user.role not in ['agent', 'admin']:
        return redirect('my_tickets')

    if request.user.role == 'admin':
        ticket = get_object_or_404(Ticket, id=ticket_id)
    else:
        ticket = get_object_or_404(
            Ticket,
            id=ticket_id,
            assigned_to=request.user
        )

    if request.method == 'POST':

        # Update Ticket Category
        if 'category' in request.POST:

            new_category = request.POST.get('category')

            valid_categories = dict(Ticket.CATEGORY_CHOICES)

            if new_category in valid_categories:

                if new_category != ticket.category:

                    ticket.category = new_category
                    ticket.save(update_fields=['category'])

                    messages.success(
                        request,
                        'Ticket category updated successfully.'
                    )

                else:
                    messages.info(
                        request,
                        'The selected category is already assigned.'
                    )

            else:
                messages.error(
                    request,
                    'Invalid ticket category selected.'
                )

        # Update Ticket Status
        elif 'status' in request.POST:

            new_status = request.POST.get('status')

            valid_statuses = [
                'open',
                'in_progress',
                'resolved',
                'closed'
            ]

            if new_status in valid_statuses and new_status != ticket.status:

                old_status = ticket.status
                ticket.status = new_status

                # Check whether SLA was breached
                if new_status in ['resolved', 'closed']:
                    if ticket.sla_deadline and timezone.now() > ticket.sla_deadline:
                        ticket.sla_breached = True

                ticket.save()

                TicketStatusHistory.objects.create(
                    ticket=ticket,
                    old_status=old_status,
                    new_status=new_status,
                    changed_by=request.user
                )

                # Send email to customer
                send_notification_email(
                    subject='Your Ticket Status Has Been Updated',
                    message=f'Hello {ticket.customer.username},\n\n'
                            f'The status of your support ticket has been updated.\n'
                            f'Ticket ID: {ticket.id}\n'
                            f'Title: {ticket.title}\n'
                            f'Previous Status: {old_status}\n'
                            f'New Status: {ticket.get_status_display()}\n\n'
                            f'Please log in to ResolveDesk to view your ticket.',
                    recipient_email=ticket.customer.email
                )

        # Add Ticket Comment
        elif 'message' in request.POST:

            comment_form = TicketCommentForm(request.POST)

            if comment_form.is_valid():

                comment = comment_form.save(commit=False)
                comment.ticket = ticket
                comment.sender = request.user
                comment.save()

                # Send email to customer when agent replies
                if request.user.role == 'agent':

                    send_notification_email(
                        subject='New Reply to Your Support Ticket',
                        message=f'Hello {ticket.customer.username},\n\n'
                                f'Your support ticket has received a new reply.\n'
                                f'Ticket ID: {ticket.id}\n'
                                f'Title: {ticket.title}\n'
                                f'Reply: {comment.message}\n\n'
                                f'Please log in to ResolveDesk to view the ticket.',
                        recipient_email=ticket.customer.email
                    )

        return redirect('agent_ticket_detail', ticket_id=ticket.id)

    else:
        comment_form = TicketCommentForm()

    status_history = TicketStatusHistory.objects.filter(
        ticket=ticket
    ).select_related('changed_by')

    comments = TicketComment.objects.filter(
        ticket=ticket
    ).select_related('sender')

    if not ticket.sla_deadline:
        sla_status = 'Not Set'

    elif ticket.sla_breached:
        sla_status = 'Completed Late'

    elif ticket.status in ['resolved', 'closed']:
        sla_status = 'Completed Within SLA'

    elif timezone.now() > ticket.sla_deadline:
        sla_status = 'SLA Breached'

    else:
        sla_status = 'Within SLA'

    return render(request, 'tickets/agent_ticket_detail.html', {
        'ticket': ticket,
        'status_history': status_history,
        'comments': comments,
        'comment_form': comment_form,
        'sla_status': sla_status
    })


@login_required
def assign_ticket(request):

    if request.user.role != 'admin':
        return redirect('my_tickets')

    User = get_user_model()

    tickets = Ticket.objects.all().order_by('-created_at')

    agents = User.objects.filter(role='agent')

    if request.method == 'POST':

        ticket_id = request.POST.get('ticket_id')
        agent_id = request.POST.get('agent_id')

        ticket = get_object_or_404(Ticket, id=ticket_id)

        previous_agent = ticket.assigned_to

        if agent_id:
            agent = get_object_or_404(
                User,
                id=agent_id,
                role='agent'
            )
            ticket.assigned_to = agent
        else:
            ticket.assigned_to = None

        ticket.save()

        # Send email to newly assigned agent
        if ticket.assigned_to and previous_agent != ticket.assigned_to:

            send_notification_email(
                subject='New Support Ticket Assigned',
                message=f'Hello {ticket.assigned_to.username},\n\n'
                        f'A new support ticket has been assigned to you.\n'
                        f'Ticket ID: {ticket.id}\n'
                        f'Title: {ticket.title}\n'
                        f'Priority: {ticket.priority}\n\n'
                        f'Please log in to ResolveDesk to review the ticket.',
                recipient_email=ticket.assigned_to.email
            )

        return redirect('assign_ticket')

    return render(request, 'tickets/assign_ticket.html', {
        'tickets': tickets,
        'agents': agents
    })

@login_required
def admin_dashboard(request):

    if request.user.role != 'admin':
        return redirect('my_tickets')

    User = get_user_model()

    tickets = Ticket.objects.all()

    now = timezone.now()

    active_tickets = tickets.exclude(
        status__in=['resolved', 'closed']
    )

    context = {
        'total_tickets': tickets.count(),
        'open_count': tickets.filter(status='open').count(),
        'progress_count': tickets.filter(status='in_progress').count(),
        'resolved_count': tickets.filter(status='resolved').count(),
        'closed_count': tickets.filter(status='closed').count(),
        'total_agents': User.objects.filter(role='agent').count(),
        'recent_tickets': tickets.order_by('-created_at')[:5],

        # SLA Monitoring
        'within_sla_count': active_tickets.filter(
            sla_deadline__gte=now
        ).count(),
        
        'breached_sla_count': tickets.filter(
        Q(
            sla_deadline__lt=now,
            status__in=['open', 'in_progress']
        ) |
        Q(sla_breached=True)
        ).count(),

        'completed_count': tickets.filter(
            status__in=['resolved', 'closed']
        ).count(),

        'approaching_deadline_count': active_tickets.filter(
            sla_deadline__gte=now,
            sla_deadline__lte=now + timedelta(hours=2)
        ).count(),
        
    }

    return render(request, 'tickets/admin_dashboard.html', context)



@extend_schema_view(
    get=extend_schema(
        summary="List and Search Tickets",
        description=(
            "Retrieve tickets based on user role. "
            "Supports filtering by status and priority, "
            "searching by title, description or customer username, "
            "sorting and pagination."
        ),
        parameters=[
            OpenApiParameter(
                name='status',
                type=str,
                description='Filter tickets by status.'
            ),
            OpenApiParameter(
                name='priority',
                type=str,
                description='Filter tickets by priority.'
            ),
            OpenApiParameter(
                name='search',
                type=str,
                description='Search by title, description or customer username.'
            ),
            OpenApiParameter(
                name='ordering',
                type=str,
                description='Sort by created_at, updated_at or title. Use - for descending order.'
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="Paginated list of tickets."
            ),
            403: OpenApiResponse(
                description="Authentication or permission denied."
            ),
        }
    ),

    post=extend_schema(
        summary="Create New Ticket",
        description="Create a new support ticket. Only customers can create tickets.",
        request=TicketSerializer,
        responses={
            201: TicketSerializer,
            400: OpenApiResponse(
                description="Invalid input data."
            ),
            403: OpenApiResponse(
                description="Only customers can create tickets."
            ),
        }
    ),
)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def ticket_list_api(request):

    # GET: Retrieve tickets
    if request.method == 'GET':

        # Role-based ticket access
        if request.user.role == 'admin':
            tickets = Ticket.objects.all()

        elif request.user.role == 'agent':
            tickets = Ticket.objects.filter(assigned_to=request.user)

        else:
            tickets = Ticket.objects.filter(customer=request.user)

        # Filter by status
        status_filter = request.query_params.get('status')

        if status_filter:
            tickets = tickets.filter(status=status_filter)

        # Filter by priority
        priority_filter = request.query_params.get('priority')

        if priority_filter:
            tickets = tickets.filter(priority=priority_filter)

        # Search by title, description or customer username
        search_query = request.query_params.get('search')

        if search_query:
            tickets = tickets.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(customer__username__icontains=search_query)
            )

        # Apply sorting
        ordering = request.query_params.get(
            'ordering',
            '-created_at'
        )

        allowed_orderings = [
            'created_at',
            '-created_at',
            'updated_at',
            '-updated_at',
            'title',
            '-title',
        ]

        if ordering in allowed_orderings:
            tickets = tickets.order_by(ordering)
        else:
            tickets = tickets.order_by('-created_at')

        # Apply pagination
        paginator = PageNumberPagination()
        paginator.page_size = 5

        paginated_tickets = paginator.paginate_queryset(
            tickets,
            request
        )

        serializer = TicketSerializer(
            paginated_tickets,
            many=True
        )

        return paginator.get_paginated_response(serializer.data)

    # POST: Create a new ticket
    elif request.method == 'POST':

        if request.user.role != 'customer':
            return Response(
                {'error': 'Only customers can create tickets.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = TicketSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(customer=request.user)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

@extend_schema_view(
    get=extend_schema(
        summary="Retrieve Ticket",
        description="Retrieve a ticket by ID.",
        responses={
            200: TicketSerializer,
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Ticket not found."),
        }
    ),
    put=extend_schema(
        summary="Update Ticket",
        description="Completely update an existing ticket.",
        request=TicketSerializer,
        responses={
            200: TicketSerializer,
            400: OpenApiResponse(description="Invalid input data."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Ticket not found."),
        }
    ),
    patch=extend_schema(
        summary="Partially Update Ticket",
        description="Update selected fields of an existing ticket.",
        request=TicketSerializer,
        responses={
            200: TicketSerializer,
            400: OpenApiResponse(description="Invalid input data."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Ticket not found."),
        }
    ),
    delete=extend_schema(
        summary="Delete Ticket",
        description="Delete an existing ticket. Only administrators can delete tickets.",
        responses={
            200: OpenApiResponse(description="Ticket deleted successfully."),
            403: OpenApiResponse(description="Permission denied."),
            404: OpenApiResponse(description="Ticket not found."),
        }
    ),
)

@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def ticket_detail_api(request, pk):

    ticket = get_object_or_404(Ticket, pk=pk)

    # Permission check
    if request.user.role == 'customer':
        if ticket.customer != request.user:
            return Response(
                {'error': 'You cannot access this ticket.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if request.method != 'GET':
            return Response(
                {'error': 'Customers cannot modify tickets through this API.'},
                status=status.HTTP_403_FORBIDDEN
            )

    elif request.user.role == 'agent':
        if ticket.assigned_to != request.user:
            return Response(
                {'error': 'You can only access tickets assigned to you.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if request.method == 'DELETE':
            return Response(
                {'error': 'Agents cannot delete tickets.'},
                status=status.HTTP_403_FORBIDDEN
            )

    elif request.user.role != 'admin':
        return Response(
            {'error': 'Permission denied.'},
            status=status.HTTP_403_FORBIDDEN
        )

    # GET
    if request.method == 'GET':
        serializer = TicketSerializer(ticket)
        return Response(serializer.data)

    # DELETE
    if request.method == 'DELETE':
        ticket.delete()
        return Response(
            {'message': 'Ticket deleted successfully.'},
            status=status.HTTP_200_OK
        )

    # PUT / PATCH
    serializer = TicketSerializer(
        ticket,
        data=request.data,
        partial=(request.method == 'PATCH'),
        context={'request': request}
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )



@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def ticket_comments_api(request, pk):

    ticket = get_object_or_404(Ticket, pk=pk)

    # Check ticket access
    if request.user.role == 'customer':
        if ticket.customer != request.user:
            return Response(
                {'error': 'You cannot access this ticket.'},
                status=status.HTTP_403_FORBIDDEN
            )

    elif request.user.role == 'agent':
        if ticket.assigned_to != request.user:
            return Response(
                {'error': 'You can only access tickets assigned to you.'},
                status=status.HTTP_403_FORBIDDEN
            )

    elif request.user.role != 'admin':
        return Response(
            {'error': 'Permission denied.'},
            status=status.HTTP_403_FORBIDDEN
        )

    # GET: Retrieve comments
    if request.method == 'GET':

        comments = ticket.comments.all()

        serializer = TicketCommentSerializer(
            comments,
            many=True
        )

        return Response(serializer.data)

    # POST: Add a comment
    if request.method == 'POST':

        serializer = TicketCommentSerializer(
            data=request.data
        )

        if serializer.is_valid():
            serializer.save(
                ticket=ticket,
                sender=request.user
            )

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

@extend_schema(
    summary="Retrieve Ticket Status History",
    description=(
        "Retrieve the complete status change history of a ticket. "
        "Customers can access their own tickets, "
        "agents can access tickets assigned to them, "
        "and admins can access all tickets."
    ),
    responses={
        200: TicketStatusHistorySerializer(many=True),
        403: OpenApiResponse(description="Permission denied."),
        404: OpenApiResponse(description="Ticket not found."),
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ticket_status_history_api(request, pk):

    ticket = get_object_or_404(Ticket, pk=pk)

    # Check ticket access
    if request.user.role == 'customer':
        if ticket.customer != request.user:
            return Response(
                {'error': 'You cannot access this ticket.'},
                status=status.HTTP_403_FORBIDDEN
            )

    elif request.user.role == 'agent':
        if ticket.assigned_to != request.user:
            return Response(
                {'error': 'You can only access tickets assigned to you.'},
                status=status.HTTP_403_FORBIDDEN
            )

    elif request.user.role != 'admin':
        return Response(
            {'error': 'Permission denied.'},
            status=status.HTTP_403_FORBIDDEN
        )

    history = ticket.status_history.select_related(
        'changed_by'
    )

    serializer = TicketStatusHistorySerializer(
        history,
        many=True
    )

    return Response(serializer.data)