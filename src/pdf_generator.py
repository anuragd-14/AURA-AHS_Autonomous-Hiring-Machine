import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def create_pdf_report(df, filename_str):
    """
    Takes the scored DataFrame and draws it into a styled PDF buffer returning bytes.
    """
    buffer = io.BytesIO()
    
    # Use landscape since we have data-heavy rows
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph(f"Autonomous Hiring System - Final Report ({filename_str})", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Metadata
    meta = Paragraph(f"Total Candidates Processed: {len(df)}", styles['Normal'])
    elements.append(meta)
    elements.append(Spacer(1, 20))
    
    # Table Data Formulation
    # Narrow down columns for the PDF to fit elegantly
    pdf_cols = ['Name', 'Email', 'GitHub_Link', 'Base_Score', 'AI_Strikes', 'Penalty', 'Final_Score', 'Tier']
    
    # Safely fetch only columns that exist
    actual_cols = [c for c in pdf_cols if c in df.columns]
    
    # Header Row
    data_matrix = [actual_cols]
    
    # Values
    for _, row in df[actual_cols].iterrows():
        row_data = [str(val)[:45] for val in row.values] # Truncate long strings
        data_matrix.append(row_data)
        
    # Table Styling
    # Dynamic column widths
    t = Table(data_matrix, repeatRows=1)
    
    # Base Style
    base_style = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
    ]
    
    # Color code rows based on Tier
    if "Tier" in actual_cols:
        tier_idx = actual_cols.index("Tier")
        for i, row in enumerate(data_matrix[1:], start=1):
            tier = row[tier_idx]
            if "Fast-Track" in tier:
                base_style.append(('TEXTCOLOR', (0, i), (-1, i), colors.HexColor("#065f46")))
                base_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#d1fae5")))
            elif "Reject" in tier:
                base_style.append(('TEXTCOLOR', (0, i), (-1, i), colors.HexColor("#991b1b")))
                base_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#fee2e2")))
                
    t.setStyle(TableStyle(base_style))
    elements.append(t)
    
    # Compile PDF
    doc.build(elements)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes
