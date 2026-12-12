import os
import re

folder_path = "."
extensions = (".html", ".htm", ".js", ".json", ".xml")

# قائمة الاستبدالات: (النص القديم, النص الجديد)
replacements = [
    ("Nfissi2@gmail.com", "Mohamedelyaagoubi2013@gmail.com"),
    ("Abdesslam NFISSI ## Lycée bnou alyassamine ## Taza", "MOHAMED ELYAGAGOUBI## Lycée bnou alyassamine ## Taza"),
    # احتياطاً في حال وجود مسافة قبل علامة ## في النص القديم:
    ("Abdesslam NFISSI", "MOHAMED ELYAGAGOUBI"),
]

modified_files = 0

for root, _, files in os.walk(folder_path):
    for file in files:
        if file.lower().endswith(extensions):
            file_path = os.path.join(root, file)
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            new_content = content
            for old_text, new_text in replacements:
                # تجاهل حالة الأحرف في البريد الإلكتروني فقط
                if "@" in old_text:
                    new_content = re.sub(re.escape(old_text), new_text, new_content, flags=re.IGNORECASE)
                else:
                    new_content = new_content.replace(old_text, new_text)

            if new_content != content:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
                modified_files += 1
                print(f"تم التحديث: {file_path}")

print(f"\nاكتملت العملية! تم تحديث {modified_files} ملف/ملفات.")