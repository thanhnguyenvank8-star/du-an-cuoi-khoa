def tinh_tien_dong(don_gia: int, so_luong: int) -> int:
    """Tinh thanh tien cua mot dong hoa don = don gia x so luong."""
    if so_luong <= 0:
        raise ValueError("so_luong phai lon hon 0")
    if don_gia < 0:
        raise ValueError("don_gia khong duoc am")
    return don_gia * so_luong


if __name__ == "__main__":
    # Ba truong hop thu
    assert tinh_tien_dong(25000, 2) == 50000
    assert tinh_tien_dong(30000, 1) == 30000
    assert tinh_tien_dong(45000, 3) == 135000
    print("Moc 1: ca 3 truong hop thu deu dung")