"""Draw black-and-white System Sequence Diagrams for BT06."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = Path(r"C:\Users\ADMIN\AndroidStudioProjects\DoAn_LTAndroi\_bt_review")
BLACK = "#000000"
GRAY = "#333333"


def setup_fig(title: str):
    fig, ax = plt.subplots(figsize=(11.5, 8.4), dpi=180)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold", pad=14, color=BLACK)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    return fig, ax


def actor_box(ax, x, y, w, h, label, subtitle=None):
    box = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        linewidth=1.5, edgecolor=BLACK, facecolor="white",
    )
    ax.add_patch(box)
    ax.text(x, y + (0.08 if subtitle else 0), label, ha="center", va="center",
            fontsize=12, fontweight="bold", color=BLACK)
    if subtitle:
        ax.text(x, y - 0.22, subtitle, ha="center", va="center",
                fontsize=8.5, color=GRAY, style="italic")


def lifeline(ax, x, y_top, y_bot):
    ax.plot([x, x], [y_bot, y_top], linestyle=(0, (3, 3)), color=BLACK, linewidth=1.2, zorder=1)


def solid_arrow(ax, x1, x2, y, label, label_y_offset=0.22):
    ax.annotate("", xy=(x2, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="-|>", color=BLACK, lw=1.5,
                                mutation_scale=14, shrinkA=0, shrinkB=0), zorder=3)
    ax.text((x1 + x2) / 2, y + label_y_offset, label, ha="center", va="bottom",
            fontsize=9.0, color=BLACK,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.95))


def dashed_arrow(ax, x1, x2, y, label, label_y_offset=0.22):
    ax.annotate("", xy=(x2, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="-|>", color=BLACK, lw=1.35,
                                linestyle=(0, (4, 3)), mutation_scale=14,
                                shrinkA=0, shrinkB=0), zorder=3)
    ax.text((x1 + x2) / 2, y + label_y_offset, label, ha="center", va="bottom",
            fontsize=8.8, color=BLACK,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.95))


def alt_frame(ax, x, y, w, h, mid_y, cond1, cond2):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, linewidth=1.5, edgecolor=BLACK))
    tab_w, tab_h = 0.78, 0.38
    ax.add_patch(Rectangle((x, y + h - tab_h), tab_w, tab_h, linewidth=1.3,
                            edgecolor=BLACK, facecolor="white"))
    ax.text(x + tab_w / 2, y + h - tab_h / 2, "alt", ha="center", va="center",
            fontsize=10, fontweight="bold", color=BLACK)
    ax.plot([x, x + w], [mid_y, mid_y], linestyle=(0, (2, 2)), color=BLACK, linewidth=1.1)
    ax.text(x + 0.18, y + h - tab_h - 0.18, cond1, ha="left", va="top", fontsize=8.8, color=BLACK)
    ax.text(x + 0.18, mid_y - 0.16, cond2, ha="left", va="top", fontsize=8.8, color=BLACK)


def draw_ssd1():
    fig, ax = setup_fig("SSD 1 – Đặt hàng và áp dụng mã giảm giá")
    x_a, x_s = 2.2, 9.6
    actor_box(ax, x_a, 9.15, 2.2, 0.7, "Khách hàng", "<<actor>>")
    actor_box(ax, x_s, 9.15, 2.2, 0.7, "Hệ thống", "<<system>>")
    lifeline(ax, x_a, 8.75, 0.55)
    lifeline(ax, x_s, 8.75, 0.55)

    solid_arrow(ax, x_a, x_s, 7.85,
                "yeuCauDatHang(maKhachHang, danhSachSachVaSoLuong, codeGiamGia)", 0.18)
    ax.text((x_a + x_s) / 2, 7.55,
            "(danhSach lấy từ giỏ hàng; codeGiamGia có thể trống)",
            ha="center", va="top", fontsize=8, color=GRAY, style="italic")

    alt_frame(ax, 1.15, 0.85, 9.7, 6.05, 3.5,
              "[số lượng đặt ≤ tồn kho]",
              "[else: số lượng đặt vượt tồn kho]")

    dashed_arrow(
        ax, x_s, x_a, 5.55,
        "thongBaoDatHangThanhCong(maDonHang, thoiHanThanhToan,\nsoTienGiam, tongTienThanhToan, trangThaiDonHang)",
        0.10,
    )
    dashed_arrow(ax, x_s, x_a, 2.1, "thongBaoDatHangThatBai(lyDo)", 0.18)

    path = OUT / "ssd1_dat_hang.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Wrote", path)


def draw_ssd2():
    fig, ax = setup_fig("SSD 2 – Hủy đơn hàng")
    x_a, x_s = 2.2, 9.6
    actor_box(ax, x_a, 9.15, 2.2, 0.7, "Khách hàng", "<<actor>>")
    actor_box(ax, x_s, 9.15, 2.2, 0.7, "Hệ thống", "<<system>>")
    lifeline(ax, x_a, 8.75, 0.55)
    lifeline(ax, x_s, 8.75, 0.55)

    solid_arrow(ax, x_a, x_s, 7.85, "yeuCauHuyDonHang(maKhachHang, maDonHang)", 0.18)
    ax.text((x_a + x_s) / 2, 7.55,
            "(maKhachHang dùng để xác định quyền sở hữu đơn hàng)",
            ha="center", va="top", fontsize=8, color=GRAY, style="italic")

    alt_frame(
        ax, 1.15, 0.85, 9.7, 6.05, 3.5,
        "[đơn đang Chờ thanh toán và không có ThanhToan Đang xử lý]",
        "[else: đơn không hủy được (đã Đã thanh toán/Đã hủy hoặc đang Đang xử lý)]",
    )

    dashed_arrow(
        ax, x_s, x_a, 5.55,
        "thongBaoHuyDonHangThanhCong(maDonHang, trangThaiMoi = \"Đã hủy\")",
        0.18,
    )
    dashed_arrow(ax, x_s, x_a, 2.1, "thongBaoHuyDonHangThatBai(lyDo)", 0.18)

    path = OUT / "ssd2_huy_don.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Wrote", path)


if __name__ == "__main__":
    draw_ssd1()
    draw_ssd2()
