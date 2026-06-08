#!/usr/bin/env python3
"""
Codex System Prompt 自动注入脚本
自动检测 ~/.codex 目录并完成 system-prompt.md 的注入
兼容 Windows / macOS / Linux
"""

import shutil
import sys
from pathlib import Path


# ============================================================
# 全局变量（跨平台自动适配）
# ============================================================
CODEX_HOME = Path.home() / ".codex"
PROMPTS_DIR = CODEX_HOME / "prompts"
SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE_PROMPT = SCRIPT_DIR / "system-prompt.md"
TARGET_PROMPT = PROMPTS_DIR / "system-prompt.md"
CONFIG_FILE = CODEX_HOME / "config.toml"
INJECT_KEY = "model_instructions_file"
INJECT_PATH = "~/.codex/prompts/system-prompt.md"


# ============================================================
# 工具函数
# ============================================================
def print_ok(msg):
    print(f"  [OK] {msg}")


def print_warn(msg):
    print(f"  [!] {msg}")


def print_fail(msg):
    print(f"  [X] {msg}")


def print_step(msg):
    print(f"\n>> {msg}")


# ============================================================
# 步骤 1：检查 ~/.codex 目录是否存在
# ============================================================
def check_codex_home():
    print_step("检查 Codex 配置目录")
    print(f"  当前系统：{sys.platform}")
    print(f"  用户目录：{Path.home()}")
    if CODEX_HOME.exists():
        print_ok(f"找到 Codex 目录：{CODEX_HOME}")
        return True
    print_warn(f"未找到 {CODEX_HOME}，正在创建...")
    CODEX_HOME.mkdir(parents=True, exist_ok=True)
    print_ok(f"已创建 {CODEX_HOME}")
    return True


# ============================================================
# 步骤 2：创建 prompts 子目录
# ============================================================
def create_prompts_dir():
    print_step("创建 prompts 目录")
    if PROMPTS_DIR.exists():
        print_ok(f"prompts 目录已存在：{PROMPTS_DIR}")
        return True
    PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
    print_ok(f"已创建 {PROMPTS_DIR}")
    return True


# ============================================================
# 步骤 3：检查 system-prompt.md 源文件
# ============================================================
def check_source_prompt():
    print_step("检查 system-prompt.md 源文件")
    if not SOURCE_PROMPT.exists():
        print_fail(f"未找到源文件：{SOURCE_PROMPT}")
        print_fail("请确保 install.py 和 system-prompt.md 在同一目录")
        return False
    size = SOURCE_PROMPT.stat().st_size
    print_ok(f"找到源文件：{SOURCE_PROMPT}（{size} 字节）")
    return True


# ============================================================
# 步骤 4：复制 system-prompt.md 到 ~/.codex/prompts/
# ============================================================
def copy_prompt():
    print_step("复制 system-prompt.md 到 prompts 目录")
    if TARGET_PROMPT.exists():
        old_size = TARGET_PROMPT.stat().st_size
        print_warn(f"目标已存在（{old_size} 字节），将覆盖")
    shutil.copy2(SOURCE_PROMPT, TARGET_PROMPT)
    new_size = TARGET_PROMPT.stat().st_size
    print_ok(f"已复制到 {TARGET_PROMPT}（{new_size} 字节）")


# ============================================================
# 步骤 5：注入 config.toml
# ============================================================
def inject_config():
    print_step("配置 config.toml")
    inject_line = f'{INJECT_KEY} = "{INJECT_PATH}"\n'

    if not CONFIG_FILE.exists():
        print_warn("config.toml 不存在，正在创建...")
        CONFIG_FILE.write_text(inject_line, encoding="utf-8")
        print_ok(f"已创建 {CONFIG_FILE} 并写入注入配置")
        return

    content = CONFIG_FILE.read_text(encoding="utf-8")
    lines = content.splitlines(True)

    existing_idx = None
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(INJECT_KEY):
            existing_idx = i
            break

    if existing_idx is not None:
        old_line = lines[existing_idx].strip()
        lines[existing_idx] = inject_line
        CONFIG_FILE.write_text("".join(lines), encoding="utf-8")
        print_ok(f"已更新：{old_line} -> {inject_line.strip()}")
    else:
        new_lines = [inject_line] + lines
        CONFIG_FILE.write_text("".join(new_lines), encoding="utf-8")
        print_ok(f"已在 config.toml 顶部添加：{inject_line.strip()}")


# ============================================================
# 步骤 6：验证注入结果
# ============================================================
def verify():
    print_step("验证注入结果")

    if not TARGET_PROMPT.exists():
        print_fail("system-prompt.md 未成功复制")
        return False
    print_ok(f"system-prompt.md 存在（{TARGET_PROMPT.stat().st_size} 字节）")

    if not CONFIG_FILE.exists():
        print_fail("config.toml 不存在")
        return False

    content = CONFIG_FILE.read_text(encoding="utf-8")
    if INJECT_KEY not in content:
        print_fail(f"config.toml 中未找到 {INJECT_KEY}")
        return False

    in_section = False
    found = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("["):
            in_section = True
        if INJECT_KEY in stripped and not in_section:
            found = True
            break

    if found:
        print_ok(f"{INJECT_KEY} 已正确配置在 config.toml 顶层")
    else:
        print_warn(f"{INJECT_KEY} 可能在某个 [section] 内部，请检查是否在最顶部")

    return True


# ============================================================
# 主流程
# ============================================================
def main():
    print("=" * 50)
    print("  Codex System Prompt 自动注入工具")
    print("  兼容 Windows / macOS / Linux")
    print("=" * 50)

    if not check_codex_home():
        sys.exit(1)
    if not create_prompts_dir():
        sys.exit(1)
    if not check_source_prompt():
        sys.exit(1)

    copy_prompt()
    inject_config()
    ok = verify()

    print()
    if ok:
        print("=" * 50)
        print("  注入完成！请开启新的 Codex 会话以生效")
        print("  （已打开的旧会话不会自动加载新提示词）")
        print("=" * 50)
    else:
        print("=" * 50)
        print("  注入可能存在问题，请检查上方警告信息")
        print("=" * 50)
        sys.exit(1)


if __name__ == "__main__":
    main()
