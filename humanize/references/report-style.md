# Reports (.docx, .pdf)

For company reports and project reports. Borrow only the layout of Vietnamese administrative
documents: no national emblem line (quốc hiệu), motto (tiêu ngữ), document number (số ký hiệu)
or recipients list (nơi nhận).

## C1. Layout

| Item | Value | Word units (twips, 1 mm ≈ 56.7) |
|---|---|---|
| Paper | A4 portrait | `w:pgSz w=11906 h=16838`, no `orient=landscape` |
| Top, bottom margin | 20–25 mm | 1134–1417 |
| Left margin | 30–35 mm | 1701–1984 |
| Right margin | 15–20 mm | 850–1134 |

- Times New Roman everywhere: cover, headings, header, footer, notes, tables, page numbers.
  Set all 4 `w:rFonts` attributes (`ascii`, `hAnsi`, `cs`, `eastAsia`) and change the theme
  fonts (major, minor) to Times New Roman.
- Body: 13–14 pt, justified, first-line indent.
- Section headings: same font, black, bold; ranked by numbering and size.
- Page numbers: Arabic, 13–14 pt, centered in the top margin (in the header), hidden on the
  first page (`w:titlePg` with an empty first-page header).
- A company template exists: use it, but it must still pass C2 and `check_docx.py`.

## C2. No color

- All text black (`auto` or `000000`). No highlight, no shading, no theme colors
  (`w:themeColor`, `w:themeFill`).
- Override default styles that carry color: Heading 1–9, Title, Hyperlink, table styles.
  Word's and python-docx's default templates ship many colored styles (blue headings, shaded
  table styles); `check_docx.py` reports them too, marked `(unused)` when no text uses them.
  Delete unused ones or override their color.
- Tables only when needed: thin black borders, no fill.
- Images and charts: black and white or grayscale.

## C3. Writing style

The reports are written in Vietnamese; the rules below apply to that text.

- Clear, short, objective sentences. No hedging in the opening, no restating in the conclusion.
- Numbering: `I.`, `II.` → `1.`, `2.` → `a)`, `b)` → dash (`-`). No round bullets everywhere.
- Forbidden: emoji, decorative characters, markdown (`**`, `##`), em dash (—), heavy bold,
  English-style Title Case.
- Capitalize by normal Vietnamese spelling; headings capitalize only the first word and proper names
  (sentence case, never Title Case).
- Curly quotation marks in prose: “…” and ‘…’, never straight `"`. Code, paths and
  identifiers keep their own characters.
- Avoid:
  - "Trong bối cảnh..." ("In the context of...");
  - "Hãy cùng tìm hiểu" ("Let's explore");
  - "đóng vai trò quan trọng" ("plays an important role");
  - "không chỉ... mà còn..." ("not only... but also...") used repeatedly;
  - "toàn diện" ("comprehensive"), "tối ưu hóa" ("optimize") everywhere;
  - "Tóm lại," ("In summary,") at the end of every paragraph.

Example:

```text
Wrong: 🚀 **Tổng Quan Dự Án** — Trong bối cảnh chuyển đổi số, dự án đóng vai trò quan trọng...
Right: I. Tổng quan dự án
       Dự án triển khai hệ thống quản lý kho cho chi nhánh Hà Nội từ tháng 3/2026.
```

### Plain writing (any prose: reports, UI copy, docs, messages)

Distilled from unslop (backnotprop/pstack, MIT). Scan for these, then rewrite; keep the meaning.

- Cut trailing clauses that add no fact ("nhằm đảm bảo...", "góp phần nâng cao...", "highlighting...").
- No vague attributions ("các chuyên gia cho rằng", "experts believe"): name the source or delete.
- Say "là", "có", not "đóng vai trò là", "được xem như", "serves as", "boasts".
- No "không chỉ X mà còn Y" / "not just X, but Y": state the point.
- Don't force ideas into threes.
- One name per thing; repeat it instead of rotating synonyms.
- No "từ X đến Y" / "from X to Y" unless X and Y sit on a real scale.
- No dashes as connectors; use a period or a comma. A colon only before a list or an example.
- No bold label that restates its line ("**Hiệu năng:** Hiệu năng tăng..."); no bold on every name.
- No chatbot phrases ("Hy vọng thông tin này hữu ích", "I hope this helps"), no praise openers.
- Cut filler: "để" not "nhằm mục đích để"; delete "cần lưu ý rằng", "it is important to note".
- One hedge at most ("có thể"); no stacked "có lẽ có thể sẽ".
- No generic conclusion; end with the specific plan, number or decision.
- No abstract metaphor nouns ("hệ sinh thái", "bức tranh toàn cảnh", "đòn bẩy", "paradigm",
  "flywheel") where a concrete word exists.
- Say what it does, with the mechanism or the number. Cut a sentence that could appear unchanged
  in another project's report.
- One idea per sentence; active voice with the actor named; plain words ("dùng", not "tận dụng",
  "use", not "leverage"); a number instead of an adverb.

## C4. PDF

1. Build the .docx first; it must pass `check_docx.py` (exit 0).
2. Convert with LibreOffice headless:
   `soffice --headless --convert-to pdf --outdir <dir> <file.docx>`
   (the machine needs Times New Roman installed; LibreOffice embeds the fonts it uses).
3. `pdffonts <file.pdf>`: the name column may only list Times New Roman (TimesNewRomanPSMT,
   -Bold, -Italic, -BoldItalic) and the emb column must be `yes`.
4. Render a few pages to images and look at them: `pdftoppm -png -r 80 -f 1 -l 3 <file.pdf> <prefix>`.

## C5. check_docx.py

`python scripts/check_docx.py <file.docx...> [--all]`

- Reads `document.xml`, `styles.xml`, `theme/*.xml`, `header*.xml`, `footer*.xml`, `footnotes.xml`.
- Reports:
  - `w:color` other than `auto`/`000000` (border `w:color` attributes too), any `w:themeColor`;
  - `w:highlight` other than `none`;
  - `w:shd` with a fill (other than `auto`), a `w:themeFill`, or a pattern other than `clear`/`nil`;
  - `w:rFonts` other than Times New Roman in `ascii`, `hAnsi`, `cs`, `eastAsia`, or pointing to a
    theme font that is not Times New Roman; theme major/minor fonts other than Times New Roman;
  - paper size, orientation, margins outside C1.
- Exit code 1 when anything is found.

With `--text` it also lists wording candidates from C3 (em dash, straight quotes, Title Case
headings, emoji, markdown marks, the phrases
in the "Avoid" list and common AI filler); these count as problems too. It does not check font size,
paragraph alignment or page numbers; open the file for those.
