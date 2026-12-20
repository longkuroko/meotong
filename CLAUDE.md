# Kênh TikTok mèo cam (AI)

Quy trình 7 bước, mỗi bước một subagent trong `.claude/agents/`. Đầu ra bước trước là đầu vào bước sau.

1. `trend-research` → `trend/<ngay>-phan-tich.md` (tự mở Creative Center và từng video TikTok trong Chrome, cần chạy `claude --chrome`)
2. `content-pillar` → `trend/tru-noi-dung.md`
3. `content-calendar` → `trend/lich-*.md`
4. `script-writer` → `video/<ngay>/kich-ban.md` (kèm prompt Gemini từng cảnh)
5. `video-generator` → `video/<ngay>/canh*.mp4` (gọi `scripts/gen_video.py`)
6. `video-editor` → `video/<ngay>/final.mp4`
7. `tiktok-publisher` → `video/<ngay>/dang-bai.md`, người dùng tự đăng

## Quy tắc chung
- Luôn đọc `nhan-vat/meo-cam/nhan-vat.md` trước. Ngoại hình mèo phải mô tả y hệt ở mọi prompt.
- Chế theo công thức trend, không dùng lại clip, lời thoại hay cảnh của người khác.
- Bước 5 tốn phí Gemini: luôn hỏi trước khi tạo.
- Khi người dùng nói "làm video ngày X", chạy bước 4→7, dừng sau bước 4 và bước 5 để duyệt.

## Cài đặt
- `pip install google-genai`
- `ffmpeg` (macOS: `brew install ffmpeg`; Windows: `winget install ffmpeg`)
- Biến môi trường `GEMINI_API_KEY` (Google AI Studio)
- Extension Claude in Chrome, chạy Claude Code bằng `claude --chrome` (hoặc `/chrome` → "Enabled by default")
