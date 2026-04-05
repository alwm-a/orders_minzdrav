import pdfplumber
import os

FOLDER = "../Blood_analogue/ORDERS"
REPORT_FOLDER = "TABLE_REPORTS"

os.makedirs(REPORT_FOLDER, exist_ok=True)

def extract_all_tables(pdf_path, report_folder=REPORT_FOLDER):
    with pdfplumber.open(pdf_path) as pdf:
        all_pages_text = []
        for i, page in enumerate(pdf.pages):
            words = page.extract_words(x_tolerance=2, y_tolerance=2, keep_blank_chars=True)
            # группируем слова в строки по top
            rows = []
            current_row = []
            last_top = None
            for w in words:
                top = w['top']
                if last_top is None or abs(top - last_top) <= 3:
                    current_row.append(w)
                else:
                    current_row.sort(key=lambda x: x['x0'])
                    rows.append(current_row)
                    current_row = [w]
                last_top = top
            if current_row:
                current_row.sort(key=lambda x: x['x0'])
                rows.append(current_row)

            # объединяем строки в текст
            page_text_lines = [" | ".join(w['text'] for w in r) for r in rows]
            all_pages_text.extend(page_text_lines)

            # сохраняем отдельный файл для страницы
            report_name = os.path.splitext(os.path.basename(pdf_path))[0] + f"_page_{i+1}.txt"
            report_path = os.path.join(report_folder, report_name)
            with open(report_path, "w", encoding="utf-8") as f:
                f.write("\n".join(page_text_lines))
            print(f"→ Сохранён отчёт для страницы {i+1}: {report_path}")

    return all_pages_text

if __name__ == "__main__":
    for file in os.listdir(FOLDER):
        if not file.lower().endswith(".pdf"):
            continue
        path = os.path.join(FOLDER, file)
        print(f"\n=== Обрабатываю {file} ===")
        all_text = extract_all_tables(path)
        print(f"→ Всего строк таблиц на всех страницах: {len(all_text)}")
        # выводим первые 20 строк для ознакомления
        for line in all_text[:20]:
            print(line)
