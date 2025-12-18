from django.contrib import admin
from .models import Ticket

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'timestamp', 'name', 'branch', 'email', 'contact', 'dept', 'issue_category', 'priority', 'status', 'date_resolved')
    list_filter = ('status','priority','dept','issue_category')
    search_fields = ('ticket_id','name','email','contact','issue_description')
    readonly_fields = ('ticket_id','timestamp','date_resolved')
