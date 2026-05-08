#!/usr/bin/env python3
"""
下载 SenseVoice Small 模型到本地（含 SHA256 校验）
用法: python3 download_model.py [目标目录]
"""
import os
import sys
import hashlib
import urllib.request
import pathlib

DEST = os.environ.get(
    "SENSE_VOICE_MODEL_DIR",
    os.path.join(os.path.expanduser("~"), ".local", "share", "sense-voice-model")
)
if len(sys.argv) > 1:
    DEST = sys.argv[1]

DEST = pathlib.Path(DEST)
DEST.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://modelscope.cn/api/v1/models/xiaowangge/sherpa-onnx-sense-voice-small/resolve/master"

# SHA256 校验和（与 ModelScope X-Linked-Etag 一致）
# 更新模型版本时需同步更新此处的校验和
FILES = [
    ("tokens.txt", "f449eb28dc567533d7fa59be34e2abca8784f771850c78a47fb731a31429a1dc"),
    ("model.onnx",  "bfe1fd99e49d4fdbd96bec62aa6c3221757a7f10d06e008ba65b745271329176"),
]


def sha256(path):
    """计算文件的 SHA256 哈希"""
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            chunk = f.read(8192)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def verify_checksum(path, expected):
    """验证文件 SHA256，不匹配则抛出异常并删除文件"""
    actual = sha256(path)
    if actual != expected:
        os.remove(path)
        raise RuntimeError(
            f"SHA256 校验失败: {path.name}\n"
            f"  期望: {expected}\n"
            f"  实际: {actual}\n"
            f"  文件已删除，请重试或联系维护者"
        )
    return True


def download(url, path):
    """下载文件并验证 SHA256"""
    print(f"⬇️  {path.name} ...")
    try:
        with urllib.request.urlopen(url, timeout=600) as resp:
            data = resp.read()
        path.write_bytes(data)
        size = len(data) / 1024**2
        print(f"  ✅ {path.name} done ({size:.1f}MB)")
    except Exception as e:
        print(f"  ❌ 下载失败: {e}")
        raise


# 检测已有文件，校验通过则跳过
for fname, expected_hash in list(FILES):
    p = DEST / fname
    if p.exists():
        try:
            verify_checksum(p, expected_hash)
            size = p.stat().st_size / 1024**2
            print(f"⏭️  {fname} 已存在且校验通过 ({size:.0f}MB)，跳过")
            FILES.remove((fname, expected_hash))
        except RuntimeError as e:
            print(f"⚠️  {fname} 校验失败，将重新下载")
            print(f"   {e}")

if not FILES:
    print("🎉 所有文件已就绪，无需下载")
    sys.exit(0)

print(f"📦 下载到: {DEST}")
print(f"   （可通过环境变量 SENSE_VOICE_MODEL_DIR 自定义路径）")
print()

for fname, expected_hash in FILES:
    url = f"{BASE_URL}/{fname}"
    download(url, DEST / fname)
    verify_checksum(DEST / fname, expected_hash)
    print(f"  🔒 SHA256 校验通过")

SIZE = sum(p.stat().st_size for p in DEST.iterdir()) / 1024**2
print()
print(f"🎉 下载完成！总计: {SIZE:.0f}MB")
print()
print("📝 下一步：配置环境变量")
print(f'   export SENSE_VOICE_MODEL_DIR="{DEST}"')
print("   然后运行: python3 scripts/check_env.py")
