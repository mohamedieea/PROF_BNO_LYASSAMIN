import os
import re
from urllib.parse import urlsplit, urlunsplit, unquote

WWW_DIR = "www"
INDEX_FILE = "index.html"

# كيقلب على سميات الروابط فـ href و src
ATTR_PATTERN = re.compile(r'((?:href|src)\s*=\s*["\'])([^"\']+)(["\'])', re.IGNORECASE)

def is_external_or_anchor(url: str) -> bool:
    url_lower = url.strip().lower()
    return (
        not url_lower
        or url_lower.startswith("#")
        or url_lower.startswith("//")
        or bool(urlsplit(url).scheme)  # http, https, mailto, tel, javascript, data...
    )

def rebuild_url(parsed, new_path: str) -> str:
    return urlunsplit(("", "", new_path, parsed.query, parsed.fragment))

def fix_root_index():
    if not os.path.isfile(INDEX_FILE):
        print(f"⚠️ ما لقيتش الملف: {INDEX_FILE}")
        return

    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    changes = 0

    def replacer(match):
        nonlocal changes
        prefix, url, suffix = match.groups()
        if is_external_or_anchor(url):
            return match.group(0)

        parsed = urlsplit(url)
        clean_path = parsed.path.lstrip("./")

        # تجاهل إذا كان ديجا كيبدا بـ www/ أو كيشير لـ index.html نفسه
        if (
            not clean_path
            or clean_path == INDEX_FILE
            or clean_path.startswith(f"{WWW_DIR}/")
        ):
            return match.group(0)

        # تأكد واش الملف موجود داخل www قبل التعديل
        target_in_www = os.path.join(WWW_DIR, unquote(clean_path))
        if os.path.exists(target_in_www):
            new_url = rebuild_url(parsed, f"{WWW_DIR}/{clean_path}")
            changes += 1
            return f"{prefix}{new_url}{suffix}"

        return match.group(0)

    new_content = ATTR_PATTERN.sub(replacer, content)
    if changes > 0:
        with open(INDEX_FILE, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"✅ {INDEX_FILE}: تّصلحو {changes} رابط.")
    else:
        print(f"ℹ️ {INDEX_FILE}: ما كاين حتى رابط محتاج تعديل.")

def fix_www_html_files():
    if not os.path.isdir(WWW_DIR):
        print(f"⚠️ ما لقيتش المجلد: {WWW_DIR}")
        return

    for root, _, files in os.walk(WWW_DIR):
        for filename in files:
            if not filename.lower().endswith((".html", ".htm")):
                continue

            file_path = os.path.join(root, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            changes = 0
            rel_to_index = os.path.relpath(INDEX_FILE, start=root).replace(os.sep, "/")

            def replacer(match):
                nonlocal changes
                prefix, url, suffix = match.groups()
                if is_external_or_anchor(url):
                    return match.group(0)

                parsed = urlsplit(url)
                clean_path = parsed.path.lstrip("./")

                # إذا كان الرابط باقي كيشير لـ index.html بلا ../
                if clean_path == INDEX_FILE:
                    new_url = rebuild_url(parsed, rel_to_index)
                    changes += 1
                    return f"{prefix}{new_url}{suffix}"

                return match.group(0)

            new_content = ATTR_PATTERN.sub(replacer, content)
            if changes > 0:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
                print(f"✅ {file_path}: تّصلح {changes} رابط كيرجع لـ {INDEX_FILE}.")

if __name__ == "__main__":
    fix_root_index()
    fix_www_html_files()
    print("🎉 سالينا! الروابط تّحدثو.")