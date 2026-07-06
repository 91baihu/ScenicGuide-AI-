# -*- coding: utf-8 -*-
"""
景小游 ScenicGuide AI — 答辩PPT大纲与配色规范 Word文档生成脚本
"""

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import os

# ── 配色常量 ──
MO_LV = RGBColor(0x1A, 0x4A, 0x3C)       # 墨绿 #1A4A3C
DAI_QING = RGBColor(0x2D, 0x6A, 0x4F)     # 黛青 #2D6A4F
ZHU_QING = RGBColor(0x4A, 0x7C, 0x59)     # 竹青 #4A7C59
ZHE_SHI = RGBColor(0x6B, 0x4C, 0x3B)      # 赭石 #6B4C3B
NUAN_JIN = RGBColor(0xC4, 0x95, 0x6A)     # 暖金 #C4956A
XUAN_ZHI = RGBColor(0xF5, 0xEF, 0xE0)     # 宣纸白 #F5EFE0
MO_SE = RGBColor(0x2C, 0x24, 0x16)        # 墨色 #2C2416
YUE_BAI = RGBColor(0xF0, 0xED, 0xE5)      # 月白 #F0EDE5
SHUANG_SE = RGBColor(0xD4, 0xCF, 0xC4)    # 霜色 #D4CFC4
ZHU_SHA = RGBColor(0xC4, 0x4B, 0x3B)      # 朱砂 #C44B3B
HU_LAN = RGBColor(0x5B, 0x8C, 0x9E)       # 湖蓝 #5B8C9E
CUI_WEI = RGBColor(0x7B, 0xA5, 0x86)      # 翠微 #7BA586
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)


def set_cell_bg(cell, hex_color: str):
    """设置单元格背景色"""
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_border(cell, **kwargs):
    """设置单元格边框"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}></w:tcBorders>')
    for edge, val in kwargs.items():
        element = parse_xml(
            f'<w:{edge} {nsdecls("w")} w:val="{val.get("val", "single")}" '
            f'w:sz="{val.get("sz", "4")}" w:space="0" '
            f'w:color="{val.get("color", "D4CFC4")}"/>'
        )
        tcBorders.append(element)
    tcPr.append(tcBorders)


def add_heading_styled(doc, text, level=1, color=None):
    """添加带样式的标题"""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = color or MO_LV
    return h


def add_para(doc, text, bold=False, color=None, size=None, alignment=None, space_after=None, space_before=None):
    """添加带样式的段落"""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    if color:
        run.font.color.rgb = color
    if size:
        run.font.size = Pt(size)
    if alignment is not None:
        p.alignment = alignment
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    return p


def add_mixed_para(doc, segments, alignment=None, space_after=None, space_before=None):
    """添加混合格式段落 segments: list of (text, bold, color, size)"""
    p = doc.add_paragraph()
    for seg in segments:
        text, bold, color, size = seg[0], seg[1] if len(seg) > 1 else False, seg[2] if len(seg) > 2 else None, seg[3] if len(seg) > 3 else None
        run = p.add_run(text)
        run.bold = bold
        if color:
            run.font.color.rgb = color
        if size:
            run.font.size = Pt(size)
    if alignment is not None:
        p.alignment = alignment
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    return p


def make_color_table(doc, rows_data, col_widths=None):
    """
    创建配色表 rows_data: list of (色号, 色值, RGB, 用途, 寓意, bg_hex)
    """
    table = doc.add_table(rows=1 + len(rows_data), cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # 表头
    headers = ['色号', '色值 (Hex)', 'RGB', '用途', '寓意']
    for i, h_text in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_bg(cell, '1A4A3C')
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h_text)
        run.bold = True
        run.font.color.rgb = WHITE
        run.font.size = Pt(11)

    # 数据行
    for r_idx, row_data in enumerate(rows_data):
        for c_idx in range(5):
            cell = table.rows[r_idx + 1].cells[c_idx]
            # 交替背景
            bg = 'F5EFE0' if r_idx % 2 == 0 else 'FFFFFF'
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(row_data[c_idx])
            run.font.size = Pt(10)
            run.font.color.rgb = MO_SE

    return table


def make_font_table(doc, rows_data):
    """创建字体规范表"""
    table = doc.add_table(rows=1 + len(rows_data), cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    headers = ['用途', '字体', '字号', '字重', '说明']
    for i, h_text in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_bg(cell, '2D6A4F')
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h_text)
        run.bold = True
        run.font.color.rgb = WHITE
        run.font.size = Pt(11)

    for r_idx, row_data in enumerate(rows_data):
        for c_idx in range(5):
            cell = table.rows[r_idx + 1].cells[c_idx]
            bg = 'F5EFE0' if r_idx % 2 == 0 else 'FFFFFF'
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(row_data[c_idx])
            run.font.size = Pt(10)
            run.font.color.rgb = MO_SE

    return table


def make_aux_color_table(doc, rows_data):
    """创建辅助色表"""
    table = doc.add_table(rows=1 + len(rows_data), cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    headers = ['色号', '色值 (Hex)', '用途']
    for i, h_text in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_bg(cell, '6B4C3B')
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h_text)
        run.bold = True
        run.font.color.rgb = WHITE
        run.font.size = Pt(11)

    for r_idx, row_data in enumerate(rows_data):
        for c_idx in range(3):
            cell = table.rows[r_idx + 1].cells[c_idx]
            bg = 'F5EFE0' if r_idx % 2 == 0 else 'FFFFFF'
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(row_data[c_idx])
            run.font.size = Pt(10)
            run.font.color.rgb = MO_SE

    return table


def make_tech_difficulty_table(doc, rows_data):
    """创建技术难点表"""
    table = doc.add_table(rows=1 + len(rows_data), cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    headers = ['技术难点', '解决方案', '效果']
    for i, h_text in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_bg(cell, '1A4A3C')
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h_text)
        run.bold = True
        run.font.color.rgb = WHITE
        run.font.size = Pt(11)

    for r_idx, row_data in enumerate(rows_data):
        for c_idx in range(3):
            cell = table.rows[r_idx + 1].cells[c_idx]
            bg = 'F5EFE0' if r_idx % 2 == 0 else 'FFFFFF'
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            run = p.add_run(row_data[c_idx])
            run.font.size = Pt(10)
            run.font.color.rgb = MO_SE

    return table


def make_benchmark_table(doc, rows_data):
    """创建赛题指标对照表"""
    table = doc.add_table(rows=1 + len(rows_data), cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    headers = ['赛题指标', '目标值', '实测值', '是否达标']
    for i, h_text in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_bg(cell, '2D6A4F')
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h_text)
        run.bold = True
        run.font.color.rgb = WHITE
        run.font.size = Pt(11)

    for r_idx, row_data in enumerate(rows_data):
        for c_idx in range(4):
            cell = table.rows[r_idx + 1].cells[c_idx]
            bg = 'F5EFE0' if r_idx % 2 == 0 else 'FFFFFF'
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(row_data[c_idx])
            run.font.size = Pt(10)
            run.font.color.rgb = MO_SE
            # 达标列特殊颜色
            if c_idx == 3 and row_data[c_idx] == '✅':
                run.font.color.rgb = CUI_WEI

    return table


def add_page_break(doc):
    doc.add_page_break()


def build_document():
    doc = Document()

    # ── 页面设置 ──
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)

    # ── 设置默认字体 ──
    style = doc.styles['Normal']
    font = style.font
    font.name = '微软雅黑'
    font.size = Pt(12)
    font.color.rgb = MO_SE
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    # ════════════════════════════════════════════
    # 封面
    # ════════════════════════════════════════════
    doc.add_paragraph()  # 空行
    doc.add_paragraph()
    doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('景小游 — ScenicGuide AI')
    run.bold = True
    run.font.size = Pt(36)
    run.font.color.rgb = NUAN_JIN

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('答辩PPT大纲与配色规范文档')
    run.font.size = Pt(20)
    run.font.color.rgb = DAI_QING

    doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('基于 AI 数字人的智能景区导览系统')
    run.font.size = Pt(16)
    run.font.color.rgb = ZHE_SHI

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('第十五届"中国软件杯" · A5 景区导览服务 AI 数字人')
    run.font.size = Pt(14)
    run.font.color.rgb = MO_SE

    doc.add_paragraph()
    doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('景小游，让每一处风景都会说话')
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = NUAN_JIN

    add_page_break(doc)

    # ════════════════════════════════════════════
    # 目录
    # ════════════════════════════════════════════
    add_heading_styled(doc, '目录', level=1, color=MO_LV)

    toc_items = [
        '第一部分　国风山水主题配色规范',
        '　　1.1　配色理念',
        '　　1.2　主色板',
        '　　1.3　辅助色板',
        '　　1.4　字体规范',
        '　　1.5　PPT 模板元素建议',
        '',
        '第二部分　12 页答辩 PPT 大纲',
        '　　第 1 页：封面',
        '　　第 2 页：目录 / 汇报大纲',
        '　　第 3 页：项目背景与痛点分析',
        '　　第 4 页：系统总体架构',
        '　　第 5 页：AI 数字人核心流程',
        '　　第 6 页：专属数字人形象 + 自定义背景功能',
        '　　第 7 页：管理后台功能',
        '　　第 8 页：创新点与技术亮点',
        '　　第 9 页：技术难点与解决方案',
        '　　第 10 页：测试验证',
        '　　第 11 页：应用前景与社会价值',
        '　　第 12 页：总结 & 致谢',
    ]
    for item in toc_items:
        if item == '':
            doc.add_paragraph()
        elif item.startswith('第') and item.endswith(('规范', '纲')):
            add_para(doc, item, bold=True, color=DAI_QING, size=14, space_after=4)
        else:
            add_para(doc, item, color=MO_SE, size=12, space_after=2)

    add_page_break(doc)

    # ════════════════════════════════════════════
    # 第一部分：配色规范
    # ════════════════════════════════════════════
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('第一部分')
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = MO_LV

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('国风山水主题配色规范')
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = DAI_QING

    doc.add_paragraph()

    # ── 1.1 配色理念 ──
    add_heading_styled(doc, '1.1　配色理念', level=2, color=DAI_QING)
    add_para(doc,
        '整体配色以中国传统山水画为灵感来源，融合"青绿山水"的雅致韵味与现代科技感。'
        '以墨绿、赭石为主色调，辅以金色点缀，营造"人在画中游"的沉浸式审美体验。'
        '配合"景小游，让每一处风景都会说话"的品牌口号。',
        size=12, space_after=12)

    # ── 1.2 主色板 ──
    add_heading_styled(doc, '1.2　主色板', level=2, color=DAI_QING)

    main_colors = [
        ('墨绿', '#1A4A3C', '(26, 74, 60)', '封面背景、章节标题背景', '山水基底，稳重内敛', '1A4A3C'),
        ('黛青', '#2D6A4F', '(45, 106, 79)', '强调色、图表主色', '青绿山水的核心色', '2D6A4F'),
        ('赭石', '#6B4C3B', '(107, 76, 59)', '装饰线条、小标题', '古建木色，温暖质感', '6B4C3B'),
        ('暖金', '#C4956A', '(196, 149, 106)', '重点标注、Logo 点缀', '阳光洒落，温暖明亮', 'C4956A'),
        ('宣纸白', '#F5EFE0', '(245, 239, 224)', '内容页背景', '如宣纸般温润不刺眼', 'F5EFE0'),
        ('墨色', '#2C2416', '(44, 36, 22)', '正文文字', '传统墨色，清晰易读', '2C2416'),
    ]
    make_color_table(doc, main_colors)
    doc.add_paragraph()

    # ── 1.3 辅助色板 ──
    add_heading_styled(doc, '1.3　辅助色板', level=2, color=DAI_QING)

    aux_colors = [
        ('竹青', '#4A7C59', '图表辅色、进度条'),
        ('月白', '#F0EDE5', '卡片背景、分割区域'),
        ('霜色', '#D4CFC4', '边框、分隔线'),
        ('朱砂', '#C44B3B', '警告/删除操作（少用）'),
        ('湖蓝', '#5B8C9E', '链接色、超链接'),
        ('翠微', '#7BA586', '成功状态色'),
    ]
    make_aux_color_table(doc, aux_colors)
    doc.add_paragraph()

    # ── 1.4 字体规范 ──
    add_heading_styled(doc, '1.4　字体规范', level=2, color=DAI_QING)

    font_data = [
        ('封面大标题', '思源宋体 / 方正仿宋', '48pt', 'Bold', '"景小游"品牌名'),
        ('封面副标题', '思源黑体 / 微软雅黑', '24pt', 'Regular', '赛题全称'),
        ('章节标题', '思源黑体', '28pt', 'Bold', '国风边框装饰'),
        ('页面标题', '思源黑体', '24pt', 'Bold', '每页顶部'),
        ('正文', '思源黑体 / 微软雅黑', '16-18pt', 'Regular', '列表内容'),
        ('代码/数据', 'Consolas / 等线', '14pt', 'Regular', '等宽字体'),
        ('注释/脚注', '微软雅黑', '12pt', 'Light', '灰色'),
    ]
    make_font_table(doc, font_data)
    doc.add_paragraph()

    # ── 1.5 PPT 模板元素建议 ──
    add_heading_styled(doc, '1.5　PPT 模板元素建议', level=2, color=DAI_QING)

    template_items = [
        ('封面背景：', '墨绿底色 + 远山淡影（PNG 半透明叠层）+ 金色线条勾勒'),
        ('内页背景：', '宣纸白底色 + 右下角淡墨山水印章'),
        ('标题栏：', '左侧竖排（可选）+ 底部墨绿细线装饰'),
        ('页脚：', '左侧"景小游 ScenicGuide AI"，右侧页码 + 总页数'),
        ('图表配色：', '优先使用黛青 / 竹青 / 赭石 / 暖金序列'),
        ('图标风格：', '线性图标为主，色彩统一使用黛青色'),
        ('装饰元素：', '可添加祥云纹、水波纹、远山剪影等传统纹样点缀'),
    ]
    for label, desc in template_items:
        p = doc.add_paragraph()
        run1 = p.add_run('• ' + label)
        run1.bold = True
        run1.font.size = Pt(12)
        run1.font.color.rgb = ZHE_SHI
        run2 = p.add_run(desc)
        run2.font.size = Pt(12)
        run2.font.color.rgb = MO_SE

    add_page_break(doc)

    # ════════════════════════════════════════════
    # 第二部分：12页答辩PPT大纲
    # ════════════════════════════════════════════
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('第二部分')
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = MO_LV

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('12 页答辩 PPT 大纲')
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = DAI_QING

    add_para(doc, '演示时长约 6-8 分钟', alignment=WD_ALIGN_PARAGRAPH.CENTER, color=ZHE_SHI, size=14, space_after=20)

    # ── 第 1 页：封面 ──
    add_heading_styled(doc, '第 1 页：封面', level=2, color=MO_LV)
    add_para(doc, '【排版建议】全幅墨绿背景、山水剪影叠加、暖金色品牌名', bold=True, color=ZHE_SHI, size=12)

    cover_items = [
        '主标题：景小游 — ScenicGuide AI（字号 48pt，暖金色）',
        '副标题：基于 AI 数字人的智能景区导览系统',
        '赛题信息：第十五届"中国软件杯" · A5 景区导览服务 AI 数字人',
        '团队信息：队名 / 成员 / 指导教师',
        '品牌口号：景小游，让每一处风景都会说话',
    ]
    for item in cover_items:
        add_para(doc, '• ' + item, size=12, space_after=4)

    p = doc.add_paragraph()
    run1 = p.add_run('【讲解要点】')
    run1.bold = True
    run1.font.color.rgb = NUAN_JIN
    run1.font.size = Pt(12)
    run2 = p.add_run('一句话说明作品定位——面向景区游客的 AI 数字人导览服务，支持语音对话、知识问答、个性化推荐。')
    run2.font.size = Pt(12)
    run2.font.color.rgb = MO_SE

    # ── 第 2 页：目录 ──
    add_heading_styled(doc, '第 2 页：目录 / 汇报大纲', level=2, color=MO_LV)
    add_para(doc, '【排版建议】左侧竖排导航风格，国风装饰线', bold=True, color=ZHE_SHI, size=12)

    toc_outline = [
        '01 — 项目背景与需求分析',
        '02 — 系统架构设计',
        '03 — 核心技术方案',
        '04 — 功能演示（核心亮点）',
        '05 — 创新点与优势',
        '06 — 测试验证与效果',
        '07 — 总结与展望',
    ]
    for item in toc_outline:
        add_para(doc, '• ' + item, size=12, space_after=4, color=MO_SE)

    # ── 第 3 页：项目背景与痛点分析 ──
    add_heading_styled(doc, '第 3 页：项目背景与痛点分析', level=2, color=MO_LV)
    add_para(doc, '【排版建议】左文右图，痛点用图标+简短文字', bold=True, color=ZHE_SHI, size=12)

    add_para(doc, '行业背景', bold=True, color=DAI_QING, size=13, space_before=8)
    add_para(doc, '2025 年国内旅游人次突破 65 亿，景区导览服务供需矛盾突出', size=12, space_after=8)

    add_para(doc, '四大痛点', bold=True, color=DAI_QING, size=13, space_before=8)
    pains = [
        ('1️⃣ 导游人力不足', '旺季一导难求，淡季人力闲置'),
        ('2️⃣ 讲解内容单一', '千篇一律，缺乏个性化'),
        ('3️⃣ 服务时间受限', '人工导游无法 7×24 服务'),
        ('4️⃣ 多语种障碍', '外籍游客沟通困难'),
    ]
    for title, desc in pains:
        p = doc.add_paragraph()
        run1 = p.add_run(title + ' — ')
        run1.bold = True
        run1.font.size = Pt(12)
        run1.font.color.rgb = MO_SE
        run2 = p.add_run(desc)
        run2.font.size = Pt(12)
        run2.font.color.rgb = MO_SE

    add_para(doc, '解决方案', bold=True, color=DAI_QING, size=13, space_before=8)
    add_para(doc, 'AI 数字人导览 — 随时可用、千人千面、多模态交互', size=12, space_after=8)

    # ── 第 4 页：系统总体架构 ──
    add_heading_styled(doc, '第 4 页：系统总体架构', level=2, color=MO_LV)
    add_para(doc, '【排版建议】架构图居中（建议提前绘制大图），四层模型', bold=True, color=ZHE_SHI, size=12)

    add_para(doc, '展示四层架构图：展示层 → 服务层 → 引擎层 → 基础设施层', size=12, space_before=8)
    add_para(doc, '核心技术栈标注：', bold=True, color=DAI_QING, size=12, space_before=8)

    tech_stack = [
        '前端：Next.js + React + Live2D Cubism SDK',
        '后端：Python FastAPI + Uvicorn',
        'AI 引擎：DeepSeek (LLM) + Whisper (ASR) + Edge TTS (TTS)',
        'AI 引擎：纯在线 DeepSeek API，无需本地模型训练',
    ]
    for item in tech_stack:
        add_para(doc, '• ' + item, size=12, space_after=3)

    add_para(doc, '数据流示意箭头：', bold=True, color=DAI_QING, size=12, space_before=8)
    add_para(doc, '用户输入 → ASR → Agent → DeepSeek在线API → TTS → Live2D', size=12, space_after=8, color=ZHE_SHI)

    p = doc.add_paragraph()
    run1 = p.add_run('【讲解要点】')
    run1.bold = True
    run1.font.color.rgb = NUAN_JIN
    run1.font.size = Pt(12)
    run2 = p.add_run('重点说明纯在线架构——无需本地大模型训练、开箱即用；引擎层插件化设计，所有引擎可运行时切换，新增引擎无需改核心代码；支持私有化部署DeepSeek本地服务，方便多景区落地排班部署。')
    run2.font.size = Pt(12)
    run2.font.color.rgb = MO_SE

    # ── 第 5 页：AI 数字人核心流程 ──
    add_heading_styled(doc, '第 5 页：AI 数字人核心流程', level=2, color=MO_LV)
    add_para(doc, '【排版建议】横向流程图 + 每步标注核心技术', bold=True, color=ZHE_SHI, size=12)

    add_para(doc, '完整链路：', bold=True, color=DAI_QING, size=12, space_before=8)
    flow_steps = [
        '语音输入 → [Whisper ASR 识别] → 文字',
        '文字输入 → [ScenicGuide Agent]',
        '→ [DeepSeek 在线 API 流式生成] → 断句处理',
        '→ [Edge TTS 逐句合成] → 音频队列',
        '→ [Live2D 口型同步播放]',
    ]
    for step in flow_steps:
        add_para(doc, step, size=12, space_after=2, color=MO_SE)

    add_para(doc, '延迟指标：', bold=True, color=DAI_QING, size=12, space_before=8)
    add_para(doc, 'ASR < 1s | LLM 首 token < 2s | TTS < 1s | 总延迟 < 5s', size=12, space_after=8, color=ZHE_SHI)

    add_para(doc, '技术亮点：', bold=True, color=DAI_QING, size=12, space_before=8)
    add_para(doc, '纯在线 DeepSeek API（免训练、免部署）、流式传输、逐句合成、VAD 静音过滤', size=12, space_after=8)

    p = doc.add_paragraph()
    run1 = p.add_run('【讲解要点】')
    run1.bold = True
    run1.font.color.rgb = NUAN_JIN
    run1.font.size = Pt(12)
    run2 = p.add_run('全程仅 DeepSeek 在线 API 调用，彻底规避知识库干扰造成答非所问，作为核心创新点。')
    run2.font.size = Pt(12)
    run2.font.color.rgb = MO_SE

    # ── 第 6 页：专属数字人形象 + 自定义背景功能 ──
    add_heading_styled(doc, '第 6 页：专属数字人形象 + 自定义背景功能', level=2, color=MO_LV)
    add_para(doc, '【排版建议】左侧展示数字人形象截图，右侧展示背景切换效果', bold=True, color=ZHE_SHI, size=12)

    add_para(doc, '一、专属数字人形象', bold=True, color=DAI_QING, size=13, space_before=8)
    digital_human_items = [
        '形象定位：单一固定国风女性导游 Live2D 形象，形象专属定制',
        '设计理念：贴合景区导游定位，统一品牌形象识别',
        '外观特征：国风汉服/旗袍风格、端庄亲切、符合传统文化审美',
        '精简策略：从原 12 款通用角色精简为 1 款专属定制形象，避免选择困难',
        '技术实现：Live2D Cubism SDK 渲染 + 音频驱动口型同步',
    ]
    for item in digital_human_items:
        add_para(doc, '• ' + item, size=12, space_after=3)

    add_para(doc, '二、自定义背景功能', bold=True, color=DAI_QING, size=13, space_before=8)
    bg_items = [
        '内置两套背景方案：',
        '　　1. 纯色背景系 — 墨绿/黛青/宣纸白等国风纯色，简洁大方',
        '　　2. 景区实景背景系 — 山水晨曦/园林雅韵/古建风韵等主题预设',
        '自定义上传：支持管理员上传景区实拍图替换背景（JPG/PNG/WebP，≤ 5MB）',
        '适配价值：不同景区落地时，上传本景区实景图即可快速适配，无需修改代码',
    ]
    for item in bg_items:
        add_para(doc, '• ' + item if not item.startswith('　') else item, size=12, space_after=3)

    p = doc.add_paragraph()
    run1 = p.add_run('【讲解要点】')
    run1.bold = True
    run1.font.color.rgb = NUAN_JIN
    run1.font.size = Pt(12)
    run2 = p.add_run('数字人形象专属定制 + 背景灵活自定义，确保系统落地不同景区时保持品牌一致性与场景适配性。')
    run2.font.size = Pt(12)
    run2.font.color.rgb = MO_SE

    # ── 第 7 页：管理后台功能 ──
    add_heading_styled(doc, '第 7 页：管理后台功能', level=2, color=MO_LV)
    add_para(doc, '【排版建议】四宫格 + 截图', bold=True, color=ZHE_SHI, size=12)

    admin_items = [
        ('数字人形象管理：', '专属国风女性导游形象配置、音色选择（40+ Edge TTS 音色）、语速/音调调节'),
        ('景区背景管理：', '纯色预设 + 景区实景预设 + 自定义实拍图上传、预览与切换'),
        ('引擎配置管理：', 'DeepSeek API Key 管理、LLM/ASR/TTS 引擎可视化切换与参数配置'),
        ('数据可视化（规划）：', '服务人次统计、热门问答 TOP10、满意度趋势、交互时长分布'),
        ('系统设置：', 'API Key 安全管理（仅存后端）、日志查看、Docker 部署管理'),
    ]
    for label, desc in admin_items:
        p = doc.add_paragraph()
        run1 = p.add_run('• ' + label)
        run1.bold = True
        run1.font.size = Pt(12)
        run1.font.color.rgb = ZHE_SHI
        run2 = p.add_run(desc)
        run2.font.size = Pt(12)
        run2.font.color.rgb = MO_SE

    p = doc.add_paragraph()
    run1 = p.add_run('【讲解要点】')
    run1.bold = True
    run1.font.color.rgb = NUAN_JIN
    run1.font.size = Pt(12)
    run2 = p.add_run('管理后台为景区运营方提供完整的数字人运营能力，纯在线架构无需维护知识库，降低运维成本。')
    run2.font.size = Pt(12)
    run2.font.color.rgb = MO_SE

    # ── 第 8 页：创新点与技术亮点 ──
    add_heading_styled(doc, '第 8 页：创新点与技术亮点', level=2, color=MO_LV)
    add_para(doc, '【排版建议】图标 + 关键词 + 一句话说明', bold=True, color=ZHE_SHI, size=12)

    innovations = [
        ('创新点一：移除 RAG 纯在线 DeepSeek 架构（核心创新）',
         '全量删除 RAG 知识库与离线本地检索逻辑，全程仅纯 DeepSeek 在线 API 调用。彻底规避知识库干扰造成答非所问，架构更简洁、维护成本更低。'),
        ('创新点二：专属单一定制女性导游形象',
         '从原 12 款通用角色精简为 1 款国风女性导游 Live2D 专属定制形象。形象专属定制、贴合景区导游定位，统一品牌识别。'),
        ('创新点三：灵活自定义景区实景背景',
         '内置纯色 + 景区实景两套背景方案，支持自定义上传景点实拍图替换背景。适配不同景区落地，上传实景图即可快速完成品牌定制。'),
        ('创新点四：流式逐句合成',
         'LLM 流式输出 → 智能断句 → 并行 TTS，消除"等待完整回答才播放"的延迟感。'),
        ('创新点五：插件化引擎架构',
         '注册器+工厂+池管理，LLM/ASR/TTS 均可运行时热切换，扩展新引擎不修改核心代码。支持私有化部署 DeepSeek 本地服务，方便多景区落地排班部署。'),
        ('创新点六：安全密钥管理',
         'API Key 仅存后端，前端自动过滤敏感字段，杜绝泄露风险。'),
    ]
    for title, desc in innovations:
        p = doc.add_paragraph()
        run1 = p.add_run('🌟 ' + title)
        run1.bold = True
        run1.font.size = Pt(12)
        run1.font.color.rgb = DAI_QING
        p2 = doc.add_paragraph()
        run2 = p2.add_run(desc)
        run2.font.size = Pt(11)
        run2.font.color.rgb = MO_SE
        p2.paragraph_format.space_after = Pt(8)
        p2.paragraph_format.left_indent = Cm(1)

    # ── 第 9 页：技术难点与解决方案 ──
    add_heading_styled(doc, '第 9 页：技术难点与解决方案', level=2, color=MO_LV)
    add_para(doc, '【排版建议】表格形式 — 难点 | 方案 | 效果', bold=True, color=ZHE_SHI, size=12)

    tech_difficulties = [
        ('语音问答延迟控制', '流式输出 + 逐句合成 + 并行处理', '端到端延迟 < 5秒'),
        ('中文语音识别准确率', 'Whisper base 模型 + VAD 过滤 + beam search', '中文识别率 95%+'),
        ('DeepSeek 在线问答准确率', '精心设计 System Prompt + 对话上下文管理（最近 5 轮）', '事实性准确率 ≥ 90%'),
        ('数字人口型同步', 'TTS 音频实时分析 → Live2D ParamMouthOpenY 映射', '口型自然流畅'),
        ('跨平台兼容性', '浏览器内置 ASR + 本地 Whisper 双引擎', 'Chrome/Edge 均可用'),
        ('API 服务稳定性', '连续调用失败容错机制 + 私有化部署 DeepSeek 本地服务', '失败 3 次自动降级提示'),
    ]
    make_tech_difficulty_table(doc, tech_difficulties)

    # ── 第 10 页：测试验证 ──
    add_heading_styled(doc, '第 10 页：测试验证', level=2, color=MO_LV)
    add_para(doc, '【排版建议】图表展示测试数据（柱状图/雷达图）', bold=True, color=ZHE_SHI, size=12)

    add_para(doc, '端到端测试', bold=True, color=DAI_QING, size=13, space_before=8)
    add_para(doc, '30 题覆盖 4 类意图（QA/推荐/闲聊/投诉），全部基于 DeepSeek 在线 API', size=12, space_after=8)

    add_para(doc, '测试结果：', bold=True, color=DAI_QING, size=12, space_before=8)
    test_results = [
        'DeepSeek 在线问答准确率：≥ 90%',
        '意图识别准确率：≥ 90%',
        '语音问答端到端延迟：< 5 秒',
        'LLM 首 token 延迟：< 2 秒',
        '回复质量：90%+ 问题有有效回复',
    ]
    for item in test_results:
        add_para(doc, '• ' + item, size=12, space_after=3)

    add_para(doc, '赛题指标对照：', bold=True, color=DAI_QING, size=12, space_before=10)
    benchmark_data = [
        ('问答准确率', '≥ 90%', '≥ 90%', '✅'),
        ('语音问答延迟', '< 5 秒', '< 5 秒', '✅'),
        ('多模态交互', '语音+文本', '支持', '✅'),
        ('数字人形象管理', '可配置', '专属定制', '✅'),
        ('多模态大模型', '至少 1 个', 'DeepSeek', '✅'),
        ('开箱即用', 'Docker一键部署', '支持', '✅'),
    ]
    make_benchmark_table(doc, benchmark_data)

    # ── 第 11 页：应用前景与社会价值 ──
    add_heading_styled(doc, '第 11 页：应用前景与社会价值', level=2, color=MO_LV)
    add_para(doc, '【排版建议】左右两栏 — 商业价值 | 社会价值', bold=True, color=ZHE_SHI, size=12)

    add_para(doc, '商业应用场景：', bold=True, color=DAI_QING, size=13, space_before=8)
    biz_items = [
        '景区/博物馆智能导览（核心场景）',
        '展览/会展虚拟讲解',
        '文旅直播数字人主播',
        '酒店/餐饮 AI 客服',
    ]
    for item in biz_items:
        add_para(doc, '• ' + item, size=12, space_after=3)

    add_para(doc, '社会价值：', bold=True, color=DAI_QING, size=13, space_before=8)
    social_items = [
        '降低景区运营成本（人工导游替代率 60%+）',
        '提升游客体验（7×24 服务 / 多语种支持）',
        '助力文旅数字化（数据驱动景区运营决策）',
        '科技向善（适老化语音交互 / 无障碍服务）',
    ]
    for item in social_items:
        add_para(doc, '• ' + item, size=12, space_after=3)

    # ── 第 12 页：总结 & 致谢 ──
    add_heading_styled(doc, '第 12 页：总结 & 致谢', level=2, color=MO_LV)
    add_para(doc, '【排版建议】简洁大气的国风背景 + 核心信息居中', bold=True, color=ZHE_SHI, size=12)

    add_para(doc, '核心总结（三句话）：', bold=True, color=DAI_QING, size=13, space_before=8)
    summaries = [
        '景小游是一个面向景区导览场景的 AI 数字人系统',
        '基于纯在线 DeepSeek + Whisper + EdgeTTS + Live2D 技术栈，无需本地模型训练',
        '实现了多模态交互、专属定制数字人形象、流式逐句合成的完整体验',
    ]
    for i, s in enumerate(summaries, 1):
        add_para(doc, f'{i}. {s}', size=12, space_after=4)

    add_para(doc, '致谢：', bold=True, color=DAI_QING, size=13, space_before=10)
    thanks = [
        '感谢锐捷网络（苏州）有限公司出题',
        '感谢 awesome-digital-human-live2d 开源项目',
        '感谢指导教师的悉心指导',
    ]
    for item in thanks:
        add_para(doc, '• ' + item, size=12, space_after=3)

    add_para(doc, '联系方式：', bold=True, color=DAI_QING, size=13, space_before=10)
    add_para(doc, '队名 / 学校 / 邮箱 / GitHub', size=12, space_after=10)

    # 品牌口号结尾
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('景小游，让每一处风景都会说话')
    run.bold = True
    run.font.size = Pt(24)
    run.font.color.rgb = NUAN_JIN

    # ── 保存 ──
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, '景小游_ScenicGuide_AI_答辩PPT大纲与配色规范.docx')
    doc.save(output_path)
    print('[OK] Document generated: ' + output_path)
    return output_path


if __name__ == '__main__':
    build_document()
