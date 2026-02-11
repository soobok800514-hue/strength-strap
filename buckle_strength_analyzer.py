import streamlit as st
import math
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.chart import BarChart, Reference

# 페이지 설정
st.set_page_config(page_title="Buckle Strap Strength Architect", layout="wide")

st.title("🏗️ 버클 스트랩 강도 검토 시스템")
st.write("20년차 설계 전문가의 이론적 검토 자동화 도구")

# 사이드바: 입력 변수 설정
with st.sidebar:
    st.header("📌 설계 파라미터 입력")

    st.subheader("📐 하중 조건")
    force = st.number_input("설계 하중 (N)", value=10000, min_value=0)

    st.subheader("📏 스트랩 치수")
    thickness = st.number_input("스트랩 두께 (mm)", value=3.2, min_value=0.1)
    width = st.number_input("스트랩 폭 (mm)", value=30.0, min_value=1.0)

    st.subheader("🔩 리벳 사양")
    rivet_dia = st.number_input("리벳 직경 (mm)", value=6.0, min_value=0.1)
    rivet_count = st.number_input("리벳 개수 (ea)", value=2, min_value=1)

    st.subheader("⚙️ 재질 특성")
    material_name = st.selectbox("재질 선택", ["S55C", "SM45C", "SCM440", "SUS304", "Custom"])

    material_presets = {
        "S55C": 490,
        "SM45C": 450,
        "SCM440": 930,
        "SUS304": 520,
        "Custom": 400
    }

    default_yield = material_presets[material_name]
    material_yield = st.number_input("재질 항복강도 (MPa)", value=default_yield, min_value=1)

    st.subheader("🎯 안전율 설정")
    safety_threshold = st.number_input("목표 안전율", value=1.5, min_value=1.0)

    st.divider()
    st.subheader("📄 프로젝트 정보")
    project_name = st.text_input("프로젝트명", value="버클 스트랩 설계")
    designer_name = st.text_input("설계자", value="")
    reviewer_name = st.text_input("검토자", value="")

# 계산 로직
def calculate_stresses(force, width, thickness, rivet_dia, rivet_count, material_yield, safety_threshold):
    """응력 계산 및 안전율 판정"""

    # 순단면적 계산 (리벳 구멍 제외)
    net_width = width - (rivet_count * rivet_dia)
    net_area = net_width * thickness

    # 인장 응력
    tensile_stress = force / net_area if net_area > 0 else 0

    # 리벳 전단 응력
    rivet_area = math.pi * (rivet_dia**2) / 4
    shear_stress = force / (rivet_count * rivet_area) if rivet_count > 0 else 0

    # 지압 응력
    bearing_stress = force / (rivet_count * rivet_dia * thickness) if (rivet_count * rivet_dia * thickness) > 0 else 0

    # 안전율 계산
    allowable_stress = material_yield / safety_threshold

    sf_tensile = material_yield / tensile_stress if tensile_stress > 0 else float('inf')
    sf_shear = (material_yield * 0.577) / shear_stress if shear_stress > 0 else float('inf')  # Von Mises 기준
    sf_bearing = material_yield / bearing_stress if bearing_stress > 0 else float('inf')

    min_sf = min(sf_tensile, sf_shear, sf_bearing)

    results = {
        'tensile_stress': tensile_stress,
        'shear_stress': shear_stress,
        'bearing_stress': bearing_stress,
        'sf_tensile': sf_tensile,
        'sf_shear': sf_shear,
        'sf_bearing': sf_bearing,
        'min_sf': min_sf,
        'allowable_stress': allowable_stress,
        'net_area': net_area,
        'net_width': net_width,
        'pass_fail': 'PASS' if min_sf >= safety_threshold else 'FAIL'
    }

    return results

# 계산 실행
results = calculate_stresses(force, width, thickness, rivet_dia, rivet_count, material_yield, safety_threshold)

# 결과 표시 (UI)
st.subheader("📊 응력 계산 결과")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("인장 응력", f"{results['tensile_stress']:.2f} MPa",
              delta=f"SF: {results['sf_tensile']:.2f}")
with col2:
    st.metric("전단 응력", f"{results['shear_stress']:.2f} MPa",
              delta=f"SF: {results['sf_shear']:.2f}")
with col3:
    st.metric("지압 응력", f"{results['bearing_stress']:.2f} MPa",
              delta=f"SF: {results['sf_bearing']:.2f}")
with col4:
    st.metric("최소 안전율", f"{results['min_sf']:.2f}",
              delta="목표 달성" if results['pass_fail'] == 'PASS' else "목표 미달",
              delta_color="normal" if results['pass_fail'] == 'PASS' else "inverse")

st.divider()

# PASS / FAIL 판정 시각화
if results['pass_fail'] == 'PASS':
    st.success(f"✅ 검토 완료: PASS (계산된 최소 안전율: {results['min_sf']:.2f})")
else:
    st.error(f"❌ 검토 실패: FAIL (계산된 최소 안전율: {results['min_sf']:.2f}) - 설계 변경 필요")

# 탭으로 결과 구성
tab1, tab2, tab3 = st.tabs(["📈 응력 분포 그래프", "📋 상세 리포트", "📥 내보내기"])

with tab1:
    st.subheader("응력 비교 차트")

    # 응력 비교 바 차트
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        stress_data = pd.DataFrame({
            '검토 항목': ['인장 응력', '전단 응력', '지압 응력'],
            '계산값 (MPa)': [results['tensile_stress'], results['shear_stress'], results['bearing_stress']],
            '허용치 (MPa)': [results['allowable_stress']] * 3
        })

        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            name='계산값',
            x=stress_data['검토 항목'],
            y=stress_data['계산값 (MPa)'],
            marker_color='rgb(55, 83, 109)'
        ))
        fig1.add_trace(go.Bar(
            name='허용치',
            x=stress_data['검토 항목'],
            y=stress_data['허용치 (MPa)'],
            marker_color='rgb(26, 118, 255)'
        ))

        fig1.update_layout(
            title='응력 계산값 vs 허용치',
            yaxis_title='응력 (MPa)',
            barmode='group',
            height=400
        )

        st.plotly_chart(fig1, use_container_width=True)

    with col_chart2:
        # 안전율 비교 차트
        sf_data = pd.DataFrame({
            '검토 항목': ['인장', '전단', '지압'],
            '안전율': [results['sf_tensile'], results['sf_shear'], results['sf_bearing']]
        })

        # 안전율이 너무 크면 상한선 설정
        sf_data['안전율_표시'] = sf_data['안전율'].apply(lambda x: min(x, 10))

        colors_sf = ['green' if sf >= safety_threshold else 'red' for sf in sf_data['안전율']]

        fig2 = go.Figure(go.Bar(
            x=sf_data['검토 항목'],
            y=sf_data['안전율_표시'],
            marker_color=colors_sf,
            text=sf_data['안전율'].apply(lambda x: f"{x:.2f}" if x < 10 else f"{x:.1f}+"),
            textposition='auto'
        ))

        fig2.add_hline(y=safety_threshold, line_dash="dash", line_color="red",
                      annotation_text=f"목표 안전율: {safety_threshold}")

        fig2.update_layout(
            title='안전율 분포',
            yaxis_title='안전율',
            height=400
        )

        st.plotly_chart(fig2, use_container_width=True)

    # 응력 분포 파이 차트
    st.subheader("응력 기여도 분석")

    total_stress = results['tensile_stress'] + results['shear_stress'] + results['bearing_stress']

    if total_stress > 0:
        pie_data = pd.DataFrame({
            '응력 종류': ['인장 응력', '전단 응력', '지압 응력'],
            '비율 (%)': [
                (results['tensile_stress'] / total_stress) * 100,
                (results['shear_stress'] / total_stress) * 100,
                (results['bearing_stress'] / total_stress) * 100
            ]
        })

        fig3 = px.pie(pie_data, values='비율 (%)', names='응력 종류',
                     title='총 응력 대비 각 응력 기여도',
                     color_discrete_sequence=px.colors.sequential.RdBu)

        st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.subheader("📊 상세 검토 리포트")

    # 설계 파라미터 요약
    col_param1, col_param2 = st.columns(2)

    with col_param1:
        st.markdown("#### 입력 조건")
        param_df = pd.DataFrame({
            '항목': ['설계 하중', '스트랩 두께', '스트랩 폭', '순단면 폭', '순단면적'],
            '값': [
                f"{force} N",
                f"{thickness} mm",
                f"{width} mm",
                f"{results['net_width']:.2f} mm",
                f"{results['net_area']:.2f} mm²"
            ]
        })
        st.table(param_df)

    with col_param2:
        st.markdown("#### 재질 정보")
        material_df = pd.DataFrame({
            '항목': ['재질', '항복강도', '목표 안전율', '허용 응력'],
            '값': [
                material_name,
                f"{material_yield} MPa",
                f"{safety_threshold}",
                f"{results['allowable_stress']:.2f} MPa"
            ]
        })
        st.table(material_df)

    st.markdown("#### 응력 계산 결과")

    detail_df = pd.DataFrame({
        '검토 항목': ['스트랩 인장', '리벳 전단', '지압 응력'],
        '계산값 (MPa)': [
            f"{results['tensile_stress']:.2f}",
            f"{results['shear_stress']:.2f}",
            f"{results['bearing_stress']:.2f}"
        ],
        '허용치 (MPa)': [f"{results['allowable_stress']:.2f}"] * 3,
        '안전율': [
            f"{results['sf_tensile']:.2f}",
            f"{results['sf_shear']:.2f}",
            f"{results['sf_bearing']:.2f}"
        ],
        '판정': [
            "✅ OK" if results['sf_tensile'] >= safety_threshold else "❌ NG",
            "✅ OK" if results['sf_shear'] >= safety_threshold else "❌ NG",
            "✅ OK" if results['sf_bearing'] >= safety_threshold else "❌ NG"
        ]
    })

    st.dataframe(detail_df, use_container_width=True, hide_index=True)

    # 최종 판정
    st.markdown("#### 최종 판정")
    if results['pass_fail'] == 'PASS':
        st.success(f"✅ **PASS** - 모든 응력이 허용 범위 내에 있습니다. (최소 안전율: {results['min_sf']:.2f})")
    else:
        st.error(f"❌ **FAIL** - 설계 변경이 필요합니다. (최소 안전율: {results['min_sf']:.2f})")
        st.warning("**권장 조치사항:**")

        if results['sf_tensile'] < safety_threshold:
            st.write("- 스트랩 폭 증가 또는 두께 증대")
        if results['sf_shear'] < safety_threshold:
            st.write("- 리벳 직경 증가 또는 리벳 개수 추가")
        if results['sf_bearing'] < safety_threshold:
            st.write("- 리벳 직경 증가 또는 스트랩 두께 증대")

with tab3:
    st.subheader("📥 분석 결과 내보내기")

    col_export1, col_export2, col_export3 = st.columns(3)

    # PDF 내보내기 함수
    def generate_pdf():
        """PDF 리포트 생성"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm,
                               topMargin=20*mm, bottomMargin=20*mm)

        story = []
        styles = getSampleStyleSheet()

        # 제목
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f77b4'),
            spaceAfter=30,
            alignment=1  # 중앙 정렬
        )

        story.append(Paragraph("버클 스트랩 강도 검토 리포트", title_style))
        story.append(Spacer(1, 12))

        # 프로젝트 정보
        project_data = [
            ['프로젝트명', project_name],
            ['설계자', designer_name],
            ['검토자', reviewer_name],
            ['검토일자', datetime.now().strftime('%Y-%m-%d %H:%M')]
        ]

        project_table = Table(project_data, colWidths=[60*mm, 100*mm])
        project_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.grey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        story.append(project_table)
        story.append(Spacer(1, 20))

        # 입력 조건
        story.append(Paragraph("1. 입력 조건", styles['Heading2']))

        input_data = [
            ['항목', '값', '단위'],
            ['설계 하중', f"{force}", 'N'],
            ['스트랩 폭', f"{width}", 'mm'],
            ['스트랩 두께', f"{thickness}", 'mm'],
            ['리벳 직경', f"{rivet_dia}", 'mm'],
            ['리벳 개수', f"{rivet_count}", 'ea'],
            ['재질', material_name, '-'],
            ['항복강도', f"{material_yield}", 'MPa'],
            ['목표 안전율', f"{safety_threshold}", '-']
        ]

        input_table = Table(input_data, colWidths=[60*mm, 50*mm, 30*mm])
        input_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))

        story.append(input_table)
        story.append(Spacer(1, 20))

        # 계산 결과
        story.append(Paragraph("2. 계산 결과", styles['Heading2']))

        result_data = [
            ['검토 항목', '계산 응력\n(MPa)', '허용 응력\n(MPa)', '안전율', '판정'],
            ['인장 응력', f"{results['tensile_stress']:.2f}", f"{results['allowable_stress']:.2f}",
             f"{results['sf_tensile']:.2f}", 'OK' if results['sf_tensile'] >= safety_threshold else 'NG'],
            ['전단 응력', f"{results['shear_stress']:.2f}", f"{results['allowable_stress']:.2f}",
             f"{results['sf_shear']:.2f}", 'OK' if results['sf_shear'] >= safety_threshold else 'NG'],
            ['지압 응력', f"{results['bearing_stress']:.2f}", f"{results['allowable_stress']:.2f}",
             f"{results['sf_bearing']:.2f}", 'OK' if results['sf_bearing'] >= safety_threshold else 'NG']
        ]

        result_table = Table(result_data, colWidths=[40*mm, 30*mm, 30*mm, 30*mm, 30*mm])
        result_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))

        story.append(result_table)
        story.append(Spacer(1, 20))

        # 최종 판정
        story.append(Paragraph("3. 최종 판정", styles['Heading2']))

        if results['pass_fail'] == 'PASS':
            judgment_text = f"<b><font color='green'>✓ PASS</font></b> - 최소 안전율: {results['min_sf']:.2f}"
        else:
            judgment_text = f"<b><font color='red'>✗ FAIL</font></b> - 최소 안전율: {results['min_sf']:.2f}"

        story.append(Paragraph(judgment_text, styles['Normal']))

        doc.build(story)
        buffer.seek(0)
        return buffer

    # Excel 내보내기 함수
    def generate_excel():
        """Excel 리포트 생성"""
        buffer = BytesIO()
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "강도 검토 결과"

        # 스타일 정의
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        title_font = Font(bold=True, size=16, color="1F4E78")

        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # 제목
        ws['A1'] = "버클 스트랩 강도 검토 리포트"
        ws['A1'].font = title_font
        ws.merge_cells('A1:E1')
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')

        # 프로젝트 정보
        row = 3
        ws[f'A{row}'] = "프로젝트 정보"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        ws.merge_cells(f'A{row}:B{row}')

        row += 1
        project_info = [
            ['프로젝트명', project_name],
            ['설계자', designer_name],
            ['검토자', reviewer_name],
            ['검토일자', datetime.now().strftime('%Y-%m-%d %H:%M')]
        ]

        for item, value in project_info:
            ws[f'A{row}'] = item
            ws[f'B{row}'] = value
            ws[f'A{row}'].fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            ws[f'A{row}'].border = border
            ws[f'B{row}'].border = border
            row += 1

        # 입력 조건
        row += 1
        ws[f'A{row}'] = "입력 조건"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        ws.merge_cells(f'A{row}:C{row}')

        row += 1
        input_headers = ['항목', '값', '단위']
        for col, header in enumerate(input_headers, start=1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal='center')

        row += 1
        input_data = [
            ['설계 하중', force, 'N'],
            ['스트랩 폭', width, 'mm'],
            ['스트랩 두께', thickness, 'mm'],
            ['리벳 직경', rivet_dia, 'mm'],
            ['리벳 개수', rivet_count, 'ea'],
            ['재질', material_name, '-'],
            ['항복강도', material_yield, 'MPa'],
            ['목표 안전율', safety_threshold, '-']
        ]

        for item, value, unit in input_data:
            ws[f'A{row}'] = item
            ws[f'B{row}'] = value
            ws[f'C{row}'] = unit
            for col in range(1, 4):
                ws.cell(row=row, column=col).border = border
            row += 1

        # 계산 결과
        row += 1
        ws[f'A{row}'] = "계산 결과"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        ws.merge_cells(f'A{row}:E{row}')

        row += 1
        result_headers = ['검토 항목', '계산 응력 (MPa)', '허용 응력 (MPa)', '안전율', '판정']
        for col, header in enumerate(result_headers, start=1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal='center')

        row += 1
        result_data = [
            ['인장 응력', results['tensile_stress'], results['allowable_stress'], results['sf_tensile'],
             'OK' if results['sf_tensile'] >= safety_threshold else 'NG'],
            ['전단 응력', results['shear_stress'], results['allowable_stress'], results['sf_shear'],
             'OK' if results['sf_shear'] >= safety_threshold else 'NG'],
            ['지압 응력', results['bearing_stress'], results['allowable_stress'], results['sf_bearing'],
             'OK' if results['sf_bearing'] >= safety_threshold else 'NG']
        ]

        for item, calc, allow, sf, status in result_data:
            ws[f'A{row}'] = item
            ws[f'B{row}'] = round(calc, 2)
            ws[f'C{row}'] = round(allow, 2)
            ws[f'D{row}'] = round(sf, 2)
            ws[f'E{row}'] = status

            # 판정 셀 색상
            if status == 'NG':
                ws[f'E{row}'].fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                ws[f'E{row}'].font = Font(color="9C0006", bold=True)
            else:
                ws[f'E{row}'].fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                ws[f'E{row}'].font = Font(color="006100", bold=True)

            for col in range(1, 6):
                ws.cell(row=row, column=col).border = border
                ws.cell(row=row, column=col).alignment = Alignment(horizontal='center')
            row += 1

        # 최종 판정
        row += 1
        ws[f'A{row}'] = "최종 판정"
        ws[f'A{row}'].font = Font(bold=True, size=12)

        row += 1
        ws[f'A{row}'] = f"{results['pass_fail']} (최소 안전율: {results['min_sf']:.2f})"

        if results['pass_fail'] == 'PASS':
            ws[f'A{row}'].fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
            ws[f'A{row}'].font = Font(color="006100", bold=True, size=14)
        else:
            ws[f'A{row}'].fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            ws[f'A{row}'].font = Font(color="9C0006", bold=True, size=14)

        ws.merge_cells(f'A{row}:E{row}')
        ws[f'A{row}'].alignment = Alignment(horizontal='center', vertical='center')

        # 열 너비 조정
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 18
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 12

        # 차트 추가
        chart = BarChart()
        chart.title = "응력 비교"
        chart.y_axis.title = '응력 (MPa)'
        chart.x_axis.title = '검토 항목'

        # 차트 데이터 범위
        chart_start_row = row - 3
        data = Reference(ws, min_col=2, min_row=chart_start_row-1, max_row=chart_start_row+2, max_col=3)
        cats = Reference(ws, min_col=1, min_row=chart_start_row, max_row=chart_start_row+2)

        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)

        ws.add_chart(chart, f'G3')

        wb.save(buffer)
        buffer.seek(0)
        return buffer

    with col_export1:
        st.markdown("#### 📄 PDF 리포트")
        st.write("계산 결과를 PDF 형식으로 다운로드")

        pdf_buffer = generate_pdf()
        st.download_button(
            label="📄 PDF 다운로드",
            data=pdf_buffer,
            file_name=f"버클강도검토_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    with col_export2:
        st.markdown("#### 📊 Excel 리포트")
        st.write("계산 결과를 Excel 형식으로 다운로드")

        excel_buffer = generate_excel()
        st.download_button(
            label="📊 Excel 다운로드",
            data=excel_buffer,
            file_name=f"버클강도검토_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    with col_export3:
        st.markdown("#### 📋 CSV 데이터")
        st.write("원본 데이터를 CSV 형식으로 다운로드")

        # CSV 데이터 생성
        csv_data = pd.DataFrame({
            '검토 항목': ['인장 응력', '전단 응력', '지압 응력'],
            '계산값 (MPa)': [results['tensile_stress'], results['shear_stress'], results['bearing_stress']],
            '허용치 (MPa)': [results['allowable_stress']] * 3,
            '안전율': [results['sf_tensile'], results['sf_shear'], results['sf_bearing']],
            '판정': [
                'OK' if results['sf_tensile'] >= safety_threshold else 'NG',
                'OK' if results['sf_shear'] >= safety_threshold else 'NG',
                'OK' if results['sf_bearing'] >= safety_threshold else 'NG'
            ]
        })

        csv_string = csv_data.to_csv(index=False, encoding='utf-8-sig')

        st.download_button(
            label="📋 CSV 다운로드",
            data=csv_string,
            file_name=f"버클강도검토_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

# Footer
st.divider()
st.caption(f"Generated by Buckle Strap Strength Architect | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
