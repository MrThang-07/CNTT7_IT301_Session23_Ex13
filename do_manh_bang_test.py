"""Đo độ mạnh của một bảng test bằng các bản lỗi cố ý, cho hàm tính giá sỉ trên KiotViet."""


def bulk_price(quantity, price):
    """Có sẵn. Bản đúng: tiền hàng giá sỉ (nghìn đồng); từ 10 món giảm 5%, từ 50 món giảm 10%, làm tròn xuống."""
    percent = 0
    if quantity >= 50:
        percent = 10
    elif quantity >= 10:
        percent = 5
    return quantity * price * (100 - percent) // 100


def make_variant(tier1, tier2, percent1, percent2, floor):
    """Có sẵn. Tạo một bản lỗi của bulk_price từ hai điều kiện mốc, hai mức giảm và số lượng tối thiểu."""
    def price_of(quantity, price):
        quantity = max(quantity, floor)
        percent = 0
        if tier2(quantity):
            percent = percent2
        elif tier1(quantity):
            percent = percent1
        return quantity * price * (100 - percent) // 100
    return price_of


MUTANTS = [
    make_variant(lambda q: q > 10, lambda q: q >= 50, 5, 10, 0),   # bản lỗi 1: nhầm >= thành > ở mốc 10
    make_variant(lambda q: q >= 10, lambda q: q > 50, 5, 10, 0),   # bản lỗi 2: nhầm >= thành > ở mốc 50
    make_variant(lambda q: q >= 10, lambda q: q >= 50, 10, 10, 0),  # bản lỗi 3: mốc 10 giảm nhầm 10%
    make_variant(lambda q: q >= 10, lambda q: q >= 50, 5, 5, 0),    # bản lỗi 4: mốc 50 chỉ giảm 5%
    make_variant(lambda q: q >= 10, lambda q: q >= 50, 5, 10, 1),   # bản lỗi 5: số lượng 0 bị tính thành 1
]
TABLE = [((5, 20), 100), ((10, 20), 190), ((9, 20), 180), ((50, 20), 900), ((49, 20), 931), ((0, 20), 0), ((100, 10), 900), ((1, 7), 7)]
WEAK = [((5, 20), 100), ((9, 20), 180), ((1, 7), 7), ((60, 10), 540)]


def _is_killed(mutant, args, expected):
    """True nếu bản lỗi trả khác expected hoặc báo lỗi."""
    try:
        return mutant(*args) != expected
    except Exception:
        return True


def killed_by(case, mutants):
    """List số thứ tự (từ 1) các bản lỗi mà dòng ((quantity, price), expected) bắt được; báo lỗi cũng là bị bắt."""
    args, expected = case
    return [number for number, mutant in enumerate(mutants, 1) if _is_killed(mutant, args, expected)]


def survivors(cases, mutants):
    """List số thứ tự các bản lỗi không bị dòng nào bắt."""
    killed = set()
    for case in cases:
        killed.update(killed_by(case, mutants))
    return [number for number in range(1, len(mutants) + 1) if number not in killed]


def score_line(cases, mutants):
    """Dòng điểm đột biến: số bản lỗi bị bắt trên tổng số, phần trăm làm tròn xuống, và các bản lọt."""
    alive = survivors(cases, mutants)
    total = len(mutants)
    killed_count = total - len(alive)
    percent = killed_count * 100 // total if total else 100
    alive_text = ", ".join(f"bản {number}" for number in alive) if alive else "không"
    return f"điểm đột biến {killed_count}/{total} ({percent}%), lọt: {alive_text}"


def useless_rows(cases, mutants):
    """List số thứ tự (từ 1) các dòng không bắt được bản lỗi nào."""
    return [number for number, case in enumerate(cases, 1) if not killed_by(case, mutants)]


def minimize(cases, mutants):
    """Tham lam: chọn dần dòng bắt được nhiều bản lỗi CHƯA bị bắt nhất (hòa thì dòng đứng trước); trả list số thứ tự theo thứ tự chọn."""
    kills = [set(killed_by(case, mutants)) for case in cases]
    covered = set()
    chosen = []
    while True:
        best_number, best_gain = None, 0
        for number, killed in enumerate(kills, 1):
            gain = len(killed - covered)  # chỉ đếm bản lỗi chưa bị bắt
            # Hòa: dùng ">" (không phải ">=") nên dòng đứng trước được giữ lại.
            if gain > best_gain:
                best_number, best_gain = number, gain
        # Dừng: không dòng nào bắt thêm được bản lỗi mới.
        if best_number is None:
            return chosen
        chosen.append(best_number)
        covered |= kills[best_number - 1]


if __name__ == "__main__":
    print("Bảng của đồng nghiệp:", score_line(WEAK, MUTANTS))
    print("Bảng tám dòng       :", score_line(TABLE, MUTANTS))
    for number, case in enumerate(TABLE, 1):
        print(f"  dòng {number} {case} bắt {killed_by(case, MUTANTS)}")
    print("Dòng không bắt được gì:", useless_rows(TABLE, MUTANTS))
    print("Bảng rút gọn gồm các dòng:", minimize(TABLE, MUTANTS))
