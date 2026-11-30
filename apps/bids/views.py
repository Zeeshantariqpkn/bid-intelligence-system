# apps/bids/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from apps.organizations.models import OrganizationMember
from apps.projects.models import Project
from .models import Bid, BidItem
from .forms import BidUploadForm


def _is_member(user, organization):
    """True if the user is an active member of the organization that owns the project."""
    return OrganizationMember.objects.filter(
        user=user, organization=organization, is_active=True
    ).exists()

@login_required
def upload_bid(request, project_id):
    """Upload bid for project"""
    project = get_object_or_404(Project, pk=project_id)

    # Only members of the project's organization may upload bids
    if not _is_member(request.user, project.organization):
        messages.error(request, 'You do not have permission to upload bids for this project.')
        return redirect('projects:project_list')
    
    if request.method == 'POST':
        form = BidUploadForm(request.POST, request.FILES)
        if form.is_valid():
            bid = form.save(commit=False)
            bid.project = project
            bid.save()
            
            messages.success(request, f'Bid from {bid.contractor_name} uploaded successfully!')
            return redirect('projects:project_detail', pk=project.pk)
    else:
        form = BidUploadForm()
    
    return render(request, 'bids/upload.html', {
        'form': form,
        'project': project
    })

@login_required
def bid_detail(request, bid_id):
    """Bid details"""
    bid = get_object_or_404(Bid, pk=bid_id)
    
    # Only members of the bid's organization may view it
    if not _is_member(request.user, bid.project.organization):
        messages.error(request, 'You do not have permission to view this bid.')
        return redirect('projects:project_list')
    
    return render(request, 'bids/detail.html', {'bid': bid})

@login_required
def bid_delete(request, bid_id):
    """Delete bid"""
    bid = get_object_or_404(Bid, pk=bid_id)
    
    # Only members of the bid's organization may delete it
    if not _is_member(request.user, bid.project.organization):
        messages.error(request, 'You do not have permission to delete this bid.')
        return redirect('projects:project_list')
    
    if request.method == 'POST':
        project_id = bid.project.id
        bid.delete()
        messages.success(request, 'Bid deleted successfully!')
        return redirect('projects:project_detail', pk=project_id)
    
    return render(request, 'bids/confirm_delete.html', {'bid': bid})

def placeholder(request):
    """Placeholder view for testing"""
    return HttpResponse("Bids app is working!")
