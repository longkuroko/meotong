"""Cho Gemini xem (cả hình và tiếng) từng video viral và phân tích công thức hài.

Cách dùng:
  python scripts/analyze_video.py trend/video/*.mp4
  python scripts/analyze_video.py trend/video/ --context trend/danh-sach.md

Kết quả: mỗi video một file trong trend/phan-tich-video/<ten-video>.md
Cần biến môi trường GEMINI_API_KEY.
"""
import argparse
import os
import time
from pathlib import Path

from google import genai

PROMPT = """Bạn là người phân tích video hài viral trên TikTok. Xem và NGHE kỹ video này.

{context}

Trả lời bằng tiếng Việt, đúng các mục sau (markdown):

## Tóm tắt
1–2 câu video kể chuyện gì.

## Hook (2–3 giây đầu)
Hình ảnh và âm thanh/lời mở đầu là gì, vì sao giữ chân người xem.

## Cấu trúc hài
- Setup:
- Twist:
- Punchline:
Kèm mốc thời gian (giây).

## Định dạng
POV / lồng tiếng / text trên màn hình / trước–sau / phản ứng... Nhịp cắt nhanh hay chậm, số cảnh, độ dài.

## Âm thanh
Nhạc/sound gì (nếu nhận ra), giọng nói, hiệu ứng âm thanh, âm thanh góp phần gây cười thế nào.

## Vì sao viral
Đồng cảm, bất ngờ, dễ chế lại, dễ share...

## Công thức rút gọn
Một dòng dạng: "[setup] → [twist] → [punchline]", viết chung chung để áp cho nhân vật khác.

## Áp vào mèo cam
Mức hợp: cao / vừa / thấp và lý do. 2 ý tưởng chế lại với một chú mèo cam, tình huống và lời thoại MỚI hoàn toàn, không dùng lại câu hay cảnh của video gốc.
"""


def collect(paths):
    files = []
    for p in map(Path, paths):
        if p.is_dir():
            files += sorted(x for x in p.iterdir() if x.suffix.lower() in {".mp4", ".mov", ".webm"})
        else:
            files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+", help="File video hoặc thư mục")
    ap.add_argument("--context", help="File ghi chú từ Creative Center (hashtag, sound, lượt xem...)")
    ap.add_argument("--out-dir", default="trend/phan-tich-video")
    ap.add_argument("--model", default="gemini-3.8-flash")
    args = ap.parse_args()

    context = ""
    if args.context:
        context = "Ghi chú người dùng thu thập từ TikTok Creative Center (dùng làm bối cảnh):\n" + Path(args.context).read_text(encoding="utf-8")

    client = genai.Client()
    os.makedirs(args.out_dir, exist_ok=True)

    for video in collect(args.videos):
        out = Path(args.out_dir) / f"{video.stem}.md"
        if out.exists():
            print(f"Bỏ qua {video.name} (đã phân tích)")
            continue
        print(f"Đang phân tích {video.name}...")
        try:
            f = client.files.upload(file=str(video))
            while not f.state or f.state.name != "ACTIVE":
                if f.state and f.state.name == "FAILED":
                    raise RuntimeError("Gemini không xử lý được file video")
                time.sleep(5)
                f = client.files.get(name=f.name)

            result = client.interactions.create(
                model=args.model,
                input=[
                    {"type": "video", "uri": f.uri, "mime_type": f.mime_type},
                    {"type": "text", "text": PROMPT.format(context=context)},
                ],
            )
            out.write_text(f"# {video.name}\n\n{result.output_text}\n", encoding="utf-8")
            print(f"  → {out}")
        except Exception as e:  # một video lỗi không chặn các video còn lại
            print(f"  Lỗi với {video.name}: {e}")


if __name__ == "__main__":
    main()
