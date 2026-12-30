# Phân tích và thiết kế: đo độ mạnh của bảng test

## 1. Input / Output

Ký hiệu: `case = ((quantity, price), expected)`, `cases` là list các `case`, `mutants` là list các hàm `(quantity, price)`. Số thứ tự của dòng và của bản lỗi đều tính từ 1.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `killed_by` | `case`: tuple; `mutants`: list hàm | `list[int]`: các bản lỗi trả khác `expected` | Bản lỗi báo lỗi: tính là bị bắt (bẫy 1). `mutants` rỗng: `[]` |
| `survivors` | `cases`: list; `mutants`: list hàm | `list[int]`: các bản lỗi không dòng nào bắt | `cases` rỗng: mọi bản lỗi đều lọt. `mutants` rỗng: `[]` |
| `score_line` | như trên | `str`: `điểm đột biến b/t (p%), lọt: ...`, `p = b * 100 // t` | `mutants` rỗng: `0/0 (100%), lọt: không`, không chia cho 0 (bẫy 4). `cases` rỗng và có bản lỗi: `0/t (0%)` |
| `useless_rows` | như trên | `list[int]`: các dòng không bắt được bản nào | `cases` rỗng: `[]`. `mutants` rỗng: mọi dòng đều vô dụng với bộ này (bẫy 2) |
| `minimize` | như trên | `list[int]`: số thứ tự dòng theo thứ tự chọn | `cases` hoặc `mutants` rỗng: `[]` (bẫy 4). Chỉ tính lợi ích còn lại (bẫy 3). Hòa: dòng đứng trước |

Bẫy 5 không làm thay đổi đầu ra của hàm nào. Đây là giới hạn của phép đo, được bàn ở mục 4.

## 2. Năm bản lỗi

Bảng của đồng nghiệp chỉ có các số lượng 5, 9, 1 và 60.

| Bản lỗi | Chỗ sai | Một dòng bắt được (tính tay) | Vì sao bảng của đồng nghiệp để lọt |
|---|---|---|---|
| 1 | Mốc 10: `>=` thành `>` | `(10, 20)`: đúng 10×20×95//100 = 190; lỗi giảm 0% = 200 | Chỉ khác bản đúng khi số lượng bằng 10, bảng không có dòng này |
| 2 | Mốc 50: `>=` thành `>` | `(50, 20)`: đúng 50×20×90//100 = 900; lỗi giảm 5% = 950 | Chỉ khác khi số lượng bằng 50; dòng 60 đã vượt mốc nên hai bản cho kết quả như nhau |
| 3 | Mốc 10 giảm 10% thay vì 5% | `(10, 20)`: đúng 190; lỗi 10×20×90//100 = 180 | Chỉ khác ở khoảng 10 đến 49 món, bảng không có dòng nào trong khoảng này |
| 4 | Mốc 50 giảm 5% thay vì 10% | `(50, 20)`: đúng 900; lỗi 50×20×95//100 = 950 | **Không lọt**: dòng `(60, 10)` cho 570, khác 540 |
| 5 | Số lượng tối thiểu bị đặt là 1 | `(0, 20)`: đúng 0; lỗi tính thành 1×20 = 20 | Chỉ khác khi số lượng bằng 0, bảng không có dòng này |

## 3. Giải thuật minimize, lưu đồ và chạy tay

1. Tính trước tập bản lỗi mà mỗi dòng bắt được. Tập đã bị bắt ban đầu rỗng, bảng rút gọn rỗng.
2. Với mỗi dòng, lợi ích = số bản lỗi dòng đó bắt mà **chưa bị bắt**.
3. Chọn dòng có lợi ích lớn nhất. Chỉ thay dòng đang giữ khi lợi ích lớn hơn hẳn, nên khi hòa thì dòng đứng trước thắng.
4. Nếu lợi ích lớn nhất bằng 0 thì dừng.
5. Thêm dòng được chọn, đánh dấu các bản lỗi nó bắt, quay lại bước 2.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Tính tập bản lỗi mỗi dòng bắt được]
    B --> C[covered = rỗng, chosen = rỗng]
    C --> D[Tính lợi ích còn lại của từng dòng]
    D --> E{Lợi ích lớn nhất > 0?}
    E -- Không --> F([Trả về chosen])
    E -- Có --> G[Chọn dòng đứng trước trong các dòng lợi ích lớn nhất]
    G --> H[Thêm vào chosen, cập nhật covered]
    H --> D
```

Chạy tay trên bảng tám dòng (d1 đến d8 là các dòng):

| Lượt | d1 | d2 | d3 | d4 | d5 | d6 | d7 | d8 | Dòng được chọn | Bản lỗi đã bị bắt |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 2 | 0 | 2 | 1 | 1 | 1 | 0 | 2 (hòa với dòng 4, dòng 2 đứng trước) | {1, 3} |
| 2 | 0 | 0 | 0 | 2 | 0 | 1 | 1 | 0 | 4 | {1, 2, 3, 4} |
| 3 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 6 | {1, 2, 3, 4, 5} |
| 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | Dừng | {1, 2, 3, 4, 5} |

Kết quả: `[2, 4, 6]`. Tham lam nói chung không bảo đảm cho bảng ngắn nhất, nhưng ở đây 3 dòng là tối thiểu vì mỗi dòng bắt nhiều nhất 2 bản mà có 5 bản.

## 4. Bảng rút gọn có thay được bảng đầy đủ không

**Không nên.** Điểm 5/5 chỉ nói rằng ba dòng này bắt được năm bản lỗi đã biết, không bảo đảm bắt được lỗi khác.

Bản lỗi thứ sáu: mốc 10 bị viết nhầm thành `quantity >= 9` (giảm sớm một món).

```python
make_variant(lambda q: q >= 9, lambda q: q >= 50, 5, 10, 0)
```

- Dòng 3 `((9, 20), 180)` bắt được: bản lỗi trả 9×20×95//100 = 171.
- Dòng 2, 4, 6 (số lượng 10, 50, 0) đều cho kết quả đúng nên bảng rút gọn để lọt.

Dòng 3 thuộc nhóm "ngay dưới mốc" và bị coi là vô dụng chỉ vì bộ năm bản lỗi không có lỗi loại này. Tương tự, dòng 8 `((1, 7), 7)` kiểm tra trường hợp một phần tử. Nên giữ bảng tám dòng; `minimize` dùng để biết dòng nào đang đóng góp cho điểm đột biến, hoặc để chạy kiểm tra nhanh.

## 5. Độ phức tạp

Với r dòng, m bản lỗi, và giả sử mỗi lần gọi bản lỗi tốn O(1):

- Tính trước các tập: r × m lần gọi, O(r·m).
- Mỗi lượt chọn: duyệt r dòng, mỗi dòng trừ tập tốn O(m), tổng O(r·m).
- Mỗi lượt bắt thêm ít nhất một bản lỗi và dùng một dòng mới, nên có nhiều nhất min(r, m) lượt chọn (cộng một lượt để dừng).

Thời gian: **O(r·m·min(r, m))** khi r, m ≥ 1. Bộ nhớ: **O(r·m)**.
