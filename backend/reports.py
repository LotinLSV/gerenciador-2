from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from datetime import date
import json
import os
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from banco.funcBancos import (
    buscar_projetos_por_usuario,
    buscar_tarefas,
    buscar_usuario_por_codigo,
)
from backend.auth import get_current_user


router = APIRouter(prefix="/api/reports", tags=["reports"], dependencies=[Depends(get_current_user)])


class ProjectStats(BaseModel):
    id: str
    nome_projeto: str
    empresa: str
    percentual_conclusao: int
    responsavel_nome: str | None = None
    total_tarefas: int = 0
    tarefas_concluidas: int = 0
    tarefas_em_progresso: int = 0
    tarefas_pendentes: int = 0
    data_inicio: date | None = None
    data_fim: date | None = None


@router.get("/dashboard")
def get_dashboard(current_user: dict = Depends(get_current_user)):
    """Get dashboard data for the current user's projects"""
    projetos = buscar_projetos_por_usuario(current_user['codigo'])
    
    stats = []
    total_projects = len(projetos)
    total_tasks = 0
    tasks_completed = 0
    tasks_in_progress = 0
    tasks_pending = 0
    avg_completion = 0
    
    for projeto in projetos:
        tarefas = buscar_tarefas(projeto_id=projeto['id'])
        
        total_tasks += len(tarefas)
        completed = len([t for t in tarefas if t.get('status') == 'Concluído'])
        in_progress = len([t for t in tarefas if t.get('status') == 'Fazendo'])
        pending = len([t for t in tarefas if t.get('status') == 'A Fazer'])
        
        tasks_completed += completed
        tasks_in_progress += in_progress
        tasks_pending += pending
        
        usuario = buscar_usuario_por_codigo(projeto['responsavel_codigo'])
        
        stats.append({
            'id': projeto['id'],
            'nome_projeto': projeto['nome_projeto'],
            'empresa': projeto['empresa'],
            'percentual_conclusao': projeto['percentual_conclusao'],
            'responsavel_nome': usuario['nome'] if usuario else 'N/A',
            'total_tarefas': len(tarefas),
            'tarefas_concluidas': completed,
            'tarefas_em_progresso': in_progress,
            'tarefas_pendentes': pending,
            'data_inicio': projeto.get('inicio_previsto'),
            'data_fim': projeto.get('termino_previsto'),
        })
    
    if total_projects > 0:
        avg_completion = round(sum([s['percentual_conclusao'] for s in stats]) / total_projects)
    
    return {
        'total_projects': total_projects,
        'total_tasks': total_tasks,
        'tasks_completed': tasks_completed,
        'tasks_in_progress': tasks_in_progress,
        'tasks_pending': tasks_pending,
        'average_completion': avg_completion,
        'projects': stats,
        'user_name': current_user['nome'],
        'user_empresa': current_user['empresa'],
    }


@router.get("/export-pdf")
def export_pdf(current_user: dict = Depends(get_current_user)):
    """Export dashboard as PDF"""
    # Get dashboard data
    projetos = buscar_projetos_por_usuario(current_user['codigo'])
    
    # Create PDF
    pdf_buffer = BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#003366'),
        spaceAfter=12,
    )
    
    # Title
    story.append(Paragraph(f"Relatório de Projetos", title_style))
    story.append(Paragraph(f"Usuário: {current_user['nome']} | Empresa: {current_user['empresa']}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Summary
    total_tasks = 0
    tasks_completed = 0
    
    for projeto in projetos:
        tarefas = buscar_tarefas(projeto_id=projeto['id'])
        total_tasks += len(tarefas)
        tasks_completed += len([t for t in tarefas if t.get('status') == 'Concluído'])
    
    summary_data = [
        ['Total de Projetos', str(len(projetos))],
        ['Total de Tarefas', str(total_tasks)],
        ['Tarefas Concluídas', str(tasks_completed)],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8F4F8')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 0.2*inch))
    
    # Projects table
    if projetos:
        story.append(Paragraph("Detalhes dos Projetos", title_style))
        story.append(Spacer(1, 0.1*inch))
        
        # Build projects table data
        projects_data = [
            ['Projeto', 'Conclusão %', 'Tarefas', 'Concluídas', 'Em Progresso', 'Pendentes']
        ]
        
        for projeto in projetos:
            tarefas = buscar_tarefas(projeto_id=projeto['id'])
            completed = len([t for t in tarefas if t.get('status') == 'Concluído'])
            in_progress = len([t for t in tarefas if t.get('status') == 'Fazendo'])
            pending = len([t for t in tarefas if t.get('status') == 'A Fazer'])
            
            projects_data.append([
                projeto['nome_projeto'][:30],
                f"{projeto['percentual_conclusao']}%",
                str(len(tarefas)),
                str(completed),
                str(in_progress),
                str(pending),
            ])
        
        projects_table = Table(projects_data, colWidths=[2*inch, 0.8*inch, 0.8*inch, 0.8*inch, 1*inch, 0.8*inch])
        projects_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        
        story.append(projects_table)
    
    # Build PDF
    doc.build(story)
    pdf_buffer.seek(0)
    
    # Save to temp file
    pdf_path = '/tmp/relatorio.pdf' if os.name != 'nt' else 'relatorio.pdf'
    with open(pdf_path, 'wb') as f:
        f.write(pdf_buffer.getvalue())
    
    return FileResponse(path=pdf_path, filename="relatorio_projetos.pdf", media_type="application/pdf")
