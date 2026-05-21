import csv
from datetime import datetime
from io import BytesIO
from django.shortcuts import render
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from .models import Student

def student_list(request):
    # Auto-seed basic mock data if database is empty
    if Student.objects.count() == 0:
        Student.objects.create(name="Alice Johnson", roll_number="R101", email="alice@edu.in", course="Python Programming", marks=85)
        Student.objects.create(name="Bob Smith", roll_number="R102", email="bob@edu.in", course="Database Systems", marks=72)
        Student.objects.create(name="Charlie Brown", roll_number="R103", email="charlie@edu.in", course="Web Technologies", marks=90)
        Student.objects.create(name="Diana Prince", roll_number="R104", email="diana@edu.in", course="Software Engineering", marks=88)

    students = Student.objects.all().order_by('roll_number')
    return render(request, 'reports/dashboard.html', {'students': students})

def export_csv(request):
    # Setup HTTP response with CSV MIME type
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students_list.csv"'
    
    # Create CSV writer
    writer = csv.writer(response)
    writer.writerow(['Roll Number', 'Name', 'Email Address', 'Course', 'Marks'])
    
    # Write student records
    for student in Student.objects.all().order_by('roll_number'):
        writer.writerow([
            student.roll_number,
            student.name,
            student.email,
            student.course,
            student.marks
        ])
    return response

def export_pdf(request):
    # Setup HTTP response with PDF MIME type
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="students_report.pdf"'
    
    # Create byte buffer for PDF
    buffer = BytesIO()
    p = canvas.Canvas(buffer)
    
    # Draw Document Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 750, "Student Academic Report")
    
    # Draw Subtitle / Date
    p.setFont("Helvetica", 10)
    p.drawString(100, 730, f"Generated Date: {datetime.now().strftime('%Y-%m-%d')}")
    p.line(100, 720, 500, 720) # Draw division line
    
    # Draw Table Headers
    y = 690
    p.setFont("Helvetica-Bold", 10)
    p.drawString(100, y, "Roll No")
    p.drawString(160, y, "Name")
    p.drawString(260, y, "Course")
    p.drawString(420, y, "Marks")
    p.line(100, y - 5, 500, y - 5)
    
    # Draw Table Row Data
    y -= 25
    p.setFont("Helvetica", 10)
    for student in Student.objects.all().order_by('roll_number'):
        if y < 50: # Page break handling
            p.showPage()
            y = 750
        p.drawString(100, y, student.roll_number)
        p.drawString(160, y, student.name)
        p.drawString(260, y, student.course)
        p.drawString(420, y, str(student.marks))
        y -= 20
        
    p.showPage()
    p.save()
    
    # Fetch PDF bytes and return
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response
