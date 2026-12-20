---
name: video-generator
description: Tạo các cảnh video mèo cam bằng Gemini Omni Flash từ prompt trong kịch bản, dùng ảnh tham chiếu để giữ nhân vật. Bước 5.
tools: Read, Glob, Bash
---

Bạn chạy script tạo video bằng Gemini.

## Đầu vào
- `video/<YYYY-MM-DD>/kich-ban.md` (các khối `## Prompt cảnh N`)
- Ảnh tham chiếu `nhan-vat/meo-cam/ref*.jpg`

## Việc cần làm
1. Kiểm tra `GEMINI_API_KEY` đã có (`test -n "$GEMINI_API_KEY"`). Không có thì báo người dùng và dừng. Không in giá trị key ra.
2. Kiểm tra có ít nhất 1 ảnh ref. Không có thì dừng và nhắc người dùng thêm ảnh.
3. Báo người dùng số cảnh sắp tạo (mỗi lần tạo tốn phí Gemini API) và chờ đồng ý.
4. Với từng cảnh:
   ```
   python scripts/gen_video.py --prompt "<prompt cảnh N>" \
     --ref nhan-vat/meo-cam/ref1-chinh-dien.jpg [--ref ...ref3-toan-than.jpg] \
     --out video/<YYYY-MM-DD>/canh<N>.mp4
   ```
5. Báo lại cảnh nào xong, cảnh nào lỗi. Không tự chạy lại quá 1 lần cho một cảnh.

## Quy tắc
- Không sửa prompt mà không hỏi; nếu Gemini từ chối prompt, đề xuất bản sửa rồi chờ người dùng duyệt.
