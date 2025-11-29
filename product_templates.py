# -*- coding: utf-8 -*-
"""
Mẫu thông số kỹ thuật động cho từng loại sản phẩm
"""

PRODUCT_TEMPLATES = {
    "Laptop": {
        "specs_fields": [
            {"name": "cpu", "label": "CPU", "type": "text", "placeholder": "VD: Intel Core i5-1235U"},
            {"name": "ram", "label": "RAM", "type": "text", "placeholder": "VD: 8GB DDR4 3200MHz"},
            {"name": "vga", "label": "Card đồ họa", "type": "text", "placeholder": "VD: Intel UHD Graphics"},
            {"name": "storage", "label": "Ổ cứng", "type": "text", "placeholder": "VD: 512GB SSD NVMe"},
            {"name": "screen", "label": "Màn hình", "type": "text", "placeholder": "VD: 14\" FHD IPS"},
            {"name": "os", "label": "Hệ điều hành", "type": "text", "placeholder": "VD: Windows 11 Home"},
            {"name": "battery", "label": "Pin", "type": "text", "placeholder": "VD: 3-cell 42Wh"},
            {"name": "weight", "label": "Trọng lượng", "type": "text", "placeholder": "VD: 1.4kg"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Laptop</h4>
<ul>
    <li><strong>CPU:</strong> {cpu}</li>
    <li><strong>RAM:</strong> {ram}</li>
    <li><strong>Card đồ họa:</strong> {vga}</li>
    <li><strong>Ổ cứng:</strong> {storage}</li>
    <li><strong>Màn hình:</strong> {screen}</li>
    <li><strong>Hệ điều hành:</strong> {os}</li>
    <li><strong>Pin:</strong> {battery}</li>
    <li><strong>Trọng lượng:</strong> {weight}</li>
</ul>
        """
    },
    
    "PC Gaming": {
        "specs_fields": [
            {"name": "cpu", "label": "CPU", "type": "text", "placeholder": "VD: Intel Core i5-12400F"},
            {"name": "ram", "label": "RAM", "type": "text", "placeholder": "VD: 16GB DDR4 3200MHz"},
            {"name": "vga", "label": "Card đồ họa (VGA)", "type": "text", "placeholder": "VD: NVIDIA RTX 3060 12GB"},
            {"name": "mainboard", "label": "Mainboard", "type": "text", "placeholder": "VD: ASUS B660M-PLUS"},
            {"name": "ssd", "label": "Ổ cứng SSD", "type": "text", "placeholder": "VD: 500GB NVMe M.2"},
            {"name": "hdd", "label": "Ổ cứng HDD", "type": "text", "placeholder": "VD: 1TB (Tùy chọn)"},
            {"name": "psu", "label": "Nguồn (PSU)", "type": "text", "placeholder": "VD: 650W 80 Plus Bronze"},
            {"name": "case", "label": "Case", "type": "text", "placeholder": "VD: NZXT H510 Flow"},
            {"name": "cooling", "label": "Tản nhiệt", "type": "text", "placeholder": "VD: Tản nhiệt khí"},
        ],
        "description_template": """
<h4>Thông tin chi tiết PC Gaming</h4>
<ul>
    <li><strong>CPU:</strong> {cpu}</li>
    <li><strong>RAM:</strong> {ram}</li>
    <li><strong>Card đồ họa:</strong> {vga}</li>
    <li><strong>Mainboard:</strong> {mainboard}</li>
    <li><strong>Ổ cứng:</strong> {ssd}{hdd_text}</li>
    <li><strong>Nguồn:</strong> {psu}</li>
    <li><strong>Case:</strong> {case}</li>
    <li><strong>Tản nhiệt:</strong> {cooling}</li>
</ul>
        """
    },
    
    "Laptop Gaming": {
        "specs_fields": [
            {"name": "cpu", "label": "CPU", "type": "text", "placeholder": "VD: Intel Core i7-12700H"},
            {"name": "ram", "label": "RAM", "type": "text", "placeholder": "VD: 16GB DDR5 4800MHz"},
            {"name": "vga", "label": "Card đồ họa", "type": "text", "placeholder": "VD: NVIDIA RTX 4060 8GB"},
            {"name": "storage", "label": "Ổ cứng", "type": "text", "placeholder": "VD: 512GB SSD NVMe"},
            {"name": "screen", "label": "Màn hình", "type": "text", "placeholder": "VD: 15.6\" FHD 144Hz IPS"},
            {"name": "os", "label": "Hệ điều hành", "type": "text", "placeholder": "VD: Windows 11 Home"},
            {"name": "battery", "label": "Pin", "type": "text", "placeholder": "VD: 4-cell 90Wh"},
            {"name": "weight", "label": "Trọng lượng", "type": "text", "placeholder": "VD: 2.3kg"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Laptop Gaming</h4>
<ul>
    <li><strong>CPU:</strong> {cpu}</li>
    <li><strong>RAM:</strong> {ram}</li>
    <li><strong>Card đồ họa:</strong> {vga}</li>
    <li><strong>Ổ cứng:</strong> {storage}</li>
    <li><strong>Màn hình:</strong> {screen}</li>
    <li><strong>Hệ điều hành:</strong> {os}</li>
    <li><strong>Pin:</strong> {battery}</li>
    <li><strong>Trọng lượng:</strong> {weight}</li>
</ul>
        """
    },
    
    "Chuột": {
        "specs_fields": [
            {"name": "connection", "label": "Kết nối", "type": "select", "options": ["Có dây", "Không dây (Wireless)", "Bluetooth", "Có dây + Không dây"]},
            {"name": "dpi", "label": "DPI", "type": "text", "placeholder": "VD: 100-16000 DPI"},
            {"name": "sensor", "label": "Cảm biến", "type": "text", "placeholder": "VD: Optical PAW3370"},
            {"name": "buttons", "label": "Số nút bấm", "type": "text", "placeholder": "VD: 6 nút"},
            {"name": "battery", "label": "Pin", "type": "text", "placeholder": "VD: 70h (chỉ dùng cho không dây)"},
            {"name": "weight", "label": "Trọng lượng", "type": "text", "placeholder": "VD: 62g"},
            {"name": "led", "label": "LED RGB", "type": "select", "options": ["Không", "Có", "RGB 16.8 triệu màu"]},
        ],
        "description_template": """
<h4>Thông tin chi tiết Chuột Gaming</h4>
<ul>
    <li><strong>Kết nối:</strong> {connection}</li>
    <li><strong>DPI:</strong> {dpi}</li>
    <li><strong>Cảm biến:</strong> {sensor}</li>
    <li><strong>Số nút bấm:</strong> {buttons}</li>
    {battery_text}
    <li><strong>Trọng lượng:</strong> {weight}</li>
    <li><strong>LED RGB:</strong> {led}</li>
</ul>
        """
    },
    
    "Bàn phím": {
        "specs_fields": [
            {"name": "connection", "label": "Kết nối", "type": "select", "options": ["Có dây", "Không dây (Wireless)", "Bluetooth", "Có dây + Không dây"]},
            {"name": "switch", "label": "Switch", "type": "text", "placeholder": "VD: Cherry MX Red"},
            {"name": "layout", "label": "Layout", "type": "select", "options": ["Full-size (100%)", "TKL (80%)", "75%", "65%", "60%"]},
            {"name": "keycaps", "label": "Keycaps", "type": "text", "placeholder": "VD: PBT Double-shot"},
            {"name": "battery", "label": "Pin", "type": "text", "placeholder": "VD: 4000mAh (chỉ dùng cho không dây)"},
            {"name": "led", "label": "LED RGB", "type": "select", "options": ["Không", "LED đơn", "RGB 16.8 triệu màu"]},
            {"name": "software", "label": "Phần mềm", "type": "text", "placeholder": "VD: Có hỗ trợ macro"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Bàn phím Gaming</h4>
<ul>
    <li><strong>Kết nối:</strong> {connection}</li>
    <li><strong>Switch:</strong> {switch}</li>
    <li><strong>Layout:</strong> {layout}</li>
    <li><strong>Keycaps:</strong> {keycaps}</li>
    {battery_text}
    <li><strong>LED RGB:</strong> {led}</li>
    <li><strong>Phần mềm:</strong> {software}</li>
</ul>
        """
    },
    
    "Màn hình": {
        "specs_fields": [
            {"name": "size", "label": "Kích thước", "type": "text", "placeholder": "VD: 27 inch"},
            {"name": "resolution", "label": "Độ phân giải", "type": "select", "options": ["1920x1080 (Full HD)", "2560x1440 (2K QHD)", "3840x2160 (4K UHD)", "3440x1440 (Ultrawide)"]},
            {"name": "refresh_rate", "label": "Tần số quét", "type": "text", "placeholder": "VD: 144Hz"},
            {"name": "panel", "label": "Tấm nền", "type": "select", "options": ["IPS", "VA", "TN", "OLED", "Mini-LED"]},
            {"name": "response_time", "label": "Thời gian phản hồi", "type": "text", "placeholder": "VD: 1ms"},
            {"name": "brightness", "label": "Độ sáng", "type": "text", "placeholder": "VD: 350 nits"},
            {"name": "ports", "label": "Cổng kết nối", "type": "text", "placeholder": "VD: HDMI 2.0, DisplayPort 1.4"},
            {"name": "features", "label": "Tính năng", "type": "text", "placeholder": "VD: G-Sync, FreeSync, HDR"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Màn hình Gaming</h4>
<ul>
    <li><strong>Kích thước:</strong> {size}</li>
    <li><strong>Độ phân giải:</strong> {resolution}</li>
    <li><strong>Tần số quét:</strong> {refresh_rate}</li>
    <li><strong>Tấm nền:</strong> {panel}</li>
    <li><strong>Thời gian phản hồi:</strong> {response_time}</li>
    <li><strong>Độ sáng:</strong> {brightness}</li>
    <li><strong>Cổng kết nối:</strong> {ports}</li>
    <li><strong>Tính năng:</strong> {features}</li>
</ul>
        """
    },
    
    "Tai nghe": {
        "specs_fields": [
            {"name": "connection", "label": "Kết nối", "type": "select", "options": ["Có dây 3.5mm", "USB", "Không dây (Wireless)", "Bluetooth"]},
            {"name": "driver", "label": "Driver", "type": "text", "placeholder": "VD: 50mm Neodymium"},
            {"name": "frequency", "label": "Đáp ứng tần số", "type": "text", "placeholder": "VD: 20Hz - 20kHz"},
            {"name": "mic", "label": "Microphone", "type": "text", "placeholder": "VD: Có, có thể tháo rời"},
            {"name": "battery", "label": "Pin", "type": "text", "placeholder": "VD: 30h (chỉ dùng cho không dây)"},
            {"name": "led", "label": "LED RGB", "type": "select", "options": ["Không", "Có"]},
            {"name": "surround", "label": "Âm thanh vòm", "type": "select", "options": ["Không", "7.1 Virtual", "7.1 True Surround"]},
        ],
        "description_template": """
<h4>Thông tin chi tiết Tai nghe Gaming</h4>
<ul>
    <li><strong>Kết nối:</strong> {connection}</li>
    <li><strong>Driver:</strong> {driver}</li>
    <li><strong>Đáp ứng tần số:</strong> {frequency}</li>
    <li><strong>Microphone:</strong> {mic}</li>
    {battery_text}
    <li><strong>LED RGB:</strong> {led}</li>
    <li><strong>Âm thanh vòm:</strong> {surround}</li>
</ul>
        """
    },
    
    "Điện thoại": {
        "specs_fields": [
            {"name": "screen", "label": "Màn hình", "type": "text", "placeholder": "VD: 6.7\" AMOLED 120Hz"},
            {"name": "cpu", "label": "Chip", "type": "text", "placeholder": "VD: Snapdragon 8 Gen 2"},
            {"name": "ram", "label": "RAM", "type": "text", "placeholder": "VD: 12GB"},
            {"name": "storage", "label": "Bộ nhớ", "type": "text", "placeholder": "VD: 256GB"},
            {"name": "camera", "label": "Camera", "type": "text", "placeholder": "VD: 50MP chính + 12MP góc rộng"},
            {"name": "battery", "label": "Pin", "type": "text", "placeholder": "VD: 5000mAh, Sạc nhanh 67W"},
            {"name": "os", "label": "Hệ điều hành", "type": "text", "placeholder": "VD: Android 14"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Điện thoại</h4>
<ul>
    <li><strong>Màn hình:</strong> {screen}</li>
    <li><strong>Chip xử lý:</strong> {cpu}</li>
    <li><strong>RAM:</strong> {ram}</li>
    <li><strong>Bộ nhớ:</strong> {storage}</li>
    <li><strong>Camera:</strong> {camera}</li>
    <li><strong>Pin & Sạc:</strong> {battery}</li>
    <li><strong>Hệ điều hành:</strong> {os}</li>
</ul>
        """
    },
    
    "Tablet": {
        "specs_fields": [
            {"name": "screen", "label": "Màn hình", "type": "text", "placeholder": "VD: 11\" IPS 60Hz"},
            {"name": "cpu", "label": "Chip", "type": "text", "placeholder": "VD: Apple M2"},
            {"name": "ram", "label": "RAM", "type": "text", "placeholder": "VD: 8GB"},
            {"name": "storage", "label": "Bộ nhớ", "type": "text", "placeholder": "VD: 128GB"},
            {"name": "battery", "label": "Pin", "type": "text", "placeholder": "VD: 28.6Wh"},
            {"name": "os", "label": "Hệ điều hành", "type": "text", "placeholder": "VD: iPadOS 17"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Tablet</h4>
<ul>
    <li><strong>Màn hình:</strong> {screen}</li>
    <li><strong>Chip xử lý:</strong> {cpu}</li>
    <li><strong>RAM:</strong> {ram}</li>
    <li><strong>Bộ nhớ:</strong> {storage}</li>
    <li><strong>Pin:</strong> {battery}</li>
    <li><strong>Hệ điều hành:</strong> {os}</li>
</ul>
        """
    },
    
    "Phụ kiện": {
        "specs_fields": [
            {"name": "type", "label": "Loại phụ kiện", "type": "text", "placeholder": "VD: Cáp sạc, Ốp lưng, Dán màn hình..."},
            {"name": "compatibility", "label": "Tương thích", "type": "text", "placeholder": "VD: iPhone 15 Series"},
            {"name": "material", "label": "Chất liệu", "type": "text", "placeholder": "VD: Silicone cao cấp"},
            {"name": "color", "label": "Màu sắc", "type": "text", "placeholder": "VD: Đen, Trắng, Xanh"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Phụ kiện</h4>
<ul>
    <li><strong>Loại:</strong> {type}</li>
    <li><strong>Tương thích:</strong> {compatibility}</li>
    <li><strong>Chất liệu:</strong> {material}</li>
    <li><strong>Màu sắc:</strong> {color}</li>
</ul>
        """
    },
    
    "Linh kiện": {
        "specs_fields": [
            {"name": "type", "label": "Loại linh kiện", "type": "select", "options": ["CPU", "RAM", "VGA", "Mainboard", "SSD", "HDD", "PSU", "Case", "Tản nhiệt", "Khác"]},
            {"name": "brand", "label": "Thương hiệu", "type": "text", "placeholder": "VD: ASUS, Gigabyte, MSI..."},
            {"name": "model", "label": "Model", "type": "text", "placeholder": "VD: RTX 4070 Ti"},
            {"name": "specs", "label": "Thông số", "type": "text", "placeholder": "VD: 12GB GDDR6X, 192-bit"},
            {"name": "warranty", "label": "Bảo hành", "type": "text", "placeholder": "VD: 36 tháng"},
        ],
        "description_template": """
<h4>Thông tin chi tiết Linh kiện</h4>
<ul>
    <li><strong>Loại:</strong> {type}</li>
    <li><strong>Thương hiệu:</strong> {brand}</li>
    <li><strong>Model:</strong> {model}</li>
    <li><strong>Thông số:</strong> {specs}</li>
    <li><strong>Bảo hành:</strong> {warranty}</li>
</ul>
        """
    },
}

def get_template_for_category(category_name):
    """
    Lấy mẫu thông số kỹ thuật cho một danh mục
    """
    return PRODUCT_TEMPLATES.get(category_name, {
        "specs_fields": [],
        "description_template": "<p>{description}</p>"
    })

def generate_description(category_name, specs_data):
    """
    Tạo mô tả HTML từ dữ liệu thông số kỹ thuật
    """
    template_info = get_template_for_category(category_name)
    template = template_info.get("description_template", "")
    
    # Xử lý các trường đặc biệt
    format_data = specs_data.copy()
    
    # Thêm text cho HDD nếu có
    if "hdd" in format_data and format_data["hdd"]:
        format_data["hdd_text"] = f" + {format_data['hdd']}"
    else:
        format_data["hdd_text"] = ""
    
    # Thêm text cho battery nếu có
    if "battery" in format_data and format_data["battery"]:
        format_data["battery_text"] = f"<li><strong>Pin:</strong> {format_data['battery']}</li>"
    else:
        format_data["battery_text"] = ""
    
    # Format tất cả các trường còn lại
    for key in format_data:
        if format_data[key] is None:
            format_data[key] = "Đang cập nhật"
    
    try:
        return template.format(**format_data)
    except KeyError as e:
        return f"<p>Lỗi template: Thiếu trường {e}</p>"
