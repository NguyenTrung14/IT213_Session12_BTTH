from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "Bao-cao-hoan-thien-Session12-MCP.docx"

BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "0B2545"
MUTED = "5B6573"
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"
CALLOUT = "F4F6F9"
GREEN = "276749"
GOLD = "7A5A00"


def set_font(run, size=11, bold=False, italic=False, color="000000", name="Calibri"):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    return run


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths_dxa):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            width = widths_dxa[idx]
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            cell.width = Inches(width / 1440)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)


def style_table(table, header=True):
    table.style = "Table Grid"
    for r_idx, row in enumerate(table.rows):
        if header and r_idx == 0:
            set_cell_shading(row.cells[0], LIGHT_BLUE)
            for cell in row.cells[1:]:
                set_cell_shading(cell, LIGHT_BLUE)
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.05
                for run in p.runs:
                    set_font(run, size=9.5, bold=(header and r_idx == 0), color=INK if r_idx == 0 else "000000")


def add_field(paragraph, instruction):
    run = paragraph.add_run()
    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char, instr, sep, text, end])
    set_font(run, size=9, color=MUTED)


def configure_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    for style_name, size, before, after, color in (
        ("Heading 1", 16, 18, 10, BLUE),
        ("Heading 2", 13, 14, 7, BLUE),
        ("Heading 3", 12, 10, 5, DARK_BLUE),
    ):
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    for style_name in ("List Bullet", "List Number"):
        style = styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(11)
        style.paragraph_format.left_indent = Inches(0.375)
        style.paragraph_format.first_line_indent = Inches(-0.188)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.25


def configure_section(section):
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.right_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(0)
    set_font(p.add_run("AI INTEGRATION • SESSION 12"), size=8.5, bold=True, color=MUTED)

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    set_font(p.add_run("Báo cáo thực hành  |  Trang "), size=9, color=MUTED)
    add_field(p, "PAGE")


def add_paragraph(doc, text="", bold_prefix=None, italic=False, color="000000", after=None):
    p = doc.add_paragraph()
    if bold_prefix and text.startswith(bold_prefix):
        set_font(p.add_run(bold_prefix), bold=True, color=color)
        set_font(p.add_run(text[len(bold_prefix):]), italic=italic, color=color)
    else:
        set_font(p.add_run(text), italic=italic, color=color)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    set_font(p.add_run(text))
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    set_font(p.add_run(text))
    return p


def add_callout(doc, label, text, fill=CALLOUT, label_color=DARK_BLUE):
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    set_font(p.add_run(label + "  "), bold=True, color=label_color)
    set_font(p.add_run(text), color="202830")
    return table


def add_code(doc, lines):
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F7F8FA")
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(lines)
    set_font(run, size=8.5, name="Consolas", color="1F2937")


def add_evidence_placeholder(doc, caption):
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, "FFF8E8")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(10)
    set_font(p.add_run("CHÈN ẢNH MINH CHỨNG\n"), size=10, bold=True, color=GOLD)
    set_font(p.add_run(caption), size=9.5, italic=True, color="67520A")


def build():
    doc = Document()
    configure_styles(doc)
    configure_section(doc.sections[0])

    # Cover: editorial technical report.
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(72)
    p.paragraph_format.space_after = Pt(12)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run("BÁO CÁO THỰC HÀNH"), size=11, bold=True, color=BLUE)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    set_font(p.add_run("SESSION 12"), size=30, bold=True, color=INK)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(24)
    set_font(p.add_run("Làm quen kiến trúc MCP trong Spring Boot"), size=16, color=DARK_BLUE)

    add_callout(doc, "KẾT QUẢ", "Project một khối đã triển khai MySQL, MCP Resource, MCP Tool, MCP Client và Spring AI; kiểm thử STDIO đầu-cuối thành công.", fill=LIGHT_BLUE)

    doc.add_paragraph().paragraph_format.space_after = Pt(30)
    info = doc.add_table(rows=3, cols=2)
    set_table_geometry(info, [2500, 6860])
    for row, pair in zip(info.rows, [
        ("Họ và tên", "[Điền họ và tên]"),
        ("Mã sinh viên / Lớp", "[Điền mã sinh viên]  /  [Điền lớp]"),
        ("Ngày hoàn thiện", "26/08/2026"),
    ]):
        row.cells[0].text = pair[0]
        row.cells[1].text = pair[1]
    style_table(info, header=False)
    for row in info.rows:
        set_cell_shading(row.cells[0], LIGHT_GRAY)
        set_font(row.cells[0].paragraphs[0].runs[0], size=9.5, bold=True, color=INK)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(32)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run("Môn học: AI Integration  •  Spring Boot  •  Spring AI 2.0.1"), size=9.5, color=MUTED)
    p.add_run().add_break(WD_BREAK.PAGE)

    doc.add_heading("1. Tóm tắt kết quả", level=1)
    add_paragraph(doc, "Bài thực hành xây dựng một ứng dụng quản lý tồn kho sách bằng Spring Boot. Dữ liệu chính nằm trong MySQL; MCP Server chạy qua STDIO và công bố Resource chỉ đọc cùng Tool xuất báo cáo. Spring AI chạy ở vai trò MCP Client trong chính project này, đọc Resource làm ngữ cảnh và cung cấp Tool cho ChatModel.")

    result_table = doc.add_table(rows=1, cols=3)
    headers = ["Hạng mục", "Trạng thái", "Kết quả kiểm chứng"]
    for i, value in enumerate(headers):
        result_table.rows[0].cells[i].text = value
    rows = [
        ("MySQL và dữ liệu mẫu", "Hoàn thành", "4 đầu sách, tổng tồn kho 42 cuốn"),
        ("MCP Resource", "Hoàn thành", "books://inventory trả JSON đúng"),
        ("MCP Tool", "Hoàn thành", "export_books_report tạo Markdown"),
        ("Spring AI Client", "Hoàn thành", "Đọc Resource và cấp Tool cho ChatModel"),
        ("Kiểm thử", "Đạt", "3 test + smoke test STDIO đầu-cuối"),
    ]
    for values in rows:
        cells = result_table.add_row().cells
        for i, value in enumerate(values):
            cells[i].text = value
    set_table_geometry(result_table, [2800, 1700, 4860])
    style_table(result_table)
    for row in result_table.rows[1:]:
        set_font(row.cells[1].paragraphs[0].runs[0], size=9.5, bold=True, color=GREEN)

    doc.add_heading("2. Kiến trúc giải pháp", level=1)
    add_paragraph(doc, "Project vẫn là một ứng dụng Spring Boot duy nhất. Hai profile chỉ tách vai trò tiến trình để STDIO hoạt động đúng, không tạo microservice.")

    flow = doc.add_table(rows=1, cols=5)
    labels = ["Người dùng", "Spring AI", "MCP Client", "MCP Server", "MySQL / Report"]
    fills = ["F2F4F7", "E8EEF5", "E8EEF5", "DDEBF7", "EAF4EA"]
    for idx, (label, fill) in enumerate(zip(labels, fills)):
        flow.cell(0, idx).text = label
        set_cell_shading(flow.cell(0, idx), fill)
        flow.cell(0, idx).paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_geometry(flow, [1600, 1800, 1800, 1960, 2200])
    style_table(flow, header=False)
    for cell in flow.rows[0].cells:
        set_font(cell.paragraphs[0].runs[0], size=9.5, bold=True, color=INK)

    add_bullet(doc, "Profile local: REST API đọc dữ liệu sách trực tiếp.")
    add_bullet(doc, "Profile mcp-server: tắt web, dành stdout cho JSON-RPC của MCP STDIO.")
    add_bullet(doc, "Profile ai-client: chạy web, khởi tạo chính file JAR dưới profile mcp-server và kết nối qua STDIO.")
    add_bullet(doc, "Profile demo: dùng H2 để kiểm tra không cần Docker; cấu hình mặc định vẫn là MySQL.")

    doc.add_heading("3. Phần 1 - Khảo sát MCP Client", level=1)
    add_paragraph(doc, "Cấu hình mẫu đã chuẩn bị cho FileSystem MCP Server và GitHub MCP Server. Khi thực hành, thư mục FileSystem phải được giới hạn rõ ràng và GitHub token chỉ cấp quyền tối thiểu.")
    add_number(doc, "Kết nối FileSystem server; đọc một tệp qua Resource.")
    add_number(doc, "Gọi Tool tạo tệp trong thư mục được phép.")
    add_number(doc, "Kết nối GitHub server; liệt kê issue hoặc đọc repository có quyền truy cập.")
    add_number(doc, "Chụp màn hình kết quả và che mọi token trước khi nộp.")
    add_evidence_placeholder(doc, "01-client-servers.png và 02-resource-tool-open-source.png")

    doc.add_heading("4. Phần 2 - MCP Server kết nối MySQL", level=1)
    add_paragraph(doc, "Entity Book ánh xạ bảng books với ISBN duy nhất, tên sách, tác giả, giá và số lượng tồn. File data.sql nạp bốn bản ghi bằng câu lệnh có điều kiện để tránh trùng dữ liệu.")
    schema = doc.add_table(rows=1, cols=4)
    for i, text in enumerate(["Thành phần", "Tên", "Quyền", "Mô tả"]):
        schema.rows[0].cells[i].text = text
    for values in [
        ("Bảng", "books", "Đọc", "Nguồn dữ liệu tồn kho"),
        ("Resource", "books://inventory", "Chỉ đọc", "JSON: titleCount, totalCopies, books"),
        ("Transport", "STDIO", "Nội bộ", "JSON-RPC qua stdin/stdout"),
    ]:
        cells = schema.add_row().cells
        for i, value in enumerate(values):
            cells[i].text = value
    set_table_geometry(schema, [1500, 2300, 1300, 4260])
    style_table(schema)

    add_code(doc, "@McpResource(uri = \"books://inventory\",\n"
                  "    name = \"book-inventory\", mimeType = \"application/json\")\n"
                  "public String readInventory() { ... }")
    add_callout(doc, "AN TOÀN", "URL, username và password của MySQL được đọc từ biến môi trường. Project không lưu khóa API hoặc thông tin đăng nhập thật.")
    add_evidence_placeholder(doc, "03-mysql-books.png và 04-mcp-resource.png")

    doc.add_heading("5. Phần 3 - Kết nối Spring AI", level=1)
    add_paragraph(doc, "AiBookAssistant nhận danh sách McpSyncClient do Spring AI tự cấu hình. Với mỗi câu hỏi, service gọi readResource cho URI cố định, lấy JSON rồi mới gửi câu hỏi cùng dữ liệu tới ChatClient. MCP ToolCallbackProvider được truyền vào lời gọi model để hỗ trợ Tool ở Phần 4.")
    add_code(doc, "McpSchema.ReadResourceResult resource = client.readResource(\n"
                  "    new McpSchema.ReadResourceRequest(\"books://inventory\"));\n\n"
                  "return chatClient.prompt()\n"
                  "    .user(question + \"\\nDữ liệu MCP Resource:\\n\" + inventoryJson)\n"
                  "    .tools(mcpTools).call().content();")
    add_callout(doc, "CÂU HỎI MẪU", "Trong kho có bao nhiêu đầu sách và tổng cộng bao nhiêu cuốn?  Kết quả đúng theo dữ liệu mẫu: 4 đầu sách, 42 cuốn.", fill=LIGHT_BLUE)
    add_evidence_placeholder(doc, "05-ai-answer.png")

    doc.add_heading("6. Phần 4 - Tool xuất báo cáo", level=1)
    add_paragraph(doc, "Tool export_books_report truy vấn dữ liệu hiện tại, tạo thư mục reports nếu cần và ghi file books-report.md. AI không được truyền đường dẫn đầu ra nên không thể lợi dụng Tool để ghi tùy ý ra ngoài project.")
    add_code(doc, "@McpTool(name = \"export_books_report\",\n"
                  "    description = \"Export the current MySQL book inventory to Markdown\")\n"
                  "public ReportResult exportBooksReport() throws IOException { ... }")
    add_bullet(doc, "Tệp mẫu: reports/books-report-sample.md.")
    add_bullet(doc, "Tệp sinh lúc chạy: reports/books-report.md.")
    add_bullet(doc, "Kết quả Tool: đường dẫn, số đầu sách và tổng số cuốn.")
    add_evidence_placeholder(doc, "06-tool-report.png và 07-report-file.png")

    doc.add_heading("7. Kiểm thử và minh chứng kỹ thuật", level=1)
    add_paragraph(doc, "Kiểm thử được thực hiện ngày 26/08/2026. Gradle hoàn thành thành công; sau đó smoke test mở JAR dưới profile mcp-server,demo và trao đổi JSON-RPC thật qua STDIO.")
    verification = doc.add_table(rows=1, cols=2)
    verification.rows[0].cells[0].text = "Kiểm tra"
    verification.rows[0].cells[1].text = "Kết quả thực tế"
    checks = [
        ("Gradle test", "BUILD SUCCESSFUL - 3 bài test đạt"),
        ("MCP negotiate", "Protocol 2025-06-18"),
        ("resources/list", "books://inventory"),
        ("resources/read", "titleCount=4, totalCopies=42"),
        ("tools/list", "export_books_report"),
        ("tools/call", "isError=false, file Markdown đã tạo"),
    ]
    for left, right in checks:
        cells = verification.add_row().cells
        cells[0].text = left
        cells[1].text = right
    set_table_geometry(verification, [2700, 6660])
    style_table(verification)
    add_evidence_placeholder(doc, "08-tests.png")

    doc.add_heading("8. Cách chạy bài nộp", level=1)
    add_number(doc, "Chạy MySQL: docker compose up -d.")
    add_number(doc, "Build: .\\gradlew.bat clean test bootJar.")
    add_number(doc, "Cập nhật đường dẫn tuyệt đối trong mcp-client-config.example.json.")
    add_number(doc, "Thêm cấu hình vào AI Client và khởi động lại client.")
    add_number(doc, "Đặt OPENAI_API_KEY, chạy profile ai-client và gọi POST /api/ai/ask.")
    add_number(doc, "Chèn tám ảnh minh chứng vào báo cáo trước khi nộp.")
    add_callout(doc, "LƯU Ý NỘP BÀI", "Điền họ tên, mã sinh viên, lớp và thay các khung màu vàng bằng ảnh chụp thật. Đây là các dữ liệu cá nhân/môi trường không thể tự tạo thay người học.", fill="FFF8E8", label_color=GOLD)

    doc.add_heading("9. Kết luận", level=1)
    add_paragraph(doc, "Project đã đáp ứng mục tiêu làm quen MCP: kết nối Client-Server, công bố Resource chỉ đọc từ MySQL, tích hợp dữ liệu vào Spring AI và cung cấp Tool xuất báo cáo. Thiết kế profile giữ toàn bộ mã nguồn trong một project Spring Boot thông thường, đồng thời tách đúng vai trò của tiến trình STDIO.")

    doc.add_heading("Tài liệu tham khảo", level=2)
    for item in [
        "Spring AI - MCP Server Boot Starter: https://docs.spring.io/spring-ai/reference/api/mcp/mcp-server-boot-starter-docs.html",
        "Spring AI - MCP Client Boot Starter: https://docs.spring.io/spring-ai/reference/api/mcp/mcp-client-boot-starter-docs.html",
        "Spring AI - MCP Server Annotations: https://docs.spring.io/spring-ai/reference/api/mcp/mcp-annotations-server.html",
        "MCP Java SDK: https://github.com/modelcontextprotocol/java-sdk",
    ]:
        add_bullet(doc, item)

    core = doc.core_properties
    core.title = "Báo cáo thực hành Session 12 - MCP cơ bản"
    core.subject = "Spring Boot, Spring AI, MCP Resource và MCP Tool"
    core.author = "Sinh viên"
    core.keywords = "MCP, Spring Boot, Spring AI, MySQL, STDIO"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
