import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from core.database import get_service_supabase

def create_and_store_report(user_id: str):
    db = get_service_supabase()
    
    # 1. Fetch user data
    user_response = db.table("users").select("full_name").eq("id", user_id).execute()
    user_name = user_response.data[0].get('full_name', 'Unknown Patient') if user_response.data else "Unknown Patient"
    
    report_date = datetime.utcnow().strftime("%Y-%m-%d")
    
    # 2. Generate PDF in memory using ReportLab
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    story.append(Paragraph(f"VitalSync Weekly Health Report", styles['Title']))
    story.append(Spacer(1, 12))
    
    # User Info
    story.append(Paragraph(f"<b>Patient:</b> {user_name}", styles['Normal']))
    story.append(Paragraph(f"<b>Date:</b> {report_date}", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # 7-day Vitals Summary Table (Stubbed data for generation)
    data = [
        ['Metric', 'Average', 'Status'],
        ['Heart Rate', '72 bpm', 'Normal'],
        ['Steps', '8,500', 'Good'],
        ['Sleep', '7h 15m', 'Fair']
    ]
    t = Table(data)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.beige),
        ('GRID', (0,0), (-1,-1), 1, colors.black)
    ]))
    story.append(t)
    story.append(Spacer(1, 12))
    
    # Risk Flags
    story.append(Paragraph("<b>Risk Flags:</b>", styles['Heading2']))
    story.append(Paragraph("None detected this week.", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # AI Recommendations
    story.append(Paragraph("<b>AI Recommendations:</b>", styles['Heading2']))
    story.append(Paragraph("- Keep up the daily steps.<br/>- Try to increase sleep duration.", styles['Normal']))
    story.append(Spacer(1, 24))
    
    # Medical Disclaimer (MANDATORY)
    story.append(Paragraph("<i>This is not medical advice. Consult a doctor.</i>", styles['Normal']))
    
    doc.build(story)
    
    # 3. Upload to Supabase Storage
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    file_path = f"{user_id}/{report_date}.pdf"
    
    try:
        db.storage.from_("reports").upload(file_path, pdf_bytes, {"content-type": "application/pdf"})
    except Exception as e:
        # Ignore if file exists or bucket error for this stub
        pass
        
    public_url = db.storage.from_("reports").get_public_url(file_path)
    
    # 4. Store in reports table
    db.table("reports").insert({
        "user_id": user_id,
        "pdf_url": public_url,
        "summary": {"status": "Generated successfully", "flags": "None"}
    }).execute()
    
    return public_url
