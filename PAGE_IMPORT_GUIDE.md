# 📖 Hướng Dẫn Import Trang Nội Dung

## 🎯 Tổng Quan

Hệ thống hỗ trợ 3 cách import nội dung trang:

1. **Import từ URL** - Tự động lấy nội dung từ website khác
2. **Import JSON hàng loạt** - Import nhiều trang cùng lúc
3. **Export JSON** - Backup hoặc di chuyển dữ liệu

---

## 1️⃣ Import Từ URL

### Cách sử dụng:

1. Vào **Admin → Trang Nội Dung → Import URL**
2. Nhập URL của trang muốn import (vd: `https://gearvn.com/pages/chinh-sach-bao-hanh`)
3. Nhập slug cho trang (vd: `chinh-sach-bao-hanh`)
4. Click **Import Trang**

### Hệ thống sẽ tự động:
- ✅ Trích xuất tiêu đề từ `<title>`
- ✅ Lấy mô tả từ `<meta name="description">`
- ✅ Tìm nội dung chính từ các thẻ: `<article>`, `<main>`, `.content`, etc.
- ✅ Loại bỏ script, style, nav, header, footer
- ✅ Lưu vào database

### Ví dụ URL hay dùng:

```
https://gearvn.com/pages/chinh-sach-bao-hanh
https://cellphones.com.vn/chinh-sach-doi-tra
https://fptshop.com.vn/ho-tro/huong-dan-mua-hang
https://thegioididong.com/chinh-sach-bao-hanh
```

### Lưu ý:
- ⚠️ Một số website có thể chặn truy cập tự động
- ⚠️ Cần chỉnh sửa lại nội dung sau khi import
- ⚠️ Tuân thủ bản quyền và chính sách của website nguồn

---

## 2️⃣ Import JSON Hàng Loạt

### Định dạng JSON:

```json
[
  {
    "slug": "gioi-thieu",
    "title": "Giới Thiệu",
    "content": "<h2>Nội dung</h2><p>...</p>",
    "meta_description": "Mô tả",
    "is_active": 1,
    "display_order": 1
  },
  {
    "slug": "chinh-sach-bao-hanh",
    "title": "Chính Sách Bảo Hành",
    "content": "<h2>Bảo hành</h2><ul><li>...</li></ul>",
    "meta_description": "Chính sách bảo hành",
    "is_active": 1,
    "display_order": 2
  }
]
```

### Các trường dữ liệu:

| Trường | Bắt Buộc | Mô Tả |
|--------|----------|-------|
| `slug` | ✅ Có | URL của trang (vd: gioi-thieu) |
| `title` | ✅ Có | Tiêu đề trang |
| `content` | ❌ Không | Nội dung HTML |
| `meta_description` | ❌ Không | Mô tả SEO |
| `is_active` | ❌ Không | 1 = Hiện, 0 = Ẩn (mặc định: 1) |
| `display_order` | ❌ Không | Thứ tự hiển thị (mặc định: 0) |

### Cách sử dụng:

1. Vào **Admin → Trang Nội Dung → Import JSON**
2. Copy JSON mẫu hoặc tự viết
3. Paste vào textarea
4. Click **Import Tất Cả**

### Ví dụ import 6 trang mặc định:

```json
[
  {
    "slug": "about",
    "title": "Giới Thiệu",
    "content": "<h2>Về Chúng Tôi</h2><p>TechShop là cửa hàng...</p>",
    "meta_description": "Thông tin về TechShop",
    "is_active": 1,
    "display_order": 1
  },
  {
    "slug": "warranty-policy",
    "title": "Chính Sách Bảo Hành",
    "content": "<h2>Bảo Hành</h2><ul><li>12-24 tháng</li></ul>",
    "meta_description": "Chính sách bảo hành sản phẩm",
    "is_active": 1,
    "display_order": 2
  },
  {
    "slug": "return-policy",
    "title": "Chính Sách Đổi Trả",
    "content": "<h2>Đổi Trả</h2><p>Đổi trả trong 7 ngày...</p>",
    "meta_description": "Chính sách đổi trả",
    "is_active": 1,
    "display_order": 3
  },
  {
    "slug": "buying-guide",
    "title": "Hướng Dẫn Mua Hàng",
    "content": "<h2>Cách Mua</h2><ol><li>Chọn sản phẩm</li></ol>",
    "meta_description": "Hướng dẫn mua hàng online",
    "is_active": 1,
    "display_order": 4
  },
  {
    "slug": "news",
    "title": "Tin Tức",
    "content": "<h2>Tin Công Nghệ</h2><p>Cập nhật tin tức...</p>",
    "meta_description": "Tin tức công nghệ",
    "is_active": 1,
    "display_order": 5
  },
  {
    "slug": "promotions",
    "title": "Khuyến Mãi",
    "content": "<h2>Ưu Đãi</h2><ul><li>Giảm 10%...</li></ul>",
    "meta_description": "Chương trình khuyến mãi",
    "is_active": 1,
    "display_order": 6
  }
]
```

---

## 3️⃣ Export JSON

### Cách sử dụng:

1. Vào **Admin → Trang Nội Dung**
2. Click nút **Export JSON**
3. File `pages_export.json` sẽ được tải về

### Mục đích:
- 💾 **Backup** dữ liệu trang
- 🔄 **Di chuyển** giữa các hệ thống
- 📋 **Chia sẻ** template với người khác
- 🔧 **Chỉnh sửa** hàng loạt bằng editor

---

## 🛠️ Use Cases

### Case 1: Clone website cũ sang mới

1. Export JSON từ website cũ
2. Chỉnh sửa file JSON (đổi slug, nội dung nếu cần)
3. Import JSON vào website mới

### Case 2: Import từ đối thủ

1. Tìm URL các trang chính sách của đối thủ
2. Dùng Import URL để lấy nội dung
3. Chỉnh sửa lại cho phù hợp

### Case 3: Tạo template cho nhiều shop

1. Tạo 1 bộ trang mẫu hoàn chỉnh
2. Export ra JSON
3. Import vào các shop khác

---

## 🔍 Troubleshooting

### Lỗi "Không thể truy cập URL"
- ✅ Kiểm tra URL có đúng không
- ✅ Website có thể chặn bot (thử URL khác)
- ✅ Kiểm tra kết nối Internet

### Lỗi "Slug đã tồn tại"
- ✅ Đổi slug khác
- ✅ Hoặc xóa trang cũ trước

### Lỗi JSON Syntax
- ✅ Dùng JSONLint.com để validate
- ✅ Kiểm tra dấu ngoặc, dấu phẩy
- ✅ Dùng dấu `"` không phải `'`

### Không lấy được nội dung
- ✅ Website dùng JavaScript render
- ✅ Thử URL của trang khác
- ✅ Hoặc tạo thủ công

---

## 💡 Tips & Tricks

### Tip 1: Escape HTML trong JSON
Nếu nội dung có ký tự đặc biệt, escape chúng:
```json
"content": "<h2>Title</h2>\n<p>Paragraph with \"quotes\"</p>"
```

### Tip 2: Sử dụng Online Tools
- **JSONLint**: Validate JSON
- **HTML Beautifier**: Format HTML
- **Postman**: Test API import

### Tip 3: Backup thường xuyên
Export JSON định kỳ để backup:
```bash
# Tự động backup mỗi tuần
Export JSON → Lưu vào Google Drive/Dropbox
```

### Tip 4: Template Library
Tạo thư viện template:
```
templates/
  ├── warranty-template.json
  ├── return-policy-template.json
  └── buying-guide-template.json
```

---

## 📚 API Documentation (Nâng Cao)

### Import từ code

```python
import requests

# Import từ URL
response = requests.post('http://localhost:5000/admin/pages/import', data={
    'import_url': 'https://example.com/page',
    'slug': 'example-page',
    'csrf_token': 'your-token'
})

# Import JSON
json_data = [{"slug": "test", "title": "Test", ...}]
response = requests.post('http://localhost:5000/admin/pages/import-bulk', data={
    'json_data': json.dumps(json_data),
    'csrf_token': 'your-token'
})
```

---

## ⚖️ Best Practices

1. ✅ **Luôn backup** trước khi import hàng loạt
2. ✅ **Kiểm tra nội dung** sau khi import
3. ✅ **Tuân thủ bản quyền** khi import từ website khác
4. ✅ **Validate JSON** trước khi import
5. ✅ **Test slug** không trùng
6. ✅ **Chỉnh sửa SEO** cho phù hợp
7. ✅ **Optimize HTML** (xóa inline style, script)

---

## 🎯 Kết Luận

Hệ thống import rất linh hoạt và mạnh mẽ. Bạn có thể:
- ⚡ Import nhanh từ URL
- 📦 Import hàng loạt bằng JSON
- 💾 Export để backup
- 🔄 Di chuyển dữ liệu dễ dàng

**Chúc bạn sử dụng hiệu quả!** 🎉
