from django import forms
from .models import Ticket

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['name', 'branch', 'email', 'contact', 'dept', 'issue_category', 'issue_description', 'priority']
        widgets = {
            'issue_description': forms.Textarea(attrs={'rows': 4}),
        }
