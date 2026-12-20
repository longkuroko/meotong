"""Tạo một cảnh video bằng Gemini Omni Flash, giữ nhân vật nhất quán bằng ảnh tham chiếu.

Cách dùng:
  python scripts/gen_video.py --prompt "The orange cat in <IMAGE_REF_0> ..." \
      --ref nhan-vat/meo-cam/ref1-chinh-dien.jpg --out video/2026-12-15/canh1.mp4

Cần biến môi trường GEMINI_API_KEY (lấy ở Google AI Studio).
"""
import argparse
import os
import time

from google import genai

MODEL = "gemini-omni-1.1-flash"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prompt", required=True, help="Dùng <IMAGE_REF_0>, <IMAGE_REF_1>... để chỉ ảnh tham chiếu")
    p.add_argument("--ref", action="append", default=[], help="Ảnh tham chiếu nhân vật, lặp lại để thêm ảnh")
    p.add_argument("--out", required=True)
    p.add_argument("--resolution", default="1080p", choices=["360p", "720p", "1080p", "4k"])
    args = p.parse_args()

    client = genai.Client()  # đọc GEMINI_API_KEY

    inputs = []
    for path in args.ref:
        f = client.files.upload(file=path)
        inputs.append({"type": "image", "uri": f.uri})
    inputs.append({"type": "text", "text": args.prompt})

    interaction = client.interactions.create(
        model=MODEL,
        input=inputs,
        response_format={
            "type": "video",
            "aspect_ratio": "9:16",
            "resolution": args.resolution,
            "delivery": "uri",
        },
    )

    uri = interaction.output_video.uri
    name = "files/" + uri.split("/")[-1]
    while True:
        state = client.files.get(name=name).state.name
        if state == "ACTIVE":
            break
        if state == "FAILED":
            raise SystemExit("Gemini báo tạo video thất bại.")
        time.sleep(5)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    client.files.download(file=uri, destination=args.out)
    print(f"Đã lưu {args.out}")


if __name__ == "__main__":
    main()
