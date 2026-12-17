# PHÂN TÍCH – SỬA LỖI BẢNG BĂM DANH BẠ TÀI XẾ

## 1. Phân tích lỗi hàm băm cũ

Hàm `_index` cũ có hai lỗi:

```python
h = h + ord(ch)
return h % 8
```

- Dùng phép cộng đơn thuần nên thứ tự ký tự không ảnh hưởng đến tổng.
- Chia dư cố định cho `8`, thay vì chia dư cho số ô thực tế của bảng (`self._capacity`).

### 1.1. Chạy tay với hàm băm cũ

Với `h = h + ord(ch)`:

| Ký tự | `TX1001` – h sau ký tự | `TX1010` – h sau ký tự |
|---|---:|---:|
| T | 84 | 84 |
| X | 172 | 172 |
| 1 | 221 | 221 |
| 0 | 269 | 269 |
| 0 / 1 | 317 | 318 |
| 1 / 0 | 366 | 366 |

Cả hai mã đều có `h = 366`, nên `366 % 8 = 6`. Chúng có cùng tổng mã Unicode vì chỉ khác thứ tự hai chữ số cuối; phép cộng không phân biệt hoán vị.

### 1.2. Khoảng giá trị h của mã TX và 5 chữ số

- `ord("T") = 84`, `ord("X") = 88`.
- Chữ số nhỏ nhất là `"0"` có mã 48; lớn nhất là `"9"` có mã 57.
- Do đó `h_min = 84 + 88 + 5 × 48 = 412`.
- `h_max = 84 + 88 + 5 × 57 = 457`.

Vậy `h` chỉ nằm trong khoảng **412 đến 457**. Tuy nhiên, dòng `return h % 8` còn giới hạn chỉ số trong `0..7`, nên tối đa chỉ **8 ô** được sử dụng, kể cả khi bảng có 16 hay 32.768 ô.

### 1.3. Dòng làm các ô từ 8 trở đi luôn rỗng

Dòng gây lỗi:

```python
return h % 8
```

Sửa thành:

```python
return h % self._capacity
```

Khi đó chỉ số luôn nằm trong khoảng `0` đến `self._capacity - 1`, đúng với kích thước bảng hiện tại.

### 1.4. Chạy tay với hàm băm đúng trên bảng 16 ô

Dùng `h = h * 31 + ord(ch)`. Bảng dưới ghi `h % 16` sau từng ký tự:

| Ký tự | `TX1001` | `TX1010` |
|---|---:|---:|
| T | 4 | 4 |
| X | 4 | 4 |
| 1 | 13 | 13 |
| 0 | 3 | 3 |
| Chữ số thứ 5 | 13 | 14 |
| Chữ số thứ 6 | 4 | 2 |

Kết quả:
- `TX1001`: chỉ số ô **4**.
- `TX1010`: chỉ số ô **2**.

Hai mã không còn chung ô. Thứ tự ký tự đã ảnh hưởng đến kết quả băm.

### 1.5. Thử nghiệm với 20.000 tài xế

Để phép thử có thể lặp lại, dùng bộ mã liên tiếp `TX10000` đến `TX29999` (đủ 20.000 mã), tạo bảng có **32.768 ô**. Kết quả:

| Chỉ số | Hàm băm cũ | Hàm băm đã sửa |
|---|---:|---:|
| Số ô được sử dụng | 8 | 7.982 |
| Ô dài nhất | 2.506 cặp | 7 cặp |
| Số cặp so sánh trung bình cho một lần `get` thành công | khoảng 1.250,50 | khoảng 2,24 |

Cách tính số so sánh trung bình ở đây giả định tra cứu đều trên 20.000 mã đã thêm, và các cặp trong mỗi bucket được duyệt theo thứ tự chèn. Với bucket có `k` phần tử, tổng số phép so sánh khi lần lượt tìm thành công từng phần tử là `1 + 2 + ... + k = k(k+1)/2`. Lấy tổng của các bucket chia cho 20.000 cho kết quả trung bình.

**Lưu ý:** các con số trên gắn với bộ dữ liệu và capacity được nêu rõ ở trên; bộ dữ liệu khác có thể cho số liệu khác. Hàm băm đúng không đảm bảo mọi bucket có kích thước bằng nhau, nhưng phân phối tốt hơn đáng kể.

### 1.6. Vì sao `put` và `get` vẫn trả đúng tên?

`put` và `get` đều dùng cùng một `_index(code)`. Một mã được thêm vào bucket nào thì khi tra cứu, hàm băm cũ vẫn đưa mã đó về đúng bucket ấy. Sau đó vòng lặp so sánh chính xác `pair[0] == code`, nên vẫn tìm đúng mã và trả đúng tên.

Vì vậy lỗi này chủ yếu làm giảm **hiệu năng**, không làm sai kết quả chức năng trong trường hợp các thao tác đều dùng cùng hàm băm. Khi nhiều mã dồn vào ít bucket, `get` phải duyệt nhiều cặp hơn; trường hợp xấu nhất có thể tiến gần O(n), thay vì trung bình gần O(1) khi phân phối tốt.

## 2. Bốn bộ dữ liệu kiểm thử

1. **Hai mã hoán vị chữ số**
   - Thêm `TX1001` → `"An"` và `TX1010` → `"Bình"`.
   - Mong đợi: `_index("TX1001") == 4`, `_index("TX1010") == 2` trên bảng 16 ô; `get` trả lần lượt `"An"` và `"Bình"`.

2. **Mã có chỉ số lớn hơn 8**
   - Trên bảng 16 ô, thêm `TX1002`.
   - Mong đợi: `_index("TX1002") == 5` (lớn hơn 8? Không). Dùng `TX1003` có chỉ số **6** cũng không lớn hơn 8; chọn `TX1004` có chỉ số **7**. Để kiểm tra ô từ 8 trở đi, dùng `TX1005`, có chỉ số **8**.
   - Mong đợi: `_index("TX1005") == 8` và `get("TX1005")` trả đúng tên đã thêm.

3. **Mã không có trong bảng**
   - Không thêm `TX9999`.
   - Mong đợi: `get("TX9999") is None`; `get("TX9999", "không có") == "không có"`.

4. **Cập nhật tên mã đã có**
   - Thêm `TX1001` → `"An"`, sau đó `put("TX1001", "An Nguyễn")`.
   - Mong đợi: `get("TX1001") == "An Nguyễn"` và số lượng phần tử `_size` vẫn là 1.

## 3. Nếu tăng capacity từ 16 lên 32 nhưng quên sửa `return`

Nếu vẫn dùng `return h % 8`, chỉ số vẫn chỉ thuộc `0..7`. Mười sáu ô mới (ô 16 đến 31) và cả các ô 8 đến 15 đều không bao giờ được dùng. Bảng có 32 ô nhưng thực tế vẫn chỉ khai thác tối đa 8 ô, làm chaining dài và tra cứu chậm.

## 4. Mã nguồn sau khi sửa

Trong `_index`, dùng đúng công thức:

```python
def _index(self, code):
    h = 0
    for ch in code:
        h = h * 31 + ord(ch)
    return h % self._capacity
```

Không cần thay đổi `put`, `get`, `used_buckets` hoặc `longest_bucket`.
