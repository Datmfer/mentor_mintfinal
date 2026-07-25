from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse, Http404, HttpResponseForbidden
from django.views.decorators.http import require_http_methods, require_POST, require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .models import BarterOffer, BarterMessage, BarterRating, SkillCategory, Notification, UserProfile
from .forms_barter import BarterOfferForm, BarterMessageForm, BarterRatingForm, BarterSearchForm
from .decorators import role_required

@login_required
def barter_list(request):
    """List all barter offers with search and filtering"""
    offers = BarterOffer.objects.select_related('student').order_by('-created_at')
    search_form = BarterSearchForm(request.GET or None)
    
    if search_form.is_valid():
        offers = search_form.filter_queryset(offers)
    
    paginator = Paginator(offers, 10)
    page = request.GET.get('page', 1)
    
    try:
        offers_page = paginator.page(page)
    except (PageNotAnInteger, EmptyPage):
        offers_page = paginator.page(1)
    
    return render(request, 'barter/barter_list.html', {
        'offers': offers_page,
        'search_form': search_form,
        'categories': SkillCategory.objects.all(),
    })

@login_required
@role_required(allowed_roles=['student'])
def barter_create(request):
    """Create a new barter offer"""
    if request.method == 'POST':
        form = BarterOfferForm(request.POST, request.FILES)
        if form.is_valid():
            barter = form.save(commit=False)
            barter.student = request.user
            barter.save()
            form.save_m2m()
            messages.success(request, 'Barter offer created!')
            return redirect('barter:detail', pk=barter.pk)
    else:
        form = BarterOfferForm()
    
    return render(request, 'barter/barter_form.html', {'form': form})

@login_required
def barter_edit(request, pk):
    """Edit an existing barter offer"""
    barter_offer = get_object_or_404(BarterOffer, pk=pk)
    
    # Only the offer creator can edit
    if request.user != barter_offer.student:
        messages.error(request, 'You are not authorized to edit this offer.')
        return redirect('barter:detail', pk=pk)
    
    if request.method == 'POST':
        form = BarterOfferForm(request.POST, request.FILES, instance=barter_offer)
        if form.is_valid():
            barter = form.save(commit=False)
            barter.updated_at = timezone.now()
            barter.save()
            form.save_m2m()
            messages.success(request, 'Barter offer updated successfully!')
            return redirect('barter:detail', pk=barter.pk)
    else:
        form = BarterOfferForm(instance=barter_offer)
    
    return render(request, 'barter/barter_form.html', {
        'form': form,
        'title': 'Edit Barter Offer',
        'barter_offer': barter_offer
    })

@login_required
def barter_detail(request, pk):
    """View a single barter offer"""
    offer = get_object_or_404(BarterOffer, pk=pk)
    message_form = BarterMessageForm()
    
    return render(request, 'barter/barter_detail.html', {
        'offer': offer,
        'message_form': message_form,
        'can_rate': (request.user != offer.student and 
                    offer.status == 'completed' and
                    not BarterRating.objects.filter(
                        barter_offer=offer, 
                        rater=request.user
                    ).exists())
    })

@login_required
def barter_send_message(request, pk):
    """Handle sending a message for a barter offer"""
    barter_offer = get_object_or_404(BarterOffer, pk=pk)
    
    # Ensure the user is not the offer creator (they can only reply to existing conversations)
    if request.user == barter_offer.student:
        messages.error(request, 'Please reply to existing messages instead of starting a new conversation.')
        return redirect('barter:detail', pk=pk)
    
    # Get the recipient (always the offer creator for new messages)
    recipient = barter_offer.student
    
    if request.method == 'POST':
        form = BarterMessageForm(request.POST)
        
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.recipient = recipient
            message.barter_offer = barter_offer
            message.save()
            
            # Create notification for the recipient
            Notification.objects.create(
                recipient=recipient,
                actor=request.user,
                verb='sent you a message about',
                target=barter_offer,
                description=message.content[:100]
            )
            
            messages.success(request, 'Your message has been sent!')
            return redirect('barter:detail', pk=pk)
    else:
        # For GET request, show the message form
        form = BarterMessageForm()
    
    return render(request, 'barter/barter_message_form.html', {
        'form': form,
        'offer': barter_offer,
        'recipient': recipient
    })
@login_required
@require_http_methods(['POST'])
def barter_update_status(request, pk, status):
    """
    Update the status of a barter offer.
    Allowed statuses: 'open', 'pending', 'in_progress', 'completed', 'closed'
    """
    barter_offer = get_object_or_404(BarterOffer, pk=pk)
    
    # Only the offer creator can update the status
    if request.user != barter_offer.student:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse(
                {'error': 'You are not authorized to update this offer'}, 
                status=403
            )
        messages.error(request, 'You are not authorized to update this offer.')
        return redirect('barter:detail', pk=pk)
    
    # Validate the status
    valid_statuses = dict(BarterOffer.STATUS_CHOICES).keys()
    if status not in valid_statuses:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse(
                {'error': 'Invalid status provided'}, 
                status=400
            )
        messages.error(request, 'Invalid status provided.')
        return redirect('barter:detail', pk=pk)
    
    # Update the status
    old_status = barter_offer.status
    barter_offer.status = status
    barter_offer.save()
    
    # Create notifications for users who messaged about this offer if status is terminal
    if status in ['completed', 'closed']:
        # Get all unique users who sent or received messages about this offer (excluding the offer creator)
        interested_users = UserProfile.objects.filter(
            Q(barter_messages_sent__barter_offer=barter_offer) |
            Q(barter_messages_received__barter_offer=barter_offer)
        ).exclude(id=barter_offer.student.id).distinct()
        
        for user in interested_users:
            Notification.objects.create(
                recipient=user,
                notification_type='barter_status',
                message=f'Barter offer "{barter_offer.title}" has been {status}.',
                related_object=barter_offer
            )
    
    # Prepare response
    response_data = {
        'success': True,
        'new_status': status,
        'status_display': barter_offer.get_status_display(),
        'message': f'Status updated to {barter_offer.get_status_display()}.'
    }
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse(response_data)
    
    messages.success(request, response_data['message'])
    return redirect('barter:detail', pk=pk)

@login_required
@require_http_methods(['POST'])
def barter_rate(request, pk):
    """
    Handle rating a completed barter offer.
    Only the other party in the barter can rate.
    """
    barter_offer = get_object_or_404(BarterOffer, pk=pk)
    
    # Ensure the barter is completed
    if barter_offer.status != 'completed':
        messages.error(request, 'You can only rate completed barter offers.')
        return redirect('barter:detail', pk=pk)
    
    # Ensure the user is one of the parties in the barter
    if request.user not in [barter_offer.student, *barter_offer.interested_users.all()]:
        messages.error(request, 'You are not authorized to rate this barter offer.')
        return redirect('barter:detail', pk=pk)
    
    # Ensure the user hasn't already rated
    if BarterRating.objects.filter(barter_offer=barter_offer, rater=request.user).exists():
        messages.error(request, 'You have already rated this barter offer.')
        return redirect('barter:detail', pk=pk)
    
    form = BarterRatingForm(request.POST)
    if form.is_valid():
        rating = form.save(commit=False)
        rating.barter_offer = barter_offer
        rating.rater = request.user
        rating.rated_user = barter_offer.student if request.user != barter_offer.student else barter_offer.interested_users.first()
        rating.save()
        
        messages.success(request, 'Thank you for your rating!')
    else:
        messages.error(request, 'Invalid rating. Please try again.')
    
    return redirect('barter:detail', pk=pk)
@login_required
def barter_messages(request, pk):
    """
    Display the message thread for a specific barter offer.
    Only the barter participants can view the messages.
    """
    barter_offer = get_object_or_404(BarterOffer, pk=pk)
    
    # Ensure the user is either the offer creator or an interested user
    if request.user != barter_offer.student and request.user not in barter_offer.interested_users.all():
        messages.error(request, 'You are not authorized to view these messages.')
        return redirect('barter:detail', pk=pk)
    
    # Get all messages for this barter offer
    messages_list = BarterMessage.objects.filter(barter_offer=barter_offer).order_by('created_at')
    
    # Mark messages as read
    if request.user == barter_offer.student:
        # Mark all messages from interested users as read
        BarterMessage.objects.filter(
            barter_offer=barter_offer,
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
    else:
        # Mark messages from the offer creator as read
        BarterMessage.objects.filter(
            barter_offer=barter_offer,
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
    
    return render(request, 'barter/barter_messages.html', {
        'barter_offer': barter_offer,
        'messages': messages_list,
        'message_form': BarterMessageForm(),
    })

@login_required
def barter_matches(request):
    """
    Display potential matches for the user's barter offers.
    Matches are based on skills and interests.
    """
    # Get user's active barter offers
    user_offers = BarterOffer.objects.filter(
        student=request.user,
        status__in=['open', 'pending']
    )
    
    # Get all other open barter offers that could be potential matches
    potential_matches = BarterOffer.objects.exclude(
        student=request.user
    ).filter(
        status__in=['open', 'pending']
    )
    
    # Simple matching based on skills (this can be enhanced)
    matches = []
    for offer in user_offers:
        for match in potential_matches:
            # Check if there's any skill overlap
            if offer.skills_offered.filter(id__in=match.skills_wanted.all()).exists() or \
               offer.skills_wanted.filter(id__in=match.skills_offered.all()).exists():
                matches.append({
                    'your_offer': offer,
                    'matching_offer': match,
                    'match_score': 50  # Simple score, can be enhanced
                })
    
    return render(request, 'barter/barter_matches.html', {
        'matches': matches,
    })

@login_required
@require_POST
def barter_delete(request, pk):
    """Delete a barter offer (only by creator)"""
    barter = get_object_or_404(BarterOffer, pk=pk)
    
    # Only allow creator to delete
    if barter.student != request.user:
        messages.error(request, 'You can only delete your own barter offers.')
        return redirect('barter:detail', pk=pk)
    
    # Don't allow deletion if there are active exchanges
    if barter.status in ['in_progress', 'completed']:
        messages.error(request, 'Cannot delete barter offers that are in progress or completed.')
        return redirect('barter:detail', pk=pk)
    
    barter_title = barter.title
    barter.delete()
    messages.success(request, f'Barter offer "{barter_title}" has been deleted successfully.')
    return redirect('barter:list')
