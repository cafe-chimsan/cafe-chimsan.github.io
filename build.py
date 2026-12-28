#!/usr/bin/env python3
"""카페침산 카드 만들기

  python3 build.py            src/card.html + src/images/ → index.html
  python3 build.py --check    index.html이 원본과 같은지 확인만 합니다 (파일을 바꾸지 않음)
  python3 build.py --import   거꾸로 index.html의 내용을 src/card.html에 가져옵니다
                              (누군가 index.html을 직접 고쳤을 때 사용)

파이썬 3만 있으면 되고, 따로 설치할 것은 없습니다.
"""
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src" / "card.html"
IMAGES = ROOT / "src" / "images"
OUTPUT = ROOT / "index.html"


def image_data(name):
    path = IMAGES / name
    if not path.is_file():
        sys.exit(f"사진을 찾을 수 없습니다: src/images/{name}")
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build():
    """원본의 {{사진:파일이름}} 자리에 실제 사진을 넣은 카드 내용을 돌려줍니다."""
    html = SOURCE.read_bytes().decode("utf-8").replace("\r\n", "\n")
    return re.sub(r"\{\{사진:([\w.-]+)\}\}", lambda m: image_data(m[1]), html).encode("utf-8")


def import_from_output():
    """index.html에서 사진을 다시 {{사진:파일이름}}으로 바꿔 원본에 저장합니다."""
    html = OUTPUT.read_bytes().decode("utf-8").replace("\r\n", "\n")
    for path in sorted(IMAGES.glob("*.jpg")):
        html = html.replace(image_data(path.name), "{{사진:%s}}" % path.name)
    if re.search(r"data:image/[\w+.-]+;base64,[A-Za-z0-9+/=]{100}", html):
        sys.exit("index.html에 src/images/에 없는 사진이 있습니다. 그 사진을 먼저 src/images/에 넣어 주세요.")
    SOURCE.write_bytes(html.encode("utf-8"))
    print("index.html의 내용을 src/card.html에 가져왔습니다.")


def main():
    option = sys.argv[1:]
    if option == ["--import"]:
        import_from_output()
    elif option == ["--check"]:
        if not OUTPUT.is_file() or OUTPUT.read_bytes().replace(b"\r\n", b"\n") != build():
            sys.exit("index.html이 원본과 다릅니다. README의 '원본과 index.html이 다를 때'를 보세요.")
        print("index.html이 원본과 같습니다.")
    elif not option:
        OUTPUT.write_bytes(build())
        print(f"index.html을 만들었습니다. ({OUTPUT.stat().st_size // 1024}KB)")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
