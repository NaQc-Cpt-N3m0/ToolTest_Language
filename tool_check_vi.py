import subprocess
import re
from collections import Counter
from datetime import datetime
import sys
import os

# ================= CONFIG =================
DUMP_DEVICE_PATH = "/sdcard/window_dump.xml"
SCREEN_DEVICE_PATH = "/sdcard/screen_dump.png"

LOCAL_DUMP_FILE = "window_dump.xml"
LOCAL_SCREEN_FILE = "screen_dump.png"
REPORT_FILE = "vi_not_translated_report.txt"

# Regex bắt ký tự tiếng Việt
VIETNAMESE_REGEX = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵ"
    r"èéẹẻẽêềếệểễ"
    r"ìíịỉĩ"
    r"òóọỏõôồốộổỗơờớợởỡ"
    r"ùúụủũưừứựửữ"
    r"ỳýỵỷỹ"
    r"đ]",
    re.IGNORECASE
)

# Regex lấy text UI
TEXT_REGEX = re.compile(r'text="([^"]+)"')


def run_cmd(cmd):
    result = subprocess.run(
        cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    if result.returncode != 0:
        print("❌ Command failed:", cmd)
        print(result.stderr)
        sys.exit(1)
    return result.stdout.strip()


def dump_ui():
    print("📱 Dumping UI hierarchy...")
    run_cmd(f"adb shell uiautomator dump {DUMP_DEVICE_PATH}")


def take_screenshot():
    print("📸 Taking screenshot...")
    run_cmd(f"adb shell screencap -p {SCREEN_DEVICE_PATH}")


def pull_files():
    print("⬇️ Pulling dump & screenshot...")
    run_cmd(f"adb pull {DUMP_DEVICE_PATH} {LOCAL_DUMP_FILE}")
    run_cmd(f"adb pull {SCREEN_DEVICE_PATH} {LOCAL_SCREEN_FILE}")


def check_vietnamese_text():
    print("🔍 Scanning Vietnamese text...")

    if not os.path.exists(LOCAL_DUMP_FILE):
        print("❌ Dump file not found")
        sys.exit(1)

    with open(LOCAL_DUMP_FILE, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    texts = TEXT_REGEX.findall(content)

    vi_texts = []
    for t in texts:
        t = t.strip()
        if t and VIETNAMESE_REGEX.search(t):
            vi_texts.append(t)

    return Counter(vi_texts)


def write_report(counter):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("VIETNAMESE TEXT NOT TRANSLATED REPORT\n")
        f.write("=" * 55 + "\n")
        f.write(f"Time: {now}\n")
        f.write("=" * 55 + "\n\n")

        f.write(f"Screenshot file: {LOCAL_SCREEN_FILE}\n")
        f.write(f"UI dump file: {LOCAL_DUMP_FILE}\n\n")

        if not counter:
            f.write("✅ No Vietnamese text found.\n")
        else:
            for text, count in counter.most_common():
                f.write(f"[{count}x] {text}\n")

            f.write("\n")
            f.write(f"Total Vietnamese entries: {len(counter)}\n")

    print(f"📄 Report saved to: {REPORT_FILE}")


def main():
    print("🚀 START UI LOCALIZATION CHECK\n")

    dump_ui()
    take_screenshot()
    pull_files()

    counter = check_vietnamese_text()
    write_report(counter)

    print("\n✅ DONE")
    if counter:
        print(f"⚠️ Found {len(counter)} Vietnamese UI texts (possible localization bugs)")
        print("🖼️ Screenshot captured for evidence")
    else:
        print("🎉 No Vietnamese text detected")


if __name__ == "__main__":
    main()
