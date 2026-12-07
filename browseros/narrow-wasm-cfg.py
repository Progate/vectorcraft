#!/usr/bin/env python3
"""cfg の `target_arch = "wasm32"` を、ブラウザーの wasm（`target_os = "unknown"`）だけを指す形に絞る。

craft-libs は wasm32 をすべてブラウザーとして扱い、wasm-bindgen・web-sys の経路を選ぶ。BrowserOS の
`wasm32-browseros-linux-musl` は Linux の syscall で動くので、ネイティブ（Linux）と同じ経路を通したい。
上流を取り込むたびに同じ変換をかけ直せるよう、手で直さずこのスクリプトで変える。

すでに `all(target_arch = "wasm32", target_os = "unknown")` や
`all(target_arch = "wasm32", not(target_os = "unknown"))` の形で OS まで見ているものは変えない。

使い方: python3 browseros/narrow-wasm-cfg.py [ルート]  （既定はカレントディレクトリ）
"""
import pathlib
import re
import sys

ARCH = r'target_arch\s*=\s*"wasm32"'
WEB = 'all(target_arch = "wasm32", target_os = "unknown")'
# OS まで見ている既存の形。中の `target_arch = "wasm32"` を変えないよう先に退避する
KEEP = re.compile(r'all\(\s*' + ARCH + r'\s*,\s*(?:not\(\s*)?target_os\s*=\s*"[^"]*"\s*\)?\s*\)')
BARE = re.compile(ARCH)
SKIP_DIRS = {'.git', 'target', 'browseros'}


def narrow(text: str) -> str:
    kept: list[str] = []

    def stash(m: re.Match) -> str:
        kept.append(m.group(0))
        return f'\0{len(kept) - 1}\0'

    text = KEEP.sub(stash, text)
    text = BARE.sub(WEB, text)
    return re.sub(r'\0(\d+)\0', lambda m: kept[int(m.group(1))], text)


def main() -> None:
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    changed = 0
    for path in root.rglob('*'):
        if not path.is_file() or path.suffix not in {'.rs', '.toml'}:
            continue
        if SKIP_DIRS & set(path.relative_to(root).parts):
            continue
        before = path.read_text(encoding='utf-8')
        after = narrow(before)
        if after != before:
            path.write_text(after, encoding='utf-8')
            changed += 1
    print(f'narrowed {changed} files')


if __name__ == '__main__':
    main()
