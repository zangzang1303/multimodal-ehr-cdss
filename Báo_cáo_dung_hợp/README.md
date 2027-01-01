# Bài báo M-CDSS (định dạng IEEE hội nghị, hai cột)

| File | Vai trò |
| :--- | :--- |
| `main.tex` | Nội dung bài báo (tiếng Việt) |
| `generated/` | Bảng và macro số liệu **sinh tự động** từ `results/registry.json` – không sửa tay |
| `figures/` | Hình kết quả (PDF vector) chép từ `docs/paper_latex/figures/generated/` |
| `references.bib` | Tài liệu tham khảo (đã xác minh 2026-11-23) |
| `latexmkrc` | Báo Overleaf/latexmk dùng XeLaTeX |

## Sinh lại số liệu và biên dịch
```bash
python scripts/build_report.py          # sinh bảng/macro, chép hình, kiểm tra tĩnh, biên dịch nếu có TeX
```
Biên dịch cần **XeLaTeX** (phông TeX Gyre Termes hỗ trợ tiếng Việt):
- Máy có TeX Live / MiKTeX: `xelatex main && bibtex main && xelatex main && xelatex main`
- Hoặc Tectonic: `tectonic main.tex`
- Hoặc **Overleaf**: tải `docs/report_latex_overleaf.zip` lên (New Project › Upload Project); trình biên dịch tự đặt là XeLaTeX qua `latexmkrc` (nếu không, chọn Menu › Compiler › XeLaTeX).

Kết quả: `main.pdf`.
