import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

devices_db = [
    {
        "id": "M01",
        "location": "Mechanical Shop A",
        "old_index": 12000.0,
        "new_index": 14500.0,
        "status": "Normal",
    },
    {
        "id": "M02",
        "location": "Assembly Line B",
        "old_index": 45000.0,
        "new_index": 98000.0,
        "status": "Normal",
    },
    {
        "id": "M03",
        "location": "Welding Area C",
        "old_index": 5000.0,
        "new_index": 5000.0,
        "status": "Overload",
    },
]


def find_device_by_id(devices_list, device_id):
    for device in devices_list:
        if device["id"] == device_id:
            return device
    return None


def show_devices(devices_list):

    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return

    print("\n--- DANH SÁCH THIẾT BỊ GIÁM SÁT ---")
    print(
        f"{'MÃ THIẾT BỊ':<12} | {'VỊ TRÍ PHÂN XƯỞNG':<22} | {'CHỈ SỐ CŨ':>12} | {'CHỈ SỐ MỚI':>12} | TRẠNG THÁI"
    )
    print("-" * 75)

    for device in devices_list:
        print(
            f"{device['id']:<12} | {device['location']:<22} | {device['old_index']:>12,f} | {device['new_index']:>12,f} | {device['status']}"
        )
    print("-" * 75)


def update_indices(devices_list):
    print("\n--- CẬP NHẬT CHỈ SỐ ĐIỆN TIÊU THỤ ---")

    device_id = input("Nhập mã thiết bị cần cập nhật chỉ số: ").strip()
    if device_id == "":
        print(
            "[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!"
        )
        return

    device = find_device_by_id(devices_list, device_id)
    if device is None:
        print(
            "[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!"
        )
        return

    while True:
        try:
            old_input = input("Nhập chỉ số cũ mới: ").strip()
            old_index = float(old_input)
            if old_index < 0:
                print(
                    "[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!"
                )
                continue
            break
        except ValueError:
            print(
                "[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!"
            )
            logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện")

    while True:
        try:
            new_input = input("Nhập chỉ số mới: ").strip()
            new_index = float(new_input)
            if new_index < 0:
                print(
                    "[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!"
                )
                continue
            if new_index < old_index:
                print(
                    "[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!"
                )
                continue
            break
        except ValueError:
            print(
                "[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!"
            )
            logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện")

    device["old_index"] = old_index
    device["new_index"] = new_index

    print(f"[Thành công]: Đã check-in số liệu cho thiết bị {device_id}")
    logger.info(f"[Thành công]: Đã check-in số liệu cho thiết bị {device_id}")


def trigger_overload_alert(devices_list):
    print("\n--- KÍCH HOẠT TRẠNG THÁI CẢNH BÁO QUÁ TẢI ---")

    device_id = input("Nhập mã thiết bị cần kiểm tra quá tải: ").strip()
    device = find_device_by_id(devices_list, device_id)

    if device is None:
        print(
            "[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!"
        )
        return

    current_consumption = device["new_index"] - device["old_index"]

    if current_consumption > 5000.0:
        if device["status"] == "Overload":
            print(
                "[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!"
            )
        elif device["status"] == "Normal":
            device["status"] = "Overload"
            print(
                f"[Thành công]: Thiết bị {device_id} đã được chuyển sang trạng thái OVERLOAD"
            )
            logger.warning(
                f"[Cảnh báo]: Thiết bị {device_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!"
            )
    else:
        print(
            f"Thiết bị {device_id} có mức tiêu thụ an toàn ({current_consumption:,} kWh). Không cần kích hoạt cảnh báo."
        )


def calculate_energy_financials(devices_list):

    if not devices_list:
        return (0.0, 0.0, 0.0)

    total_kwh = 0.0
    for device in devices_list:
        total_kwh += device["new_index"] - device["old_index"]

    base_price = total_kwh * 3000

    discount_percentage = 0.0
    if total_kwh >= 50000.0:
        discount_percentage = 3.0

    discount_amount = base_price * (discount_percentage / 100.0)
    final_payment = base_price - discount_amount

    return (total_kwh, discount_percentage, final_payment)


def main():
    while True:
        print("""
        ============= SMART ENERGY MONITOR =============
        1. Xem danh sách thiết bị giám sát
        2. Cập nhật chỉ số điện tiêu thụ (Check-in số liệu)
        3. Kích hoạt trạng thái cảnh báo quá tải
        4. Tính tổng lượng điện & Chi phí năng lượng
        5. Đóng hệ thống
        ================================================
        """)

        try:
            choice = int(input("Chọn chức năng (1-5): "))

            if choice < 1 or choice > 5:
                print(
                    "[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!"
                )
                continue

        except ValueError:
            print(
                "[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!"
            )
            continue
        match choice:
            case 5:
                print(
                    "Cảm ơn bạn đã sử dụng hệ thống Smart Energy Monitor. Đóng hệ thống!"
                )
                break
            case 1:
                show_devices(devices_db)
            case 2:
                update_indices(devices_db)
            case 3:
                trigger_overload_alert(devices_db)
            case 4:
                print("\n--- TỔNG HỢP DỮ LIỆU TÀI CHÍNH NĂNG LƯỢNG ---")
                tong_kwh, phan_tram_giam, tong_tien = calculate_energy_financials(
                    devices_db
                )
                print(f"Tổng lượng điện tiêu thụ toàn nhà máy: {tong_kwh:,} kWh")
                print(f"Tỷ lệ chiết khấu năng lượng nhà nước: {phan_tram_giam}%")
                print(f"Tổng chi phí năng lượng sau chiết khấu: {tong_tien:,} VND")


if __name__ == "__main__":
    main()