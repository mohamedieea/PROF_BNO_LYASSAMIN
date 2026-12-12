import os
import subprocess
import shutil

# إضافة مسار Node.js
node_path = r"C:\Program Files\nodejs"
if os.path.exists(node_path) and node_path not in os.environ["PATH"]:
    os.environ["PATH"] = node_path + os.pathsep + os.environ["PATH"]

npx_cmd = os.path.join(node_path, "npx.cmd") if os.path.exists(os.path.join(node_path, "npx.cmd")) else "npx"

root_dir = os.getcwd()
www_dir = os.path.join(root_dir, 'www')
workflow_dir = os.path.join(root_dir, '.github', 'workflows')
workflow_file = os.path.join(workflow_dir, 'build-apk.yml')

# 1. نسخ ملفات الموقع إلى مجلد www
os.makedirs(www_dir, exist_ok=True)
ignore_list = {'www', 'android', 'node_modules', '.git', '.github', 'BUILD.py', 'package.json', 'package-lock.json', 'capacitor.config.json'}

for item in os.listdir(root_dir):
    if item in ignore_list or item.endswith('.apk'):
        continue
    src = os.path.join(root_dir, item)
    dst = os.path.join(www_dir, item)
    if os.path.isdir(src):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)

def run_command(command, cwd=None):
    print(f"جاري تنفيذ: {command}")
    result = subprocess.run(command, shell=True, cwd=cwd, text=True, capture_output=True)
    if result.returncode != 0:
        print("تفاصيل الخطأ:\n", result.stderr or result.stdout)
        raise RuntimeError(f"فشل الأمر: {command}")
    print(result.stdout)

# 2. مزامنة المشروع مع أندرويد
run_command(f'"{npx_cmd}" cap sync', cwd=root_dir)

# 3. إنشاء ملف GitHub Actions لبناء APK في السحاب
os.makedirs(workflow_dir, exist_ok=True)
yaml_content = """name: Build Android APK

on:
  push:
    branches: [ main, master ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '24'

      - name: Setup Java JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Install dependencies and sync
        run: |
          npm install
          npx cap sync android

      - name: Make gradlew executable
        run: chmod +x android/gradlew

      - name: Build Debug APK
        working-directory: android
        run: ./gradlew assembleDebug

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: app-debug
          path: android/app/build/outputs/apk/debug/app-debug.apk
"""

with open(workflow_file, 'w', encoding='utf-8') as f:
    f.write(yaml_content)
print("تم إنشاء ملف البناء السحابي بنجاح:", workflow_file)

# 4. رفع التعديلات إلى GitHub لبدء البناء تلقائياً
run_command("git add .", cwd=root_dir)
subprocess.run('git commit -m "تحديث وبناء تطبيق APK تلقائياً"', shell=True, cwd=root_dir)
run_command("git push", cwd=root_dir)
print("تم الرفع إلى GitHub! افتح تبويب Actions في مستودعك لتحميل ملف APK.")