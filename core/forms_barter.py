from django import forms
from django.db.models import Q
from .models import BarterOffer, BarterMessage, SkillCategory, Tag, BarterRating
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator

class BarterOfferForm(forms.ModelForm):
    """Form for creating and updating barter offers"""
    class Meta:
        model = BarterOffer
        fields = [
            'title', 'description', 'offered_skill', 'offered_skill_category',
            'requested_skill', 'requested_skill_category', 'tags',
            'estimated_hours', 'flexible_timing', 'requires_verification'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input mt-1 block w-full rounded-md border-gray-300 shadow-sm',
                'placeholder': 'e.g., Web Development for Graphic Design'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea mt-1 block w-full rounded-md border-gray-300 shadow-sm',
                'rows': 4,
                'placeholder': 'Describe what you\'re offering and what you\'re looking for in detail...'
            }),
            'offered_skill': forms.TextInput(attrs={
                'class': 'form-input mt-1 block w-full rounded-md border-gray-300 shadow-sm',
                'placeholder': 'e.g., Web Development, Graphic Design, Language Tutoring'
            }),
            'requested_skill': forms.TextInput(attrs={
                'class': 'form-input mt-1 block w-full rounded-md border-gray-300 shadow-sm',
                'placeholder': 'e.g., Mobile App Development, Digital Marketing, Math Tutoring'
            }),
            'estimated_hours': forms.NumberInput(attrs={
                'class': 'form-input mt-1 block w-32 rounded-md border-gray-300 shadow-sm',
                'min': 1,
                'max': 100
            }),
            'flexible_timing': forms.CheckboxInput(attrs={
                'class': 'form-checkbox h-4 w-4 text-indigo-600 transition duration-150 ease-in-out'
            }),
            'requires_verification': forms.CheckboxInput(attrs={
                'class': 'form-checkbox h-4 w-4 text-indigo-600 transition duration-150 ease-in-out'
            }),
        }
        help_texts = {
            'flexible_timing': 'Check if you can be flexible with the schedule',
            'requires_verification': 'Check if you want to verify the other party\'s skills before proceeding',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limit categories to those that make sense for the context
        self.fields['offered_skill_category'].queryset = SkillCategory.objects.all()
        self.fields['requested_skill_category'].queryset = SkillCategory.objects.all()
        self.fields['tags'].widget.attrs.update({'class': 'form-multiselect mt-1 block w-full rounded-md border-gray-300 shadow-sm'})


class BarterMessageForm(forms.ModelForm):
    """Form for sending messages about a barter offer"""
    class Meta:
        model = BarterMessage
        fields = ['message', 'is_counter_offer']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-textarea mt-1 block w-full rounded-md border-gray-300 shadow-sm',
                'rows': 3,
                'placeholder': 'Type your message here...'
            }),
            'is_counter_offer': forms.CheckboxInput(attrs={
                'class': 'form-checkbox h-4 w-4 text-indigo-600 transition duration-150 ease-in-out'
            })
        }
        labels = {
            'is_counter_offer': 'This is a counter-offer',
        }

    def __init__(self, *args, **kwargs):
        self.sender = kwargs.pop('sender', None)
        self.recipient = kwargs.pop('recipient', None)
        self.barter_offer = kwargs.pop('barter_offer', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.sender:
            instance.sender = self.sender
        if self.recipient:
            instance.recipient = self.recipient
        if self.barter_offer:
            instance.barter_offer = self.barter_offer
        if commit:
            instance.save()
        return instance


class BarterRatingForm(forms.ModelForm):
    """Form for rating a completed barter"""
    class Meta:
        model = BarterRating
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-textarea mt-1 block w-full rounded-md border-gray-300 shadow-sm',
                'rows': 3,
                'placeholder': 'Share your experience (optional)'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['rating'].widget = forms.RadioSelect(
            choices=BarterRating.RATING_CHOICES,
            attrs={'class': 'flex flex-col space-y-2'}
        )


class BarterSearchForm(forms.Form):
    """Form for searching and filtering barter offers"""
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md leading-5 bg-white placeholder-gray-500 focus:outline-none focus:placeholder-gray-400 focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm',
            'placeholder': 'Search offers...',
            'type': 'search'
        })
    )
    
    skill_category = forms.ModelChoiceField(
        queryset=SkillCategory.objects.all(),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={
            'class': 'form-select block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md'
        })
    )
    
    status = forms.ChoiceField(
        choices=[('', 'All Statuses')] + BarterOffer.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md'
        })
    )
    
    sort_by = forms.ChoiceField(
        choices=[
            ('-created_at', 'Newest First'),
            ('created_at', 'Oldest First'),
            ('estimated_hours', 'Time Commitment (Low to High)'),
            ('-estimated_hours', 'Time Commitment (High to Low)'),
        ],
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md'
        })
    )
    
    def filter_queryset(self, queryset):
        data = self.cleaned_data
        
        # Text search
        if data.get('q'):
            q = data['q']
            queryset = queryset.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(offered_skill__icontains=q) |
                Q(requested_skill__icontains=q) |
                Q(tags__name__icontains=q)
            ).distinct()
        
        # Filter by category
        if data.get('skill_category'):
            queryset = queryset.filter(
                Q(offered_skill_category=data['skill_category']) |
                Q(requested_skill_category=data['skill_category'])
            )
        
        # Filter by status
        if data.get('status'):
            queryset = queryset.filter(status=data['status'])
        
        # Sort results
        if data.get('sort_by'):
            queryset = queryset.order_by(data['sort_by'])
        
        return queryset
