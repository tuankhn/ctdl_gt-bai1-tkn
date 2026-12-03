"""Chương trình menu dòng lệnh xếp pallet kho Vinamilk. Chạy: python main.py"""
from xep_pallet import ways, count_calls, layouts, parse_length, benchmark

SIZES = (20, 24, 28)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINAMILK BÌNH DƯƠNG - XẾP PALLET =====")
    print("1. Số cách xếp một dãy kệ")
    print("2. Số lời gọi của bản không nhớ")
    print("3. Liệt kê các cách xếp")
    print("4. Đo bản không nhớ và bản lru_cache")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    while True:
        show_menu()
        lua_chon = input("Chọn chức năng (1-5): ").strip()

        if lua_chon == "1":
            try:
                n = parse_length(input("Chiều dài dãy kệ (m): "), 1000)
                so_cach, cach_tinh = ways(n)
                chuoi_so = str(so_cach)
                hien_thi = chuoi_so if len(chuoi_so) <= 30 else f"số có {len(chuoi_so)} chữ số"
                print(f"Dãy {n} m có {hien_thi} cách xếp (tính bằng {cach_tinh}).")
            except ValueError as loi:
                print(f"Lỗi: {loi}")

        elif lua_chon == "2":
            try:
                n = parse_length(input("Chiều dài dãy kệ (m): "), 30)
                so_lan_goi = count_calls(n)
                print(f"Bản không nhớ gọi hàm {so_lan_goi} lần với n = {n}.")
            except ValueError as loi:
                print(f"Lỗi: {loi}")

        elif lua_chon == "3":
            try:
                n = parse_length(input("Chiều dài dãy kệ (m): "), 8)
                danh_sach = layouts(n)
                print(f"{len(danh_sach)} cách: {', '.join(danh_sach)}")
            except ValueError as loi:
                print(f"Lỗi: {loi}")

        elif lua_chon == "4":
            cac_dong = benchmark(SIZES)
            print("n | không nhớ (ms) | lru_cache (ms)")
            for n, ms_khong_nho, ms_lru_cache in cac_dong:
                print(f"{n} | {ms_khong_nho:.1f} | {ms_lru_cache:.3f}")

        elif lua_chon == "5":
            print("Đã lưu phương án xếp kho. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
