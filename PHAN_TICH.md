# Phân tích và thiết kế: điện tiêu thụ theo ngày EVN

## 1. Input / Output

| Chức năng                      | Dữ liệu nhập (kiểu)                      | Kết quả in ra khi hợp lệ                                                                                                                               | Thông báo trong các bẫy                                                                     |
| ------------------------------ | ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| 1. Xem chỉ số từng ngày        | không có                                 | `Ngày i: x kWh` (i = 1..n), cuối in `Có n ngày, tổng t kWh`                                                                                            | không có (luôn hợp lệ)                                                                      |
| 2. Tổng điện trong khoảng ngày | `first`, `last` (int 1..n)               | `Ngày first đến last: t kWh`                                                                                                                           | `first > last` → ValueError `Khoảng ngày không hợp lệ: first - last`                        |
| 3. So với kỳ liền trước        | `first`, `last` (int 1..n)               | `Ngày first đến last: t kWh, kỳ trước p kWh, chênh ±d kWh` (d có dấu; bằng nhau in `+0`) hoặc `... chưa đủ dữ liệu kỳ trước` khi kỳ trước cần ngày ≤ 0 | như trên                                                                                    |
| 4. Kỳ dùng nhiều điện nhất     | `k` (int 1..n)                           | `Kỳ k ngày dùng nhiều nhất: ngày s đến e, t kWh`                                                                                                       | `k` sai → `Số ngày phải là số nguyên từ 1 đến n`; `k` ngoài 1..n → None (màn hình: thử lại) |
| 5. Các kỳ vượt ngưỡng          | `k` (int 1..n), `limit` (int 0..1000000) | `Có m kỳ k ngày vượt limit kWh, bắt đầu từ ngày: ...` hoặc `Không có kỳ k ngày nào vượt limit kWh`                                                     | như trên                                                                                    |
| 6. Thoát                       | không có                                 | in `Tạm biệt!`, dừng                                                                                                                                   | —                                                                                           |

Lỗi nhập (không phải số, ngoài miền) được `check_int` báo thành
`<tên> phải là số nguyên từ <low> đến <high>`; menu in `Lỗi: <thông báo>` rồi quay lại vòng lặp, không dừng chương trình.

## 2. Luồng chương trình

```
usage = make_usage()
prefix = build_prefix(usage)          # dựng MỘT lần đầu chương trình
lặp mãi:
    in menu, đọc lựa chọn
    1: in từng ngày + tổng (prefix[n])
    2: hỏi first, last → prefix[last] - prefix[first-1]
    3: hỏi first, last → so kỳ này với kỳ liền trước cùng độ dài
    4: hỏi k → quét cửa sổ trượt, tìm max (bằng nhau giữ kỳ sớm nhất)
    5: hỏi k và ngưỡng → quét, liệt kê ngày bắt đầu có tổng > ngưỡng
    6: thoát
    lựa chọn sai: in cảnh báo, không dừng
```

## 3. Mảng cộng dồn của 20 ngày mẫu

`prefix[i] = tổng kWh từ ngày 1 đến ngày i`, `prefix[0] = 0`:

| i         | 0   | 1   | 2   | 3   | 4   | 5   | 6   | 7   | 8   | 9   | 10  | 11  | 12  | 13  | 14  | 15  | 16  | 17  | 18  | 19  | 20  |
| --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prefix[i] | 0   | 8   | 15  | 24  | 36  | 51  | 65  | 74  | 82  | 90  | 101 | 119 | 140 | 159 | 169 | 178 | 185 | 201 | 221 | 238 | 246 |

- Công thức tổng một kỳ `[a, b]`: `t = prefix[b] - prefix[a-1]` — một phép trừ, O(1).
- Kỳ liền trước của `[a, b]`: `[a - (b-a+1), a-1]`. Điều kiện **đủ ngày**: `a - (b-a+1) ≥ 1`.
- Chạy tay:
  - `[4, 6]`: kỳ trước `[1, 3]` = 24 kWh, kỳ này 41 kWh → chênh +17 (vừa đủ).
  - `[11, 13]`: kỳ trước `[8, 10]` = 27 kWh, kỳ này 58 kWh → chênh +31.
  - `[3, 5]`: cần ngày 0 → chưa đủ dữ liệu kỳ trước.

## 4. Kỳ k ngày: hai ô, phạm vi của ngày bắt đầu, số kỳ

Kỳ bắt đầu ở ngày `s` chiếm hai ô cộng dồn: `tổng = prefix[s + k - 1] - prefix[s - 1]`.
`s` chạy từ `1` đến `n - k + 1`, nên có đúng `n - k + 1` kỳ; `k > n` hoặc `k < 1` thì không có kỳ hợp lệ (hàm trả `None` / list rỗng).
`peak_period` quét mọi `s`, giữ tổng lớn nhất; bằng nhau thì giữ kỳ **sớm nhất** (chỉ thay khi `total > best`, không dùng `>=`).
`periods_over` tương tự, chỉ nhận `k` trong 1..n rồi thu các `s` có tổng **lớn hơn hẳn** ngưỡng.

## 5. Cửa sổ trượt so với mảng cộng dồn; Big-O

| Thao tác     | Cách cũ (cộng từng ngày) | Mảng cộng dồn   |
| ------------ | ------------------------ | --------------- |
| Tổng một kỳ  | O(k)                     | O(1)            |
| peak_period  | O(n·k)                   | O(n)            |
| periods_over | O(n·k)                   | O(n)            |
| Bộ nhớ phụ   | O(1)                     | O(n) cho prefix |

Ví dụ đề bài: `n = 300000`, `k = 100000` → cách cũ khoảng `2 × 10^10` phép cộng ở các truy vấn lặp lại, cách mới chỉ `300001` phép cộng một lần khi dựng, mỗi truy vấn sau là một phép trừ — chạy trong dưới 2 giây, đúng ràng buộc của bài.
