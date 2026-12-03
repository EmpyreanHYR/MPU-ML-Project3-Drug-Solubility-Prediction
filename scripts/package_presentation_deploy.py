#!/usr/bin/env python3
"""Build the upload package and server steps for syncing the presentation.

The SOLAR Studio server (159.75.68.253:8502) serves the deck from a static
mount in hehaoyang/webapp/server.py::

    app.mount('/presentation', StaticFiles(directory=ROOT/'presentation', html=True))

so the cloud copy must be the whole ``presentation/`` directory (deck, CSS, JS,
notes, figures, video, PDF). This script assembles a tarball whose top-level
entry is ``presentation/`` so it can be extracted straight into the server's
repository root, and writes the Tencent Cloud console steps beside it.

Usage (from the repository root)::

    uv run --frozen python -X utf8 scripts/package_presentation_deploy.py
    uv run --frozen python -X utf8 scripts/package_presentation_deploy.py --output DIR
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import tarfile
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRESENTATION = ROOT / "presentation"

# Runtime files the deck needs; everything else in presentation/ is reading
# material, the local launcher or build tooling and is not uploaded.
RUNTIME_ENTRIES = (
    "index.html",
    "Drug-Solubility-Presentation-v2.pdf",
    "assets",
    "css",
    "js",
    "notes",
)

# Files that must exist in the package, because the deck loads them directly.
REQUIRED = (
    "presentation/index.html",
    "presentation/css/style.css",
    "presentation/css/polish.css",
    "presentation/Drug-Solubility-Presentation-v2.pdf",
    "presentation/js/presentation.js",
    "presentation/js/charts.js",
    "presentation/notes/presenter.html",
    "presentation/notes/speaker-notes.js",
    "presentation/assets/video/SOLAR_Studio_Demo_Bilingual.mp4",
    "presentation/assets/evidence/report-v2.pdf",
)

CLOUD_ROOT = "http://159.75.68.253:8502"
# The server's landing page; Studio sits behind ?app=studio on the same origin.
CLOUD_STUDIO = CLOUD_ROOT + "/?app=studio"
PUBLIC_REPO = "https://github.com/EmpyreanHYR/MPU-ML-Project3-Drug-Solubility-Prediction"
PAGES_ROOT = "https://yaoronghuang.top/MPU-ML-Project3-Drug-Solubility-Prediction"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def deck_checksum() -> dict[str, str]:
    """Checksums of the files a browser actually pulls, for post-upload checks."""
    result = {}
    files = [PRESENTATION / "index.html"]
    for entry in ("assets", "css", "js", "notes"):
        files.extend(sorted(p for p in (PRESENTATION / entry).rglob("*") if p.is_file()))
    for path in files:
        if "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        result[path.relative_to(ROOT).as_posix()] = sha256(path)
    return result


def build_package(output: Path) -> tuple[Path, dict]:
    missing = [p for p in RUNTIME_ENTRIES if not (PRESENTATION / p).exists()]
    if missing:
        raise SystemExit(f"presentation/ is missing runtime entries: {missing}")

    output.mkdir(parents=True, exist_ok=True)
    archive = output / "solar-presentation.tar.gz"

    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp) / "presentation"
        staging.mkdir()
        for entry in RUNTIME_ENTRIES:
            source = PRESENTATION / entry
            target = staging / entry
            if source.is_dir():
                shutil.copytree(
                    source, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
                )
            else:
                shutil.copy2(source, target)

        with tarfile.open(archive, "w:gz") as tar:
            tar.add(staging, arcname="presentation")

    if not archive.is_file():
        raise SystemExit("archive was not written")

    with tarfile.open(archive, "r:gz") as tar:
        members = tar.getmembers()
    names = {m.name for m in members}
    absent = [p for p in REQUIRED if p not in names]
    if absent:
        raise SystemExit(f"archive is missing required files: {absent}")

    checksums = deck_checksum()
    report = {
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "archive": str(archive),
        "archive_bytes": archive.stat().st_size,
        "archive_sha256": sha256(archive),
        "files_in_archive": sum(1 for m in members if m.isfile()),
        "deck_files": checksums,
    }
    return archive, report


def write_guide(output: Path, report: dict) -> Path:
    index_sha = report["deck_files"]["presentation/index.html"]
    guide = output / "部署说明.md"
    guide.write_text(
        f"""# 机器学习汇报页 · 云服务器同步说明

生成时间：{report["built_at"]}
压缩包：`solar-presentation.tar.gz`（{report["archive_bytes"] / 1_048_576:.1f} MB，SHA-256 `{report["archive_sha256"]}`）

端口根地址（选择页）：{CLOUD_ROOT}/
云端汇报页：{CLOUD_ROOT}/presentation/
云端 SOLAR Studio：{CLOUD_STUDIO}
GitHub Pages：{PAGES_ROOT}/presentation/

## 一、上传到云服务器

服务器上没有可用的免密 SSH 密钥，因此从腾讯云控制台操作：

1. 打开腾讯云 → 轻量应用服务器／CVM → 实例 `159.75.68.253` → **登录**（OrcaTerm／Workbench）。
2. 上传本压缩包：在终端里切换到上传目录，或用「文件管理」把 `solar-presentation.tar.gz` 拖到服务器的 `/tmp/`。
3. 备份现有汇报目录并解压覆盖。`solar-studio` 部署在 `/opt/mpu-demos`，
   仓库根目录下必须有 `presentation/`；服务端 `hehaoyang/webapp/server.py` 已包含：

   ```python
   if presentation_deployed():
       app.mount('/presentation',StaticFiles(directory=ROOT/'presentation',html=True),name='presentation')
   ```

   同一文件还实现了端口选择页（`/` 与 `/portal/` 显示 `static/portal.html`）和
   `/?app=studio`、`/studio/` 两个 Studio 入口，依赖 `hehaoyang/webapp/static/` 下的
   `portal.html` 与 `sw.js`。二者任一改动都需要 `systemctl restart solar-studio`。

   2026-12-03 已在 Ubuntu 之外的 OpenCloudOS 9.4 实例 `159.75.68.253` 上完成部署：
   `server.py` 由原始版本 + 选择页补丁合并而成（备份在
   `/opt/mpu-demos/backups/server-live-20261203-1724.py`），静态文件属主为 `mpu-demo`。
   Ubuntu 服务器若仍无 `presentation/` 目录，仍按下面步骤解压。

   解压命令（以 `/opt/mpu-demos` 为例，按服务器实际路径调整）：

   ```sh
   cd /opt/mpu-demos
   tar -czf /tmp/presentation-backup-$(date +%Y%m%d%H%M).tar.gz presentation
   tar -xzf /tmp/solar-presentation.tar.gz -C /opt/mpu-demos
   ```

   静态文件无需重启服务；只有服务端 `server.py` 有改动时才需要 `systemctl restart solar-studio`。
4. 打开任意浏览器访问 {CLOUD_ROOT}/presentation/ 确认页面更新。

### 只有控制台、没有终端时：直接在 GitHub 网页改服务端文件

上面选择页所需的 `server.py` 与 `static/` 改动已经推送到 `main`，也可以在网页上完成：

1. 打开 {PUBLIC_REPO}/tree/main/hehaoyang/webapp
2. 编辑 `server.py`：删除文件开头的 `from fastapi.staticfiles import StaticFiles` 行，
   并在 `STATIC =` 定义之后粘贴 `hehaoyang/webapp/server_static.py` 的全文。
3. 在 `hehaoyang/webapp/static/` 下新增两个文件 `portal.html` 与 `sw.js`（内容从同一目录复制）。
4. 回到腾讯云控制台终端执行 `systemctl restart solar-studio`，再访问 {CLOUD_ROOT}/ 检查选择页。

## 二、发布后的校验

- {CLOUD_ROOT}/presentation/ 返回 200，且 `presentation/index.html` SHA-256 为 `{index_sha}`
- {CLOUD_ROOT}/presentation/notes/presenter.html 返回 200（讲稿窗口依赖此文件）
- {CLOUD_ROOT}/presentation/assets/video/SOLAR_Studio_Demo_Bilingual.mp4 返回 200
- {CLOUD_ROOT} 选择页 200、{CLOUD_STUDIO} 返回 Studio、{CLOUD_ROOT}/api/health 返回 `status: ok`、`models: 14`

## 三、GitHub Pages 侧

Pages 首页（`website/index.html`）与 `/presentation/` 由 `.github/workflows/publish-presentation.yml`
在推送 `website/**` 或 `presentation/**` 到 `main` 后自动重新发布。
""",
        encoding="utf-8",
    )
    return guide


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="output directory (default: output/cloud_presentation_<YYYYMMDD>)",
    )
    args = parser.parse_args()
    output = args.output or ROOT / "output" / f"cloud_presentation_{time.strftime('%Y%m%d')}"

    archive, report = build_package(output)
    guide = write_guide(output, report)
    (output / "manifest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"archive:  {archive} ({report['archive_bytes'] / 1_048_576:.1f} MB)")
    print(f"sha256:   {report['archive_sha256']}")
    print(f"index:    {report['deck_files']['presentation/index.html']}")
    print(f"guide:    {guide}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
