"""
Dashboard & Analytics API Endpoints
Sprint 3: Business insights and statistics
"""
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case, and_

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.invoice import Invoice
from app.models.client import Client
from pydantic import BaseModel

router = APIRouter()


class DashboardStats(BaseModel):
    total_invoices: int
    total_clients: int
    total_revenue: float
    pending_amount: float
    paid_amount: float
    overdue_amount: float
    draft_count: int
    sent_count: int
    paid_count: int
    overdue_count: int
    currency: str = "SAR"


class RevenueByMonth(BaseModel):
    month: str
    revenue: float
    invoice_count: int


class ClientStats(BaseModel):
    client_id: str
    client_name: str
    total_invoices: int
    total_revenue: float
    pending_amount: float


class InvoiceAgingItem(BaseModel):
    invoice_id: str
    invoice_number: str
    client_name: Optional[str]
    total: float
    due_date: str
    days_overdue: int


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get dashboard statistics overview
    """
    # Count invoices by status
    status_counts = db.query(
        Invoice.status,
        func.count(Invoice.id).label('count'),
        func.coalesce(func.sum(Invoice.total), 0).label('total'),
        func.coalesce(func.sum(Invoice.paid_amount), 0).label('paid'),
    ).filter(
        Invoice.user_id == current_user.id,
    ).group_by(Invoice.status).all()
    
    stats = {
        'draft': {'count': 0, 'total': 0, 'paid': 0},
        'sent': {'count': 0, 'total': 0, 'paid': 0},
        'viewed': {'count': 0, 'total': 0, 'paid': 0},
        'paid': {'count': 0, 'total': 0, 'paid': 0},
        'partially_paid': {'count': 0, 'total': 0, 'paid': 0},
        'overdue': {'count': 0, 'total': 0, 'paid': 0},
        'cancelled': {'count': 0, 'total': 0, 'paid': 0},
    }
    
    for status, count, total, paid in status_counts:
        if status in stats:
            stats[status] = {'count': count, 'total': float(total), 'paid': float(paid)}
    
    # Calculate totals
    total_invoices = sum(s['count'] for s in stats.values())
    total_revenue = stats['paid']['total'] + stats['paid']['paid']
    paid_amount = sum(s['paid'] for s in stats.values())
    
    pending_statuses = ['sent', 'viewed', 'partially_paid']
    pending_amount = sum(stats[s]['total'] - stats[s]['paid'] for s in pending_statuses)
    
    overdue_amount = stats['overdue']['total'] - stats['overdue']['paid']
    
    # Count clients
    total_clients = db.query(func.count(Client.id)).filter(
        Client.user_id == current_user.id,
        Client.is_active == True,
    ).scalar() or 0
    
    return DashboardStats(
        total_invoices=total_invoices,
        total_clients=total_clients,
        total_revenue=total_revenue,
        pending_amount=pending_amount,
        paid_amount=paid_amount,
        overdue_amount=overdue_amount,
        draft_count=stats['draft']['count'],
        sent_count=stats['sent']['count'] + stats['viewed']['count'],
        paid_count=stats['paid']['count'],
        overdue_count=stats['overdue']['count'],
    )


@router.get("/revenue-by-month")
async def get_revenue_by_month(
    months: int = Query(default=6, ge=1, le=24),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get monthly revenue for the last N months
    """
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months * 30)
    
    # Query invoices grouped by month
    results = db.query(
        func.strftime('%Y-%m', Invoice.issue_date).label('month'),
        func.count(Invoice.id).label('count'),
        func.coalesce(func.sum(Invoice.total), 0).label('revenue'),
    ).filter(
        Invoice.user_id == current_user.id,
        Invoice.status.in_(['paid', 'partially_paid']),
        Invoice.issue_date >= start_date.strftime('%Y-%m-%d'),
    ).group_by(
        func.strftime('%Y-%m', Invoice.issue_date)
    ).order_by('month').all()
    
    return [
        RevenueByMonth(
            month=month,
            revenue=float(revenue),
            invoice_count=count,
        )
        for month, count, revenue in results
    ]


@router.get("/top-clients")
async def get_top_clients(
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get top clients by revenue
    """
    results = db.query(
        Client.id,
        Client.name,
        func.count(Invoice.id).label('invoice_count'),
        func.coalesce(func.sum(Invoice.total), 0).label('total_revenue'),
        func.coalesce(func.sum(Invoice.total - Invoice.paid_amount), 0).label('pending'),
    ).join(
        Invoice, Invoice.client_id == Client.id
    ).filter(
        Client.user_id == current_user.id,
        Client.is_active == True,
    ).group_by(
        Client.id
    ).order_by(
        func.sum(Invoice.total).desc()
    ).limit(limit).all()
    
    return [
        ClientStats(
            client_id=client_id,
            client_name=name,
            total_invoices=count,
            total_revenue=float(revenue),
            pending_amount=float(pending),
        )
        for client_id, name, count, revenue, pending in results
    ]


@router.get("/aging-report")
async def get_aging_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get invoice aging report (overdue invoices)
    """
    today = datetime.now().strftime('%Y-%m-%d')
    
    results = db.query(Invoice).outerjoin(
        Client, Invoice.client_id == Client.id
    ).filter(
        Invoice.user_id == current_user.id,
        Invoice.status.in_(['sent', 'viewed', 'partially_paid', 'overdue']),
        Invoice.due_date < today,
    ).order_by(Invoice.due_date).all()
    
    aging_items = []
    for invoice in results:
        due_date = datetime.strptime(invoice.due_date, '%Y-%m-%d') if isinstance(invoice.due_date, str) else invoice.due_date
        days_overdue = (datetime.now() - due_date).days
        
        aging_items.append(InvoiceAgingItem(
            invoice_id=invoice.id,
            invoice_number=invoice.invoice_number,
            client_name=invoice.client.name if invoice.client else None,
            total=invoice.total - invoice.paid_amount,
            due_date=invoice.due_date,
            days_overdue=days_overdue,
        ))
    
    # Group by aging brackets
    brackets = {
        '1-30 days': [],
        '31-60 days': [],
        '61-90 days': [],
        '90+ days': [],
    }
    
    for item in aging_items:
        if item.days_overdue <= 30:
            brackets['1-30 days'].append(item)
        elif item.days_overdue <= 60:
            brackets['31-60 days'].append(item)
        elif item.days_overdue <= 90:
            brackets['61-90 days'].append(item)
        else:
            brackets['90+ days'].append(item)
    
    return {
        'items': aging_items,
        'brackets': {
            bracket: {
                'count': len(items),
                'total': sum(item.total for item in items),
            }
            for bracket, items in brackets.items()
        },
    }
