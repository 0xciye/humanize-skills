# Báo cáo nghiệm thu skill /humanize, /humanize-audit, /humanize-ui

Ngày: 2026-12-12

## 1. Cây thư mục

```text
humanize AI/
├── humanize/                         # skill /humanize: viết mới đúng style
│   ├── SKILL.md                      # 120 dòng
│   ├── references/
│   │   ├── code-style.md
│   │   └── report-style.md
│   └── scripts/                      # dùng chung cho cả hai skill
│       ├── check_names.py
│       ├── check_comments.py
│       └── check_docx.py
├── humanize-ui/                      # skill /humanize-ui: ui app/web, rút gọn từ anti-slop
│   ├── SKILL.md                      # 119 dòng
│   ├── LICENSE-anti-slop             # mit của repo gốc
│   ├── references/
│   │   ├── rules.md                  # r-01..r-40, c-1..c-5, dials, delivery gate
│   │   └── ui-patterns.md            # tell/fix: landing, dashboard, mobile, motion, performance
│   └── scripts/
│       └── check_ui.py
├── humanize-audit/                   # skill /humanize-audit: audit toàn bộ rồi sửa
│   ├── SKILL.md                      # 67 dòng
│   └── references/
│       └── codebase-workflow.md      # có snippet ast_same.py
├── tests/
│   ├── make_fixtures.py              # sinh bad.docx, clean.docx
│   ├── fixtures/
│   │   ├── ui/                       # slop.html, Dashboard.tsx (lỗi), clean.html (đối chứng)
│   │   ├── inventory.py              # python vi phạm A2–A5
│   │   ├── shapes.cpp                # c++ vi phạm A2–A5
│   │   ├── bad.docx                  # chữ màu, arial, heading xanh, bảng tô nền, highlight, khổ letter
│   │   └── clean.docx                # đối chứng, phải pass
│   └── rewrite_demo/                 # repo git chạy thử quy trình B
└── BAO_CAO_NGHIEM_THU.md
```

SKILL.md: humanize 120 dòng, humanize-audit 67 dòng (giới hạn 200).

Cập nhật theo yêu cầu sau: toàn bộ skill viết bằng tiếng Anh và tách làm hai lệnh `/`:
`/humanize` (viết mới từ đầu, gộp chế độ `write`) và `/humanize-audit` (audit cả codebase hoặc
báo cáo rồi sửa theo quy trình B, gộp chế độ `audit` và `rewrite`; thêm `audit-only` để chỉ audit).
Frontmatter gốc vì thế đã được thay bằng hai frontmatter mới. Description vẫn giữ các từ kích
hoạt tiếng Việt; report-style.md giữ các cụm từ tiếng Việt cần tránh vì báo cáo viết bằng tiếng Việt.
`/humanize-audit` dùng script và references của thư mục `humanize` bên cạnh, nên phải cài cả hai.

## 2. Kết quả chạy script trên fixtures

Môi trường: Python 3.15.2, clang 23.1.6, python-docx 1.2.0. Không có tree-sitter, pytest,
LibreOffice, pdffonts.

### check_names.py (exit 1)

| File | VIOLATION | RISK | SKIP |
|---|---|---|---|
| inventory.py | get_total, load_items, filterInStock, compute_inventory_value, get_inventory_value, parse_HTTP_url → ParseHttpUrl, dispatch | format_report (gọi qua chuỗi + getattr) | `__init__`, `__repr__`, main |
| shapes.cpp | trim_spaces, countWords, scaleBy (khai báo trong class, định nghĩa ngoài: báo 1 lần) | Shape::get_area (virtual) | Square::get_area (override), legacy_entry (`extern "C"`), main |

Đúng là không báo: constructor, destructor, `operator==`, `ParseHttpUrl` (đã đúng), tên trong header hệ thống.
Thời gian: khoảng 19 s cho shapes.cpp vì clang phải dump AST của `<string>`.

### check_comments.py (exit 1, 24 lỗi)

- Bắt được: banner (`# =====`, `/* ==== */`), `Step 1`/`Step 2`, emoji 🚀 (Python và C++),
  chữ hoa sai (`Initialize The Item Attributes`, `Trim Leading And...`), comment 4 dòng > 3,
  docstring dài và docstring viết hoa.
- Đúng là không báo: shebang, dòng encoding, license header (`Copyright`, `SPDX`), `# noqa`,
  `// NOLINT(...)`, `#define`, URL `https://example.com/Docs`, chuỗi `"://"`, từ viết hoa
  toàn bộ (`JSON`, `URL`), identifier như `KeyError`.
- Lần chạy đầu báo nhầm `KeyError` là chữ hoa sai; đã sửa để giữ từ dạng CamelCase và tên builtin.

### check_docx.py

- bad.docx: exit 1. Bắt đủ: font theme Calibri/Cambria, run Arial, chữ màu C00000, highlight
  vàng, ô bảng tô nền 4472C4, Heading 1 màu 365F91 + theme color accent1 + font theme,
  khổ Letter 12240x15840, lề trên/dưới 25.4 mm, lề phải 31.7 mm.
  Ngoài ra 2568 lỗi trong 130 style không dùng của template mặc định, gộp thành 1 dòng.
- clean.docx: exit 0, 0 lỗi (đối chứng không báo nhầm).

### Tự kiểm

Chạy check_names và check_comments trên chính `humanize/scripts/` và `tests/make_fixtures.py`:
0 vi phạm. Sau khi dịch, chạy lại toàn bộ: kết quả giữ nguyên.

## 2b. /humanize-ui

Rút gọn từ miqdadbadjuber/anti-slop (MIT; phần dùng làm nguồn: skill lõi, ui, layoutmobile, human, tổng 1445 dòng)
thành 1 SKILL.md 119 dòng, 2 reference, 1 script. Giữ số quy tắc R-01…R-40 và C-1…C-5 để đối chiếu.
Bỏ: cơ chế hỏi chế độ during/after qua file settings, skill pixel-clone, copywriting dài, contrast MCP,
plugin và CLI cài đặt. Hai chế độ: build (mặc định) và `audit` (danh sách đánh số, chờ chọn số rồi mới sửa).

`check_ui.py` trên `slop.html` + `Dashboard.tsx`: 57 phát hiện (31 HIGH, 15 MEDIUM, 11 LOW), gồm em dash,
emoji, cta chung chung, buzzword, số liệu bịa (10K+, 99.9%, +12% this week), SOC 2, John Doe/Acme,
link chết và link tới id không tồn tại, handler rỗng, div bấm được, nút icon không tên, ảnh thiếu alt
và kích thước, hero lazy, script chặn render, chặn zoom, thiếu lang/title/main, 2 h1, contrast 2.05:1,
`outline: none`, gradient xanh-tím-hồng, glass trên 4 phần tử, glow, pill, animation vô hạn, uppercase
giãn chữ, font Inter, icon Sparkles/Zap, "No data available". Quét riêng `slop.html` còn bắt thiếu
`prefers-reduced-motion`. `clean.html`: 0 phát hiện.
Không bắt được (phải đọc hoặc mở trình duyệt): activity feed bịa ("Sarah Chen updated..."), số trong
stat card không có dấu `+`, bố cục template, nhịp section, mobile thực tế, click-through (R-35).

## 2c. Distill thêm từ skills.sh

Đã xem trang chủ, topic design và trending trên skills.sh; chọn 8 skill liên quan, đọc SKILL.md gốc
trên GitHub (kèm license), rút ý viết lại, không chép nguyên file. Nguồn ghi trong `humanize/NOTICE.md`
và `humanize-ui/NOTICE.md`.

| Skill gốc | License | Đưa vào |
|---|---|---|
| ponytail-review (DietrichGebert/ponytail) | MIT | code-style.md A7: review có thứ tự ưu tiên, mỗi lỗi cần ví dụ cụ thể, đánh số, loại lean (delete, reuse, stdlib, yagni, merge, split); /humanize-audit bước 2 |
| caveman-commit (juliusbrussee/caveman) | Apache-2.0 | code-style.md A6: commit message theo thói quen người dùng, không thì Conventional Commits ngắn |
| unslop (backnotprop/pstack) | MIT | report-style.md C3 "Plain writing" (viết lại kèm ví dụ tiếng Việt); `check_docx.py --text` |
| frontend-design (anthropics/skills) | Apache-2.0 | humanize-ui craft.md: quy trình 2 lượt, danh sách "giao diện AI hay ra", quy tắc copy trong UI |
| impeccable (pbakaus/impeccable) | Apache-2.0 | craft.md: 4 mode của bề mặt, quality floor, danh sách từ chối |
| web-design-guidelines (vercel-labs) | MIT | craft.md: form, tương tác, ký tự typography, locale |
| review-animations (emilkowalski/skills) | MIT | craft.md: chuẩn chuyển động và thang sửa |
| writing-guidelines (vercel-labs) | không ghi | chỉ xem; skill này tải luật từ mạng nên không có gì để rút |

Script mới:
- `check_docx.py --text`: bắt "Trong bối cảnh", "đóng vai trò quan trọng", tiêu đề Title Case
  ("Báo Cáo Tiến Độ Dự Án") trong `bad.docx`; `clean.docx` vẫn 0.
- `check_ui.py`: thêm `transition: all`, `ease-in`, `scale(0)`, chữ gradient, vạch màu một bên hộp bo góc,
  bóng đổ lệch cứng, chặn paste, nhấn một chữ trong tiêu đề, `01/02/03`, chuỗi nối bằng `·`, `...`.
  Fixture UI giờ ra 69 phát hiện (33 HIGH, 22 MEDIUM, 14 LOW); `clean.html` vẫn 0.

## 2d. Anti-slop cho code

Rút từ skill antislop-code và các quy tắc R-33, R-35 của anti-slop (MIT) vào `code-style.md` A8.
- Bỏ: banner, comment lặp lại code, kể từng bước, nhãn rỗng ("main logic"), TODO mơ hồ, docstring
  chỉ nhắc lại tham số, emoji, comment đánh dấu cuối khối, comment dài dòng, giọng cứng hoặc viết hoa toàn bộ.
- Giữ: comment về ý định nghiệp vụ, kiến trúc, bảo mật, hiệu năng, giao thức, workaround, trường hợp biên,
  license; nhưng cắt còn đúng một sự thật.
- Không sửa tính năng bằng script thay chuỗi trong source (R-33); chạy hoặc build trước khi báo xong (R-35).
- Quy tắc của bạn thắng chỗ khác nhau: comment viết thường (anti-slop viết hoa chữ đầu câu), tối đa 3 dòng
  (anti-slop tối đa 2).

`check_comments.py` bắt thêm: narration, empty label, vague todo, end marker, signature echo (JSDoc
và docstring Python), comment lặp lại identifier của dòng code bên dưới. Trên `comment_slop.ts`: 9/9 mẫu
xấu, không báo nhầm 4 comment có giá trị. Code đã sửa trong repo demo vẫn 0 lỗi.

## 3. Chạy thử quy trình B trên fixture Python (`tests/rewrite_demo`)

```text
c6167c3 humanize: progress
a4502aa humanize(inventory): simplify                       # commit (b)
f6307f8 humanize(inventory): rename functions, fix comments # commit (a)
edfc97f humanize: add characterization tests                # baseline
bf1e0d3 humanize: audit                                     # HUMANIZE_AUDIT.md, style-profile.md
a857b91 original code (fixture)
```

Branch: `humanize/2026-12-12`.

1. Audit: 3 script, `HUMANIZE_AUDIT.md` (lệnh, thứ tự module, tên rủi ro, mục A5, việc cần quyết định).
   Bước "DỪNG chờ duyệt" được coi là đã duyệt vì mục D3 yêu cầu chạy tiếp.
2. Baseline: 8 characterization test (unittest) ghi lại output hàm public, các ca lỗi
   (in `Error: ...` rồi trả `[]`), giá trị float chính xác, CLI stdout/exit code. Pass 8/8 trên code gốc.
3. Commit (a): đổi 7 tên bằng tool theo token (chỉ đổi NAME token, không đụng chuỗi và comment),
   sửa/xóa 10 comment và 2 docstring. Kiểm tra: py_compile ok, test 8/8, `ast_same.py` báo
   "AST giống hệt: 2 file", diff chỉ có đổi tên và comment, check_names/check_comments: 0 vi phạm.
4. Commit (b): gộp `if` lồng nhau, đổi tên biến chung chung (`data`, `result`, `temp`), list comprehension.
   Lần 1 fail: thay vòng lặp cộng bằng `sum()` làm `testValue` hỏng (`1.0 != 0.9999999999999999`,
   vì `sum()` từ Python 3.12 cộng float có bù sai số). Lần 2: giữ vòng lặp, ghi comment lý do. Pass 8/8.
   `ast_same.py` trên commit (b) báo "AST khác" (đúng, chứng minh bước so AST phát hiện thay đổi).
5. `HUMANIZE_PROGRESS.md` ghi commit, trạng thái, các mục bỏ qua.

Bỏ qua, chỉ báo cáo: `format_report` (gọi qua chuỗi), `GetInventoryValue` (wrapper nhưng public),
`except Exception` trong `LoadItems` (thu hẹp sẽ đổi hành vi với lỗi chưa có test).

Tổng: 7 hàm đổi tên, 12 comment/docstring sửa, 3 mục bỏ qua.

## 4. Câu hỏi mở

1. A5 ghi "khi bước khóa hành vi (B2) đã phủ", nhưng trong danh sách B, khóa hành vi là bước 3.
   Tôi hiểu là bước 3. Đúng không?
2. `acronym_style: theo codebase`: script chưa tự dò kiểu viết tắt của codebase. Nó luôn gợi ý
   `Http`, và coi `ParseHTTPUrl` là hợp lệ (vẫn PascalCase). Có cần bắt `HTTP` khi codebase dùng `Http` không?
3. Comment: từ viết hoa toàn bộ (`JSON`, `HTTP`, `TODO`) đang được giữ vì có thể là hằng hoặc mã lỗi.
   Có muốn bắt viết thường các từ viết tắt (`json`) không?
4. Comment tiếng Việt có tên riêng (`Hà Nội`): "viết thường toàn bộ" có áp dụng không? Script hiện báo lỗi.
5. Python, hàm private `_helper`: bỏ gạch dưới sẽ mất quy ước private. Hiện báo RISK, không tự đổi.
6. `check_docx.py`: nền trắng `FFFFFF` có tính là tô nền không? Hiện có. `numbering.xml` (font Symbol của
   bullet) và `endnotes.xml` không có trong danh sách C5 nên chưa quét. Có thêm không?
7. Style không dùng trong template vẫn làm `check_docx.py` fail. Giữ chặt như vậy, hay chỉ cảnh báo?
8. "Loại khác chỉ áp dụng phần xóa dấu vết AI": tôi hiểu là phần "sửa ngay" của A5 cộng danh sách cấm/tránh
   của C3, không đổi định dạng. Đúng không?
9. So AST cần một script, nhưng cấu trúc chỉ cho 3 script, nên tôi để `ast_same.py` dạng snippet trong
   `humanize-audit/references/codebase-workflow.md`. Có muốn tách thành script riêng không?
10. Tôi thêm 2 chỗ không có trong prompt: (a) A1 không có mẫu style thì hỏi người dùng; (b) cuối
    `codebase-workflow.md` có quy trình rewrite cho .docx (audit, dừng, sửa, chạy lại script). Giữ hay bỏ?
11. `check_names.py` chỉ hỗ trợ Python và C/C++ (clang). Go, Rust, JS/TS, Java chưa hỗ trợ;
    `check_comments.py` đọc được comment `//`, `/* */` của các ngôn ngữ đó. Có cần thêm không?

12. `/humanize-audit` vẫn DỪNG chờ duyệt sau bước audit rồi mới sửa (theo B2). Có muốn bỏ điểm dừng
    này để nó sửa luôn không?
13. Hai skill chưa được cài vào `~/.claude/skills/` (hoặc `.claude/skills/` của project) nên chưa gõ
    `/humanize` được. Cài ở đâu?

14. `/humanize-ui`: code trong UI có theo quy tắc PascalCase của `/humanize` không? Component React vốn
    PascalCase, nhưng hook `useX` và tên handler do framework quy định thì không đổi. `check_names.py`
    chưa hỗ trợ JS/TS.
15. anti-slop bắt mọi UI phải qua "delivery gate" có bằng chứng click-through. Giữ chặt như vậy hay chỉ
    yêu cầu với trang/màn hình mới?
16. Cảnh báo thiếu `prefers-reduced-motion` đang tính cho cả dự án (một file CSS chung là đủ). Có muốn
    tính riêng từng file không?

17. Đã quyết (2026-12-12): ngoặc cong “ ”, viết hoa chữ đầu câu cho tiêu đề và nút, bỏ
    `Co-Authored-By` và mọi trailer AI trong commit. Đã đưa vào `code-style.md` A6, `report-style.md` C3,
    `craft.md`; `check_docx.py --text` và `check_ui.py` bắt ngoặc thẳng và tiêu đề Title Case.

## 5. Đã bỏ qua, chưa kiểm tra, rủi ro

Chưa kiểm tra C4 (PDF) vì máy không có LibreOffice và pdffonts; chưa thử với template công ty thật
hay codebase nhiều module. Rủi ro: clang chậm với file include nhiều header; heuristic chữ hoa trong
comment có thể bỏ sót từ viết hoa đầu nếu nó trùng tên identifier trong file.
