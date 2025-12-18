from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from .models import Ticket


# --- Public Views ---
def home(request):
    """Redirect home to raise ticket page."""
    return redirect('tickets:raise_ticket')


def raise_ticket(request):
    """Allow anyone to raise a ticket."""
    if request.method == "POST":
        data = {k: request.POST.get(k, '').strip() for k in [
            'name','branch','email','contact','dept','issue_category','issue_description','priority'
        ]}
        # Required fields check
        if not data['name'] or not data['issue_description'] or not data['email']:
            messages.error(request, "Please fill required fields (Name, Email, Issue Description).")
            return render(request, "tickets/raise_ticket.html", {'data': data})

        ticket = Ticket.objects.create(
            name=data['name'],
            branch=data['branch'],
            email=data['email'],
            contact=data['contact'],
            dept=data['dept'],
            issue_category=data['issue_category'],
            issue_description=data['issue_description'],
            priority=data['priority'] or 'Medium'
        )
        messages.success(request, f"✅ Ticket raised successfully! Your Ticket ID: {ticket.ticket_id}")
        return redirect('tickets:track_ticket')

    return render(request, "tickets/raise_ticket.html")


def track_ticket(request):
    """Track a ticket by ticket ID."""
    ticket = None
    if request.method == "POST":
        ticket_id = request.POST.get("ticket_id", "").strip()
        ticket = Ticket.objects.filter(ticket_id=ticket_id).first()
        if not ticket:
            messages.error(request, "❌ Ticket not found. Please check your Ticket ID.")
    return render(request, "tickets/track_ticket.html", {"ticket": ticket})


# --- Admin Views ---
def admin_login(request):
    """Custom admin login page."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('tickets:admin_dashboard')

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff:
                auth_login(request, user)
                return redirect("tickets:admin_dashboard")
            else:
                form.add_error(None, "You do not have admin access.")
    else:
        form = AuthenticationForm()

    return render(request, "registration/login.html", {"form": form})


@login_required(login_url='tickets:admin_login')
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, "❌ You do not have admin access.")
        return redirect('tickets:admin_login')

    tickets = Ticket.objects.all().order_by('-timestamp')

    # Calculate counts by status
    total_tickets = tickets.count()
    open_tickets = tickets.filter(status__in=["Open", "Pending"]).count()
    resolved_tickets = tickets.filter(status="Resolved").count()
    closed_tickets = tickets.filter(status="Closed").count()

    context = {
        "tickets": tickets,
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "resolved_tickets": resolved_tickets,
        "closed_tickets": closed_tickets,
    }
    return render(request, "tickets/admin_dashboard.html", context)


@login_required(login_url='tickets:admin_login')
def admin_logout(request):
    """Logout admin."""
    auth_logout(request)
    messages.success(request, "✅ Logged out successfully.")
    return redirect('tickets:admin_login')


@login_required(login_url='tickets:admin_login')
def update_ticket(request, pk):
    if not request.user.is_staff:
        messages.error(request, "❌ You do not have admin access.")
        return redirect('tickets:admin_login')

    ticket = get_object_or_404(Ticket, pk=pk)

    if request.method == "POST":
        ticket.status = request.POST.get("status", ticket.status)
        ticket.priority = request.POST.get("priority", ticket.priority)

        if ticket.status in ["Resolved", "Closed"] and not ticket.date_resolved:
            ticket.date_resolved = timezone.now()
        elif ticket.status not in ["Resolved", "Closed"]:
            ticket.date_resolved = None

        ticket.save()
        messages.success(request, f"✅ {ticket.ticket_id} updated successfully.")
        return redirect('tickets:admin_dashboard')

    return render(request, "tickets/update_ticket.html", {"ticket": ticket})


# ---------------------- Excel Export ----------------------
@login_required(login_url='tickets:admin_login')
def export_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Tickets Report"

    # Header row
    ws.append([
        "Ticket ID", "Timestamp", "Name", "Branch", "Email", "Contact",
        "Department", "Category", "Description", "Priority", "Status", "Date Resolved"
    ])

    # Data rows
    for t in Ticket.objects.all().order_by('-timestamp'):
        ws.append([
            t.ticket_id,
            t.timestamp.strftime("%Y-%m-%d %H:%M"),
            t.name,
            t.branch,
            t.email,
            t.contact,
            t.dept,
            t.issue_category,
            t.issue_description,
            t.priority,
            t.status,
            t.date_resolved.strftime("%Y-%m-%d %H:%M") if t.date_resolved else ""
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response['Content-Disposition'] = 'attachment; filename="JSP_Tickets_Report.xlsx"'
    wb.save(response)
    return response


# ---------------------- PDF Export ----------------------
@login_required(login_url='tickets:admin_login')
def export_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="JSP_Tickets_Report.pdf"'

    p = canvas.Canvas(response, pagesize=landscape(A4))
    width, height = landscape(A4)

    p.setFont("Helvetica-Bold", 16)
    p.drawString(30, height - 40, "JSP Helpdesk - Tickets Report")

    p.setFont("Helvetica", 10)
    y = height - 70
    line_height = 15

    headers = [
        "Ticket ID", "Name", "Dept", "Category", "Priority", "Status", "Resolved On"
    ]
    p.drawString(30, y, " | ".join(headers))
    y -= 20

    for t in Ticket.objects.all().order_by('-timestamp'):
        text = f"{t.ticket_id} | {t.name} | {t.dept} | {t.issue_category} | {t.priority} | {t.status} | {(t.date_resolved or '-')}"
        p.drawString(30, y, text[:200])  # truncate long lines
        y -= line_height
        if y < 50:
            p.showPage()
            p.setFont("Helvetica", 10)
            y = height - 50

    p.showPage()
    p.save()
    return response
