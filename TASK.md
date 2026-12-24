# A3 Studio – quy trình dựng & đăng reel hằng ngày (chạy trên cloud)

Repo: https://github.com/trandungxd-tech/a3studio-reels (công khai, nhánh `main`).

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `engine/a3lib.py` | Bộ dựng chung: nền giấy, chữ, mũi tên, mặt trời, nhà mặt cắt, chip giải pháp, `make_outro`, `run()` (stills / video + nhạc nền tự tạo) |
| `reels/r01.py` | Reel 01 – **mẫu chuẩn về phong cách** (đã được chủ trang duyệt). Mọi reel mới viết theo file này |
| `reels/rNN.py` | Mỗi reel một file, NN = số thứ tự 2 chữ số |
| `plan.json` | Bản sao lịch 28 reels (dự phòng) |
| `output/` | `YYYY-MM-DD_reelNN_<slug-khong-dau>.mp4` + `.txt` (caption + hashtag) |

Nguồn lịch chính: Sheet "Lịch 28 reels A3 Studio" – https://claude.ai/artifact/5oBRhEj6M7MWFPDRdhbWBG (sheet `Lịch reels`, cột: # | Ngày đăng | Thứ | Nhóm | Tiêu đề | Hook | Ý chính | Caption | Hashtag | Trạng thái). Đọc/sửa bằng công cụ Claude Docs (guide `topic.sheets` trước). Không đọc được thì dùng `plan.json`.

Trang Facebook: A3 Studio, Windsor.ai connector `facebook_organic`, account id `100848384986741`.
Kênh YouTube: Windsor.ai connector `youtube`, account id `258196` (gói Windsor miễn phí: tối đa 1 video YouTube/ngày, reset 0h giờ Thái Bình Dương = 15h giờ VN).

## Phong cách (đã chốt)

- Kiểu Vox: nền giấy be, chữ Inter Display Black + Lora, highlight vàng, đỏ = nóng/lỗi, xanh dương = gió/mát, xanh lá = giải pháp.
- Dọc 1080×1920, 30 fps, **khoảng 20 giây (18–22 s)**.
- Bố cục: Hook ~3 s → 3 ý × ~5 s (chip "1/3", "2/3", "3/3" hoặc "LỖI n/3"; tiêu đề; dòng phụ; hình động riêng cho chủ đề; chip xanh giải pháp/ghi nhớ) → Kết ~2.5 s (`make_outro` với câu hỏi tương tác hợp chủ đề).
- Nội dung chỉ lấy từ Hook + Ý chính của lịch. Không thêm con số ngoài lịch. Số liệu kích thước là khoảng tham khảo; không chép hình vẽ hay trang sách Neufert.
- Chữ quan trọng nằm trong vùng y 200–1500 px (phía dưới bị giao diện Reels che).
- **Giọng đọc tiếng Việt (bắt buộc từ reel 11)**: mỗi reel có danh sách `VO` và gọi `run(SCENES, POPS, vo=VO)` (mẫu: cuối `reels/r10.py`). Đọc Hook (~0,2 s), mỗi ý bắt đầu "Một./Hai./Ba." ngay sau chuyển cảnh (~0,4 s sau đầu cảnh), cảnh kết đọc "Inbox A ba Studio để được tư vấn." Lời đọc chỉ lấy từ Hook + Ý chính, viết theo cách đọc: số bằng chữ ("khoảng sáu mươi xăng-ti-mét", "một đến hai phần trăm"), bỏ ký hiệu ~ – % × ≥. Mỗi câu kèm độ dài tối đa (cảnh 5 s → ≤4,4 s); engine tự tăng tốc độ đọc và tự hạ nhạc nền khi có giọng. Nếu terminal in `! VO dài hơn …` thì rút gọn câu đó. Nghe thử nhanh: `python3 reels/rNN.py voice /tmp/x.wav`. Giọng: ưu tiên giọng tự nhiên Microsoft `vi-VN-HoaiMyNeural` (edge-tts, cần mạng tới speech.platform.bing.com); không kết nối được thì engine tự chuyển sang espeak-ng offline và in `! Không dùng được giọng tự nhiên` — khi đó vẫn dựng và đăng bình thường, nhưng báo chủ trang trong tin nhắn cuối là reel dùng giọng máy.

## Việc của mỗi lần chạy

1. Ngày hôm nay theo giờ Asia/Saigon → reel có `Ngày đăng` = hôm nay. Không có (hết lịch) → báo "Đã hết lịch 28 reels" và dừng.
2. `pip install --break-system-packages cairocffi espeakng-loader edge-tts` nếu thiếu.
3. Nếu `output/` đã có `YYYY-MM-DD_reelNN_*.mp4` thì không dựng lại (sang bước 6).
4. Viết `reels/rNN.py` theo mẫu `r01.py`. Kiểm tra bằng `python3 reels/rNN.py stills t1 t2 ...` (xem ảnh, sửa chữ tràn/chồng), rồi `python3 reels/rNN.py video output/YYYY-MM-DD_reelNN_<slug>.mp4`. Thời lượng phải 18–22 s.
5. Tạo `.txt` cùng tên: Caption + dòng trống + Hashtag. Commit `reels/rNN.py`, `.mp4`, `.txt` lên `main` và push.
6. Kiểm tra link `https://raw.githubusercontent.com/trandungxd-tech/a3studio-reels/main/output/<tên file>.mp4` trả về video (HTTP 200).
7. Đăng: `facebook_organic_create_reel` (account `100848384986741`, video_url = link raw ở trên, description = caption + "\n\n" + hashtag). Chỉ đăng reel của đúng ngày hôm nay, mỗi ngày tối đa 1 lần: trước khi đăng, kiểm tra cột Trạng thái hoặc lịch sử hành động (get_action_history) để chắc chưa đăng hôm nay.
8. Đăng thành công → Trạng thái = "Đã đăng". Đăng lỗi → Trạng thái = "Video xong – chờ đăng" và báo chủ trang kèm link video + caption để tự đăng.
8b. **YouTube Shorts** (sau Facebook, độc lập với kết quả Facebook): `youtube_upload_video` (account `258196`, video_url = link raw, title = Tiêu đề + " #Shorts", description = caption + "\n\n" + hashtag, tags = các hashtag bỏ dấu #, made_for_kids = false, privacy_status = "public"). Trước khi đăng, xem `get_action_history` (connector `youtube`) để không đăng trùng video_url. Đăng xong reel hôm nay mà còn lượt trong ngày thì đăng bù reel cũ chưa có trên YouTube, cũ nhất trước (reel 01 đã đăng 24/12/2026). Hết lượt (lỗi "daily YouTube upload limit") thì dừng, không thử lại.
9. Báo ngắn cho chủ trang (SendUserMessage): reel nào, Facebook đã đăng hay chưa, YouTube đã đăng hay chưa (kèm link youtube.com), link video.
