from django.db import models
from django.utils import timezone

class Ticket(models.Model):
    TICKET_STATUS = [
        ("Open", "Open"),
        ("In Progress", "In Progress"),
        ("Resolved", "Resolved"),
        ("Closed", "Closed"),
    ]

    PRIORITY_CHOICES = [
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("High", "High"),
        ("Urgent", "Urgent"),
    ]

    ticket_id = models.CharField(max_length=20, unique=True, editable=False)
    timestamp = models.DateTimeField(default=timezone.now)
    name = models.CharField(max_length=100)
    branch = models.CharField(max_length=100)
    email = models.EmailField()
    contact = models.CharField(max_length=20)
    dept = models.CharField(max_length=100)
    issue_category = models.CharField(max_length=150)
    issue_description = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="Medium")
    status = models.CharField(max_length=20, choices=TICKET_STATUS, default="Open")
    date_resolved = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        # Generate ticket_id like TKT-00001
        if not self.ticket_id:
            last = Ticket.objects.order_by('-id').first()
            next_id = 1 if not last else last.id + 1
            self.ticket_id = f"TKT-{next_id:05d}"
        # If changing to Resolved/Closed and date_resolved empty => set it
        if self.status in ["Resolved", "Closed"] and not self.date_resolved:
            self.date_resolved = timezone.now()
        # If reopened, clear date_resolved
        if self.status not in ["Resolved", "Closed"]:
            self.date_resolved = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_id} - {self.name}"
