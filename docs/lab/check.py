"""独立检查教材与源文件的对应关系。Python 3.11+，不执行交易代码。"""

import ast
import hashlib
import json
import re
import subprocess
import tomllib
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]
ROOT = DOCS.parent
BASE = json.loads((DOCS / "lab/baseline.json").read_text(encoding="utf-8"))
URL = "https://github.com/YYH-142/quant_yyh/blob/" + BASE["commit"] + "/"
FENCE = chr(96) * 3
BLOCK = re.compile(
    r"\*\*\[L(\d+)(?:–(\d+))?\]\(([^)]+)\)\*\*\n\n" + FENCE + r"\w+\n(.*?)\n" + FENCE + r"\n\n([^\n]+)",
    re.S,
)


def read(path):
    return path.read_text(encoding="utf-8")


def require(ok, item):
    if not ok:
        raise ValueError(f"需复核 {item}")


def check_files():
    hashes = BASE["sha256"]
    if (ROOT / ".git").exists():
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        source = {p for p in tracked if p and not p.startswith("docs/")}
        require(source == set(hashes), sorted(source ^ set(hashes)))
    else:
        print("未检测到 Git，仅核对基线清单内文件，不检测新增路径。")
    progress = read(DOCS / "progress.md")
    changed = []
    for path, digest in hashes.items():
        require(URL + path + ")" in progress, path)
        data = (ROOT / path).read_bytes()
        if not path.endswith(".png"):
            data = data.replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            changed.append(path)
    require(not changed, changed)
    print("基线", BASE["commit"], len(hashes), "个文件")


def check_pages():
    functions = read(DOCS / "functions.md")
    nfunc = nclass = count = total = sections = py_lines = 0
    for path in BASE["sha256"]:
        if not path.endswith((".py", ".toml", ".gitignore", "summary.json")):
            continue
        name = path.replace("/", "-").lstrip(".") + ".md"
        page = read(DOCS / "lines" / name)
        source = read(ROOT / path)
        lines = source.splitlines()
        seen = set()
        for a, b, target, code, note in BLOCK.findall(page):
            first, last = int(a), int(b or a)
            key = f"{path}#L{first}" + (f"-L{last}" if b else "")
            require(target == URL + key and 1 <= first <= last <= len(lines), key)
            ids = range(first, last + 1)
            expected = "\n".join(f"{i:>3}  {lines[i - 1]}".rstrip() for i in ids)
            require(code == expected and not seen.intersection(ids), key)
            require(re.search(r"[\u4e00-\u9fff]", note), key)
            seen.update(ids)
            sections += 1
        needed = {i for i, s in enumerate(lines, 1) if s.strip()}
        require(not needed - seen, (path, sorted(needed - seen)))
        total += len(needed)
        count += 1
        if not path.endswith(".py"):
            continue
        py_lines += len(needed)
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.ClassDef):
                nclass += 1
            elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                nfunc += 1
            else:
                continue
            require(f"lines/{name}#L{node.lineno})" in functions, (path, node.name))
            require(f'<a name="L{node.lineno}">' in page, (path, node.name))
    print(f"逐行页 {count}，讲解组 {sections}，非空行 {total}，其中 Python {py_lines}")
    print(f"命名函数及方法 {nfunc}，显式类 {nclass}")


def leaves(table, prefix=""):
    for key, value in table.items():
        if isinstance(value, dict):
            yield from leaves(value, prefix + key + ".")
        else:
            yield prefix + key


def check_parameters():
    keys = set()
    for name in ("config.toml", "quantlab/default.toml"):
        keys.update(leaves(tomllib.loads(read(ROOT / name))))
    dictionary = read(DOCS / "parameter_dictionary.md")
    rows = re.findall(r"^\| `([^`]+)` \|", dictionary, re.M)
    require(len(rows) == len(keys) and set(rows) == keys, keys ^ set(rows))
    print("研究配置键", len(keys))


def check_links():
    links = 0
    for path in DOCS.rglob("*.md"):
        body = re.sub(FENCE + ".*?" + FENCE, "", read(path), flags=re.S)
        for link in re.findall(r"\]\(([^)\s]+)\)", body):
            if link.startswith(("http:", "https:")):
                continue
            file, _, anchor = link.partition("#")
            target = (path.parent / file).resolve() if file else path
            require(target.is_relative_to(ROOT) and target.is_file(), (path, link))
            if anchor:
                require(f'<a name="{anchor}">' in read(target), (path, link))
            links += 1
    print("相对链接和内部定位", links)


if __name__ == "__main__":
    check_files()
    check_pages()
    check_parameters()
    check_links()
