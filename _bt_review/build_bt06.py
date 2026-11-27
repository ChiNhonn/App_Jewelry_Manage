"""Rebuild BT06 aligned with updated BT05_Nhom05 and BT05-like formatting."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

OUT_DIR = Path(r"C:\Users\ADMIN\AndroidStudioProjects\DoAn_LTAndroi\_bt_review")
TARGETS = [
    Path(r"C:\Users\ADMIN\Downloads\BT06_Nhom05.docx"),
    Path(r"C:\Users\ADMIN\Downloads\BT06_05.docx"),
    OUT_DIR / "BT06_Nhom05_corrected.docx",
]


def set_run_font(run, size=13, bold=False, italic=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def add_para(doc, text, *, size=13, bold=False, italic=False, align=None, space_before=0, space_after=0):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    return p


def add_cau(doc, text):
    return add_para(doc, text, size=13, bold=True, space_before=10, space_after=4)


def add_sub(doc, text):
    return add_para(doc, text, size=13, bold=True, space_before=6, space_after=2)


def set_cell_text(cell, text, *, bold=False, size=13):
    cell.text = ""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        run = p.add_run(line)
        set_run_font(run, size=size, bold=bold)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, size=13)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            set_cell_text(table.rows[r_i + 1].cells[c_i], val, size=13)
    doc.add_paragraph()
    return table


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.clear()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    run = p.add_run(text)
    set_run_font(run, size=13)
    return p


def save_all(doc):
    for path in TARGETS:
        try:
            doc.save(path)
            print("Saved", path)
        except PermissionError:
            alt = path.with_name(path.stem + "_synced" + path.suffix)
            doc.save(alt)
            print("Locked, saved instead:", alt)


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.page_height = Cm(27.94)
    section.left_margin = Cm(2.03)
    section.right_margin = Cm(2.03)
    section.top_margin = Cm(1.78)
    section.bottom_margin = Cm(1.78)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)

    add_para(
        doc,
        "BÀI TẬP BT06: VẼ SƠ ĐỒ TUẦN TỰ HỆ THỐNG",
        size=16,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=4,
    )
    add_para(doc, "Học phần: ITE53013 – Thiết kế phần mềm hướng đối tượng", size=13)
    add_para(doc, "Đề tài: Hệ thống bán hàng trực tuyến cho cửa hàng sách", size=13)
    add_para(doc, "Nhóm: 05", size=13)
    add_para(
        doc,
        "Thành viên: Đường Tri Nhân, Phạm Huỳnh Quốc Bảo, Nguyễn Đức Toàn",
        size=13,
        space_after=6,
    )

    # Câu 1
    add_cau(doc, "Câu 1: Chọn hai ca sử dụng")
    add_para(
        doc,
        "Phạm vi và tên gọi được kế thừa từ BT05. Hai ca sử dụng được chọn là "
        "“Đặt hàng và áp dụng mã giảm giá” và “Hủy đơn hàng”. Cả hai đều làm thay đổi "
        "thông tin nghiệp vụ: ca đặt hàng tạo DonHang mới (có maDonHang và thoiHanThanhToan) "
        "đồng thời giữ chỗ tồn kho; ca hủy đơn đổi trạng thái đơn và hoàn trả tồn kho.",
    )
    add_table(
        doc,
        ["Ca sử dụng", "Actor chính và mục tiêu", "Tiền điều kiện", "Kết quả khi thành công"],
        [
            [
                "Đặt hàng và áp dụng mã giảm giá",
                "Khách hàng – gửi yêu cầu mua các đầu sách trong giỏ, có thể nhập mã giảm giá để được chiết khấu.",
                "Khách hàng đã đăng nhập; giỏ hàng có ít nhất một ChiTietGioHang; số lượng chọn là số nguyên dương. "
                "Nếu khách nhập mã giảm giá thì mã còn hiệu lực tại thời điểm đặt hàng (được coi là tiền điều kiện).",
                "Tạo DonHang mới với maDonHang, thoiHanThanhToan và trangThaiDonHang = Chờ thanh toán; tạo các ChiTietDonHang; "
                "lưu soTienGiam và tongTienThanhToan; trừ soLuongTonKho để giữ chỗ đến hết thoiHanThanhToan; "
                "xóa các mục đã đặt khỏi GioHang.",
            ],
            [
                "Hủy đơn hàng",
                "Khách hàng – yêu cầu hủy đơn hàng chưa thanh toán thuộc quyền sở hữu của mình.",
                "Khách hàng đã đăng nhập; đơn hàng tồn tại và thuộc quyền sở hữu của khách hàng đó.",
                "DonHang chuyển từ Chờ thanh toán sang Đã hủy; toàn bộ số lượng sách đã giữ chỗ được hoàn trả vào DauSach. "
                "Dữ liệu DonHang (kèm maDonHang), ChiTietDonHang và lịch sử ThanhToan (kèm maGiaoDich) được giữ lại, không xóa cứng.",
            ],
        ],
    )

    # Câu 2
    add_cau(doc, "Câu 2: Mô tả luồng tương tác thành công")
    add_sub(doc, "2.1. Ca sử dụng: Đặt hàng và áp dụng mã giảm giá")
    add_para(
        doc,
        "Ghi chú: Kiểm tra tồn kho, kiểm tra/áp dụng mã giảm giá, tính tiền, cấp maDonHang, "
        "gán thoiHanThanhToan, tạo đối tượng nghiệp vụ, trừ tồn kho và dọn giỏ hàng là xử lý nội bộ của Hệ thống; "
        "không mô tả thành thông điệp actor gửi vào Hệ thống.",
        italic=True,
    )
    add_table(
        doc,
        ["Bước", "Hành động của actor (Khách hàng)", "Phản hồi quan sát được từ Hệ thống"],
        [
            [
                "1",
                "Gửi yêu cầu đặt hàng với danh sách đầu sách và số lượng lấy từ giỏ hàng hiện hành, kèm mã giảm giá (nếu có).",
                "Thông báo đặt hàng thành công; trả về maDonHang, thoiHanThanhToan, soTienGiam, tongTienThanhToan "
                "và trạng thái Chờ thanh toán.",
            ],
        ],
    )

    add_sub(doc, "2.2. Ca sử dụng: Hủy đơn hàng")
    add_para(
        doc,
        "Ghi chú: Kiểm tra quyền sở hữu đơn, kiểm tra trạng thái Chờ thanh toán, kiểm tra không có lượt ThanhToan "
        "Đang xử lý, cập nhật trạng thái và hoàn trả tồn kho là xử lý nội bộ của Hệ thống.",
        italic=True,
    )
    add_table(
        doc,
        ["Bước", "Hành động của actor (Khách hàng)", "Phản hồi quan sát được từ Hệ thống"],
        [
            [
                "1",
                "Gửi yêu cầu hủy đơn hàng theo mã khách hàng và mã đơn hàng.",
                "Thông báo hủy đơn thành công; trạng thái đơn hàng được hiển thị là Đã hủy.",
            ],
        ],
    )

    # Câu 3
    add_cau(doc, "Câu 3: Xác định các thông điệp")
    add_para(
        doc,
        "Tên thông điệp thể hiện ý định nghiệp vụ ở ranh giới phần mềm. Không đưa các thao tác nội bộ như "
        "kiemTraTonKho(), kiemTraMaGiamGia(), luuDonHang() hoặc hoanTraTonKho() thành thông điệp actor gửi vào Hệ thống.",
    )
    add_table(
        doc,
        ["Ca sử dụng", "Thông điệp và dữ liệu đầu vào (Actor → Hệ thống)", "Kết quả hoặc phản hồi (Hệ thống → Actor)"],
        [
            [
                "Đặt hàng và áp dụng mã giảm giá",
                "yeuCauDatHang(maKhachHang, danhSachSachVaSoLuong, codeGiamGia)\n"
                "Trong đó danhSachSachVaSoLuong lấy từ giỏ hàng hiện hành; codeGiamGia có thể trống nếu khách không dùng mã.",
                "Thành công: thongBaoDatHangThanhCong(maDonHang, thoiHanThanhToan, soTienGiam, tongTienThanhToan, trangThaiDonHang).\n"
                "Thất bại: thongBaoDatHangThatBai(lyDo).",
            ],
            [
                "Hủy đơn hàng",
                "yeuCauHuyDonHang(maKhachHang, maDonHang)\n"
                "maKhachHang dùng để xác định đơn thuộc quyền sở hữu của khách.",
                "Thành công: thongBaoHuyDonHangThanhCong(maDonHang, trangThaiMoi).\n"
                "Thất bại: thongBaoHuyDonHangThatBai(lyDo).",
            ],
        ],
    )

    # Câu 4
    add_cau(doc, "Câu 4: Phân tích nhánh thất bại")
    add_sub(doc, "4.1. Ca sử dụng: Đặt hàng và áp dụng mã giảm giá")
    add_para(
        doc,
        "Tình huống thất bại được chọn: khách hàng đặt số lượng một đầu sách lớn hơn số lượng tồn kho hiện tại "
        "(vi phạm quy tắc tồn kho và giữ chỗ ở BT05). Việc mã giảm giá hết hạn đã được đặt ở tiền điều kiện nên không "
        "đồng thời đưa vào nhánh thất bại của cùng luồng.",
    )
    add_table(
        doc,
        ["Nội dung", "Phân tích"],
        [
            [
                "Điều kiện từ chối",
                "Với ít nhất một đầu sách, số lượng khách yêu cầu mua lớn hơn soLuongTonKho hiện tại của DauSach.",
            ],
            [
                "Phản hồi của Hệ thống",
                "thongBaoDatHangThatBai(lyDo = \"Số lượng sách không đủ trong kho\").",
            ],
            [
                "Dữ liệu không được tạo mới hoặc thay đổi",
                "Không tạo DonHang (không cấp maDonHang, không gán thoiHanThanhToan) và ChiTietDonHang; "
                "không trừ soLuongTonKho; GioHang và các ChiTietGioHang vẫn giữ nguyên; "
                "không ghi nhận việc áp dụng mã giảm giá vào đơn hàng.",
            ],
            [
                "Khả năng thử lại",
                "Khách hàng có thể điều chỉnh số lượng trong giỏ hàng hoặc chờ bổ sung hàng, sau đó gửi lại yêu cầu đặt hàng.",
            ],
        ],
    )

    add_sub(doc, "4.2. Ca sử dụng: Hủy đơn hàng")
    add_para(
        doc,
        "Tình huống thất bại được chọn: khách hàng yêu cầu hủy một đơn hàng không đủ điều kiện hủy theo quy tắc BT05 "
        "(ví dụ: Đã thanh toán, Đã hủy, hoặc đang có lượt ThanhToan ở trạng thái Đang xử lý).",
    )
    add_table(
        doc,
        ["Nội dung", "Phân tích"],
        [
            [
                "Điều kiện từ chối",
                "DonHang không còn ở trạng thái Chờ thanh toán, hoặc đang tồn tại một lượt ThanhToan ở trạng thái Đang xử lý.",
            ],
            [
                "Phản hồi của Hệ thống",
                "thongBaoHuyDonHangThatBai(lyDo = \"Đơn hàng không đủ điều kiện hủy\").",
            ],
            [
                "Dữ liệu không được thay đổi",
                "Không thay đổi trangThaiDonHang; không hoàn trả tồn kho; không xóa DonHang, ChiTietDonHang "
                "hoặc lịch sử ThanhToan (kèm maGiaoDich).",
            ],
            [
                "Khả năng thử lại",
                "Nếu đơn đã Đã thanh toán hoặc Đã hủy thì không thể hủy lại đơn đó. "
                "Nếu bị từ chối vì đang có lượt ThanhToan Đang xử lý, khách có thể chờ lượt đó kết thúc rồi thử lại "
                "(khi đơn vẫn còn Chờ thanh toán và chưa quá thoiHanThanhToan).",
            ],
        ],
    )

    # Câu 5
    add_cau(doc, "Câu 5: Hai sơ đồ tuần tự hệ thống")
    add_para(
        doc,
        "Quy ước: đường liền là thông điệp yêu cầu từ Khách hàng đến Hệ thống; đường nét đứt là phản hồi từ Hệ thống "
        "về Khách hàng. Khung alt biểu diễn các nhánh thay thế theo điều kiện đã chọn ở Câu 4. "
        "Toàn bộ phần mềm được xem như một hộp đen tên Hệ thống; không vẽ lớp giao diện, điều khiển hay cơ sở dữ liệu.",
    )

    add_sub(doc, "5.1. SSD – Đặt hàng và áp dụng mã giảm giá")
    doc.add_picture(str(OUT_DIR / "ssd1_dat_hang.png"), width=Cm(16.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(
        doc,
        "Nhánh thành công: Hệ thống tạo đơn, giữ chỗ kho đến hết thoiHanThanhToan và trả thông tin đơn hàng "
        "(gồm maDonHang, thoiHanThanhToan). Nhánh thất bại (số lượng vượt tồn kho): Hệ thống từ chối, trả về lý do; "
        "không tạo đơn hàng, không trừ kho và không làm mất các mục trong giỏ hàng.",
        space_before=4,
    )

    add_sub(doc, "5.2. SSD – Hủy đơn hàng")
    doc.add_picture(str(OUT_DIR / "ssd2_huy_don.png"), width=Cm(16.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(
        doc,
        "Nhánh thành công: đơn đang Chờ thanh toán và không có ThanhToan Đang xử lý → Hệ thống hủy thành công, "
        "trạng thái Đã hủy, hoàn trả tồn kho. Nhánh thất bại: đơn không đủ điều kiện hủy → Hệ thống từ chối; "
        "trạng thái và tồn kho giữ nguyên.",
        space_before=4,
    )

    # Câu 6
    add_cau(doc, "Câu 6: Đối chiếu và giải thích mô hình")
    add_para(
        doc,
        "Thông điệp được chọn để đối chiếu là yeuCauDatHang(maKhachHang, danhSachSachVaSoLuong, codeGiamGia), "
        "vì đây là thông điệp làm thay đổi dữ liệu nghiệp vụ.",
    )
    add_para(
        doc,
        "Đối chiếu quan hệ (khi thành công): KhachHang – DonHang phát sinh liên kết giữa khách hàng và đơn mới; "
        "DonHang – ChiTietDonHang phát sinh một hoặc nhiều chi tiết; DauSach – ChiTietDonHang xác định đầu sách được mua; "
        "DonHang – MaGiamGia được liên kết nếu khách sử dụng mã; GioHang/ChiTietGioHang bị xóa các mục đã đặt. "
        "Các quan hệ và thuộc tính này đã có trong mô hình miền BT05 (đã bổ sung maDonHang, thoiHanThanhToan).",
    )
    add_table(
        doc,
        ["Khái niệm trong mô hình miền BT05", "Khi đặt hàng thành công", "Khi yêu cầu bị từ chối"],
        [
            [
                "DonHang",
                "Tạo mới với maDonHang; trangThaiDonHang = Chờ thanh toán; lưu ngayDatHang, thoiHanThanhToan, soTienGiam, tongTienThanhToan.",
                "Không tạo DonHang mới.",
            ],
            [
                "ChiTietDonHang",
                "Tạo các dòng chi tiết; lưu soLuongMua và donGiaLucMua.",
                "Không tạo ChiTietDonHang.",
            ],
            [
                "DauSach",
                "Giảm soLuongTonKho theo số lượng đặt để giữ chỗ đến hết thoiHanThanhToan.",
                "soLuongTonKho giữ nguyên.",
            ],
            [
                "GioHang và ChiTietGioHang",
                "Xóa khỏi giỏ các mục đã đặt thành công.",
                "Giữ nguyên giỏ hàng và các mục đã chọn.",
            ],
            [
                "MaGiamGia",
                "Nếu dùng mã hợp lệ: liên kết tối đa một MaGiamGia; số tiền giảm lưu ở DonHang.soTienGiam.",
                "Không ghi nhận mã vào đơn hàng mới.",
            ],
        ],
    )
    add_para(
        doc,
        "Thông tin cần lưu ý khi hoàn thiện mô hình miền: BT05 đã có maDonHang, thoiHanThanhToan ở DonHang; "
        "maGiaoDich và trạng thái Đang xử lý ở ThanhToan; soLuongTonKho ở DauSach để thể hiện giữ chỗ/hoàn trả kho. "
        "Không cần thêm lớp giao diện, lớp điều khiển hay CSDL vào mô hình miền chỉ để phục vụ SSD. "
        "Không bắt buộc tạo khái niệm mới trong phạm vi BT06.",
    )

    add_cau(
        doc,
        "Câu hỏi trình bày: Vì sao sơ đồ không vẽ các bước kiểm tra và lưu dữ liệu bên trong hệ thống nhưng vẫn thể hiện được kết quả thành công và thất bại?",
    )
    add_para(
        doc,
        "Vì đây là sơ đồ tuần tự hệ thống (SSD), mục đích là mô tả tương tác giữa actor và toàn bộ phần mềm "
        "được xem như một hộp đen. Sơ đồ chỉ thể hiện yêu cầu actor gửi vào ranh giới hệ thống và phản hồi mà "
        "actor quan sát được. Các bước kiểm tra quy tắc nghiệp vụ, tính toán, lưu dữ liệu, cập nhật trạng thái "
        "hoặc hoàn trả tồn kho là xử lý nội bộ nên không thể hiện thành thông điệp riêng trong SSD. Kết quả "
        "thành công hoặc thất bại được thể hiện bằng phản hồi của Hệ thống và các nhánh alt có điều kiện rõ ràng. "
        "Nhờ đó, sơ đồ tập trung vào hành vi bên ngoài của hệ thống, không phụ thuộc cách cài đặt bên trong.",
    )

    add_cau(doc, "Các giả định nghiệp vụ kế thừa từ BT05")
    for a in [
        "Mỗi khách hàng có tối đa một giỏ hàng hiện hành; sau khi đặt hàng thành công, các mục đã đặt được xóa khỏi giỏ.",
        "Tồn kho được trừ (giữ chỗ) ngay khi đơn hàng được tạo; sách chỉ được giữ chỗ đến hết thoiHanThanhToan và được hoàn lại khi khách hủy đơn hoặc hệ thống tự động hủy đơn quá hạn.",
        "Mỗi đơn hàng có maDonHang duy nhất và áp dụng tối đa một mã giảm giá; soTienGiam và donGiaLucMua được lưu cố định tại thời điểm đặt hàng.",
        "tongTienThanhToan được tính từ tổng các ChiTietDonHang trừ soTienGiam.",
        "Mỗi lần thử thanh toán có maGiaoDich riêng; một đơn hàng có thể có nhiều lượt thất bại nhưng tối đa một lượt Đang xử lý cùng lúc và tối đa một lượt Thành công trong vòng đời.",
        "Khách chỉ được chủ động hủy đơn khi đơn đang Chờ thanh toán và không có lượt ThanhToan Đang xử lý; đơn đã thanh toán không được hủy trong phạm vi bài làm.",
        "Không xóa dữ liệu giao dịch; hủy đơn chỉ đổi trạng thái để giữ lịch sử.",
        "Cửa hàng chỉ có một kho; tồn kho được quản lý bằng soLuongTonKho của DauSach.",
        "Mã giảm giá còn hiệu lực được đặt là tiền điều kiện của ca đặt hàng; nhánh thất bại của SSD đặt hàng tập trung vào vi phạm tồn kho.",
    ]:
        add_bullet(doc, a)

    save_all(doc)


if __name__ == "__main__":
    build()
