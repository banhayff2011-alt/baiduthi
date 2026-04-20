from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
import os
import json
import threading
import urllib.error
import urllib.request
import webbrowser

try:
    from config import OPENAI_API_KEY as CONFIG_API_KEY
except ImportError:
    CONFIG_API_KEY = None

try:
    import tkinter as tk
    from tkinter import ttk
    LOI_TKINTER = ""
except ModuleNotFoundError as exc:
    tk = None
    ttk = None
    LOI_TKINTER = str(exc)

try:
    from PIL import Image, ImageTk
    CO_PILLOW = True
except ModuleNotFoundError:
    Image = None
    ImageTk = None
    CO_PILLOW = False


FONT_CHU = "Arial"
THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_ANH = THU_MUC_GOC / "assets" / "images"

# Language display mapping
LANGUAGE_DISPLAY_NAMES = {
    "vietnamese": "Tiếng Việt",
    "english": "English"
}

# Translation dictionaries
TRANSLATIONS = {
    "vietnamese": {
        # UI Labels
        "app_title": "Cẩm nang du lịch Thành phố Đà Nẵng",
        "navigation": "Điều hướng",
        "select_feature": "Chọn chức năng bằng chuột",
        "intro": "Giới thiệu",
        "overview": "Tổng quan",
        "explore": "Khám phá địa điểm",
        "itinerary": "Lịch trình du lịch",
        "food": "Ẩm thực",
        "experience": "Kinh nghiệm",
        "stats": "Thống kê",
        
        # Status messages
        "status_intro": "Đang hiển thị phần giới thiệu ứng dụng.",
        "status_overview": "Đang hiển thị thông tin tổng quan du lịch Thành phố Đà Nẵng.",
        "status_explore": "Đang ở chế độ khám phá địa điểm bằng chuột.",
        "status_itinerary": "Đang hiển thị lịch trình du lịch.",
        "status_food": "Đang hiển thị ẩm thực Đà Nẵng.",
        "status_experience": "Đang hiển thị các kinh nghiệm tham quan chi tiết.",
        "status_stats": "Đang hiển thị thống kê tổng hợp.",
        "status_ready": "Sẵn sàng trình bày sản phẩm dự thi.",
        "status_search": "Đã tìm kiếm với từ khóa: {0}",
        "status_show_all": "Đã xóa bộ lọc và hiển thị lại toàn bộ địa điểm.",
        "status_empty_search": "Đang hiển thị toàn bộ danh sách địa điểm.",
        "status_viewing": "Đang xem chi tiết: {0}",
        
        # Explore page
        "list_places": "Danh sách địa điểm",
        "search": "Tìm kiếm",
        "show_all": "Hiện tất cả",
        "places_found": "Tìm thấy {0} địa điểm phù hợp.",
        "no_places": "Không có địa điểm nào phù hợp với từ khóa.",
        "select_place": "Chọn một địa điểm",
        "info_here": "Thông tin sẽ hiển thị tại đây.",
        "note_explore": "Ghi chú: Trên đây là một số địa điểm du lịch nổi tiếng, còn rất nhiều địa điểm du lịch, khám phá tuyệt đẹp ở Đà Nẵng. Hệ thống sẽ tiếp tục cập nhật dữ liệu sau.",
        "hint_explore": "Nhấp vào địa điểm bên trái để xem thông tin chi tiết. Có thể tìm kiếm theo tên, loại hoặc hoạt động.",
        "demo_guide": "Chọn 'Khám phá địa điểm', sau đó nhấp vào từng địa điểm trong danh sách. Bạn cũng có thể thử tìm kiếm bằng ô tra cứu để cho thấy tính năng tương tác.",
        
        # Detail view
        "image_placeholder": "Ảnh minh họa sẽ hiển thị tại đây",
        "image_tip": "Mẹo: đặt ảnh vào thư mục assets/images để app tự nhận.",
        "address": "Địa chỉ",
        "description": "Mô tả",
        "hours": "Giờ mở cửa",
        "cost": "Chi phí tham khảo",
        "recommended_time": "Thời gian đề xuất",
        "highlights": "Hoạt động nổi bật",
        "suitable_for": "Phù hợp với",
        "youtube_video": "Video YouTube:",
        "attractiveness": "Mức hấp dẫn: {0}",
        "no_image": "Không có hình ảnh để hiển thị",
        "try_other": "Thử tìm từ khóa khác hoặc chọn lại địa điểm.",
        "no_illustration": "Chưa có ảnh minh họa\n\nThêm file:\n{0}",
        "expected_path": "Đường dẫn mong đợi: assets/images/{0}",
        "no_data": "Không có dữ liệu",
        "no_data_hint": "Hãy xóa bộ lọc hoặc nhập từ khóa khác để tiếp tục khám phá địa điểm.",
        
        # Stats page
        "quick_stats": "Thống kê nhanh",
        "total_places": "Tổng địa điểm",
        "five_stars": "Địa điểm 5 sao",
        "average_score": "Điểm trung bình",
        "place_groups": "Cơ cấu nhóm địa điểm",
        "culture_category": "Nhóm văn hóa - lịch sử",
        "eco_category": "Nhóm sinh thái - làng nghề",
        "sea_category": "Nhóm biển đảo - nghỉ dưỡng",
        "category_breakdown_title": "Phân loại nhóm chi tiết",
        "culture_group": "Văn hóa & lịch sử",
        "nature_group": "Thiên nhiên & sinh thái",
        "beach_group": "Biển & đảo",
        "entertainment_group": "Giải trí & tham quan",
        "landmark_group": "Công trình & ngắm cảnh",
        "market_group": "Chợ & mua sắm",
        "other_group": "Nhóm khác",
        "sea_group": "Địa điểm biển đảo",
        "high_rating_places": "Địa điểm phổ biến (4 sao+)",
        "chart_culture": "Văn hóa",
        "chart_eco": "Sinh thái",
        "chart_sea": "Biển đảo",
        
        # Overview page
        "location": "Vị trí",
        "highlights_general": "Điểm nổi bật",
        "best_time": "Thời điểm đẹp",
        "transport": "Phương tiện",
        "suggested_cost": "Chi phí gợi ý",
        "cultural_value": "Giá trị văn hóa",
        "friendly": "Thân thiện",
        "complete": "Đầy đủ",
        "friendly_desc": "Người dùng có thể nhấp chuột vào menu và địa điểm.",
        "complete_desc": "Dữ liệu gồm tổng quan, địa điểm, ẩm thực, kinh nghiệm và thống kê.",
        "intro_title": "Cẩm nang du lịch Thành phố Đà Nẵng",
        "intro_objective": "Mục tiêu sản phẩm",
        "demo_title": "Hướng dẫn demo",
        "overview_title": "Tổng quan du lịch Thành phố Đà Nẵng",
        "overview_desc": "Phần này tổng hợp thông tin nhanh để người xem nắm được bức tranh chung.",
        "itinerary_title": "Lịch trình du lịch",
        "itinerary_desc": "Gợi ý các lịch trình 1 ngày, 2 ngày và 3 ngày khi khám phá Đà Nẵng.",
        "itinerary_input_label": "Nhập số ngày bạn dự định lưu lại:",
        "itinerary_input_button": "Đề xuất lịch trình",
        "itinerary_invalid": "Vui lòng nhập số ngày hợp lệ.",
        "food_title": "Ẩm thực Đà Nẵng",
        "food_desc": "Gợi ý các món ăn tiêu biểu để phần giới thiệu du lịch có thêm màu sắc địa phương.",
        "experience_title": "Kinh nghiệm tham quan",
        "experience_desc": "Những lưu ý thực tế giúp chuyến đi Đà Nẵng an toàn, tiết kiệm và văn minh hơn.",
        "language": "Ngôn ngữ",
        "vietnamese": "Tiếng Việt",
        "english": "English",
        "weather_title": "Thời tiết hiện tại",
        "weather_suggestion_prefix": "Gợi ý:",
        "weather_refresh": "Cập nhật",
        "weather_fetching": "Đang cập nhật...",
        "weather_updated": "Cập nhật lúc {0}",
    },
    "english": {
        "weather_title": "Current Weather",
        "weather_suggestion_prefix": "Suggestion:",
        "weather_refresh": "Refresh",
        "weather_fetching": "Updating...",
        "weather_updated": "Updated at {0}",
        # UI Labels
        "app_title": "Da Nang Travel Guide",
        "navigation": "Navigation",
        "select_feature": "Select a feature using mouse",
        "intro": "Introduction",
        "overview": "Overview",
        "explore": "Explore Attractions",
        "itinerary": "Travel Itinerary",
        "food": "Cuisine",
        "experience": "Experience",
        "stats": "Statistics",
        
        # Status messages
        "status_intro": "Displaying application introduction.",
        "status_overview": "Displaying Da Nang travel overview information.",
        "status_explore": "In location exploration mode.",
        "status_itinerary": "Displaying travel itinerary.",
        "status_food": "Displaying Da Nang cuisine.",
        "status_experience": "Displaying detailed visit experiences.",
        "status_stats": "Displaying comprehensive statistics.",
        "status_ready": "Ready to present the product.",
        "status_search": "Searched with keyword: {0}",
        "status_show_all": "Filter removed and all locations displayed.",
        "status_empty_search": "Displaying all locations.",
        "status_viewing": "Viewing details: {0}",
        
        # Explore page
        "list_places": "List of Locations",
        "search": "Search",
        "show_all": "Show All",
        "places_found": "Found {0} matching locations.",
        "no_places": "No locations match your keyword.",
        "select_place": "Select a location",
        "info_here": "Information will be displayed here.",
        "note_explore": "Note: The above are some famous tourist attractions. There are many more wonderful places to explore in Da Nang. The system will continue to update data.",
        "hint_explore": "Click on a location on the left to view details. You can search by name, type, or activity.",
        "demo_guide": "Select 'Explore Attractions', then click on each location in the list. You can also try searching to demonstrate the interactive features.",
        
        # Detail view
        "image_placeholder": "Illustration will be displayed here",
        "image_tip": "Tip: Put images in assets/images folder for auto-recognition.",
        "address": "Address",
        "description": "Description",
        "hours": "Opening Hours",
        "cost": "Estimated Cost",
        "recommended_time": "Recommended Time",
        "highlights": "Highlights",
        "suitable_for": "Suitable For",
        "youtube_video": "YouTube Video:",
        "attractiveness": "Attractiveness: {0}",
        "no_image": "No image to display",
        "try_other": "Try another keyword or select a different location.",
        "no_illustration": "No illustration available\n\nAdd file:\n{0}",
        "expected_path": "Expected path: assets/images/{0}",
        "no_data": "No data",
        "no_data_hint": "Remove filter or enter another keyword to continue exploring.",
        
        # Stats page
        "quick_stats": "Quick Statistics",
        "total_places": "Total Locations",
        "five_stars": "5-Star Locations",
        "average_score": "Average Score",
        "place_groups": "Location Group Structure",
        "culture_category": "Culture - History Group",
        "eco_category": "Eco - Traditional Crafts Group",
        "sea_category": "Sea - Island - Resort Group",
        "category_breakdown_title": "Detailed group breakdown",
        "culture_group": "Culture & heritage",
        "nature_group": "Nature & eco",
        "beach_group": "Beach & island",
        "entertainment_group": "Entertainment & attractions",
        "landmark_group": "Landmarks & viewpoints",
        "market_group": "Market & shopping",
        "other_group": "Other",
        "sea_group": "Beach & Island locations",
        "high_rating_places": "Popular locations (4+ stars)",
        "chart_culture": "Culture",
        "chart_eco": "Ecology",
        "chart_sea": "Sea",
        
        # Overview page
        "location": "Location",
        "highlights_general": "Highlights",
        "best_time": "Best Time",
        "transport": "Transportation",
        "suggested_cost": "Suggested Budget",
        "cultural_value": "Cultural Value",
        "friendly": "User-friendly",
        "complete": "Complete",
        "friendly_desc": "Users can click on menu items and locations.",
        "complete_desc": "Data includes overview, locations, cuisine, experiences and statistics.",
        "intro_title": "Da Nang Travel Guide",
        "intro_objective": "Product Objective",
        "demo_title": "Demo Guide",
        "overview_title": "Da Nang Tourism Overview",
        "overview_desc": "This section summarizes quick information for a comprehensive understanding.",
        "itinerary_title": "Travel Itinerary",
        "itinerary_desc": "Suggested 1-day, 2-day, and 3-day itineraries for exploring Da Nang.",
        "itinerary_input_label": "Enter how many days you plan to stay:",
        "itinerary_input_button": "Suggest itinerary",
        "itinerary_invalid": "Please enter a valid number of days.",
        "food_title": "Da Nang Cuisine",
        "food_desc": "Suggested typical dishes to add local color to the travel introduction.",
        "experience_title": "Visit Experience",
        "experience_desc": "Practical tips to make your Da Nang trip safe, economical and courteous.",
        "language": "Language",
        "vietnamese": "Tiếng Việt",
        "english": "English",
    }
}


@dataclass
class DiaDiem:
    ten: str
    loai: str
    dia_chi: str
    mo_ta: str
    gio_mo_cua: str
    chi_phi: str
    thoi_gian_de_xuat: str
    hoat_dong_noi_bat: str
    phu_hop: str
    muc_do_noi_bat: int
    tep_anh: str
    link_youtube: str = ""

LOCATION_NAME_TRANSLATIONS = {
    "Phố cổ Hội An": "Hoi An Ancient Town",
    "Chùa Cầu": "Japanese Covered Bridge",
    "Hội quán Phúc Kiến": "Fujian Assembly Hall",
    "Làng gốm Thanh Hà": "Thanh Ha Pottery Village",
    "Làng rau Trà Quế": "Tra Que Vegetable Village",
    "Rừng dừa Bảy Mẫu": "Bay Mau Coconut Forest",
    "Biển An Bàng": "An Bang Beach",
    "Cù Lao Chàm": "Cu Lao Cham Island",
    "Công viên suối khoáng nóng Núi Thần Tài": "Nui Than Tai Hot Spring Park",
    "Đỉnh bàn cờ": "Chessboard Peak",
    "Đèo Hải Vân": "Hai Van Pass",
    "Hải đăng Tiên Sa": "Tien Sa Lighthouse",
    "Trạm Radar 29 (Mắt thần Đông Dương)": "Radar Station 29 (Indochina Eye)",
    "Cây đa ngàn năm tuổi": "Thousand-Year-Old Banyan Tree",
    "Bãi biển Mỹ Khê": "My Khe Beach",
    "Art in Paradise (Bảo tàng 3D)": "Art in Paradise 3D Museum",
    "Sun World Ba Na Hills ": "Sun World Ba Na Hills",
    "Công viên Châu Á (Asia Park)": "Asia Park (Sun World)",
    "Bờ đông sông Hàn": "East Bank of Han River",
    "Cầu Rồng": "Dragon Bridge",
    "Cầu Sông Hàn": "Han River Bridge",
    "Chợ Cồn": "Con Market",
    "Vinwonders Nam Hội An": "Vinwonders Nam Hoi An",
    "Thánh địa Mỹ Sơn": "My Son Sanctuary",
    "Cổng trời Đông Giang": "Dong Giang Heaven Gate",
    "Cầu Trần Thị Lý": "Tran Thi Ly Bridge",
    "Cầu Tình Yêu": "Love Bridge",
    "Chợ Hàn": "Han Market",
    "Chợ đêm Sơn Trà": "Son Tra Night Market",
}

ENGLISH_LOCATION_DATA = {
    "Phố cổ Hội An": {
        "loai": "Culture - History",
        "dia_chi": "Hoi An Ancient Town center, Da Nang",
        "mo_ta": "A famous old quarter known for its ancient architecture, colorful lanterns and special pedestrian streets.",
        "gio_mo_cua": "Open all day, best from 16:00 - 21:30",
        "chi_phi": "Ancient town admission ticket 80,000 - 120,000 VND",
        "thoi_gian_de_xuat": "Afternoon and evening",
        "hoat_dong_noi_bat": "Walking, photography, visiting old houses, admiring lanterns",
        "phu_hop": "Students, families, culture-loving travelers",
    },
    "Chùa Cầu": {
        "loai": "Culture - History",
        "dia_chi": "Nguyen Thi Minh Khai Street, Hoi An, Da Nang",
        "mo_ta": "An iconic bridge in Hoi An with historic value and unique architecture.",
        "gio_mo_cua": "07:00 - 21:00",
        "chi_phi": "Usually included in ancient town tickets",
        "thoi_gian_de_xuat": "Early morning or evening",
        "hoat_dong_noi_bat": "Listening to history, taking souvenir photos",
        "phu_hop": "History enthusiasts and architecture lovers",
    },
    "Hội quán Phúc Kiến": {
        "loai": "Culture - Spiritual",
        "dia_chi": "46 Tran Phu, Hoi An, Da Nang",
        "mo_ta": "A prominent spiritual building with a beautiful triple gate, rich decorations and a solemn atmosphere.",
        "gio_mo_cua": "07:00 - 17:00",
        "chi_phi": "Usually included in ancient town tickets",
        "thoi_gian_de_xuat": "Morning",
        "hoat_dong_noi_bat": "Visiting architecture, learning about Chinese-Vietnamese culture",
        "phu_hop": "Students, history learners, photography travelers",
    },
    "Làng gốm Thanh Hà": {
        "loai": "Traditional craft village",
        "dia_chi": "Thanh Ha, Hoi An, Da Nang",
        "mo_ta": "A long-standing pottery village where visitors can watch artisans shaping ceramics and try making pottery by hand.",
        "gio_mo_cua": "08:00 - 17:30",
        "chi_phi": "Around 35,000 VND per person",
        "thoi_gian_de_xuat": "Morning or early afternoon",
        "hoat_dong_noi_bat": "Watching pottery making, molding products, buying souvenirs",
        "phu_hop": "Students, families, experiential groups",
    },
    "Làng rau Trà Quế": {
        "loai": "Eco - Craft village",
        "dia_chi": "Cam Ha, Hoi An, Da Nang",
        "mo_ta": "A famous organic vegetable village with green scenery and one-day farmer experiences.",
        "gio_mo_cua": "07:00 - 17:00",
        "chi_phi": "From 30,000 VND depending on activity",
        "thoi_gian_de_xuat": "Morning",
        "hoat_dong_noi_bat": "Watering vegetables, farming activities, learning organic gardening",
        "phu_hop": "Students, families, nature lovers",
    },
    "Rừng dừa Bảy Mẫu": {
        "loai": "Water eco-tourism",
        "dia_chi": "Cam Thanh, Hoi An, Da Nang",
        "mo_ta": "A famous eco-tourism area with basket boats, coconut groves and lively folk performances.",
        "gio_mo_cua": "07:30 - 17:00",
        "chi_phi": "About 100,000 - 150,000 VND per person",
        "thoi_gian_de_xuat": "Morning or late afternoon",
        "hoat_dong_noi_bat": "Basket boat rides, watching boat performances, learning river life",
        "phu_hop": "Friends groups, families, outdoor activity lovers",
    },
    "Biển An Bàng": {
        "loai": "Beach resort",
        "dia_chi": "Cam An, Hoi An, Da Nang",
        "mo_ta": "A beautiful beach with soft sand, gentle waves and many seafood restaurants near the shore.",
        "gio_mo_cua": "All day",
        "chi_phi": "Free beach access",
        "thoi_gian_de_xuat": "Early morning or late afternoon",
        "hoat_dong_noi_bat": "Swimming, sunset watching, seafood dining",
        "phu_hop": "Families, friends, leisure travelers",
    },
    "Cù Lao Chàm": {
        "loai": "Island - Conservation",
        "dia_chi": "Tan Hiep island commune, Hoi An, Da Nang",
        "mo_ta": "A group of islands famous for clear water, diverse ecosystems and island exploration activities.",
        "gio_mo_cua": "Usually day trips from 07:30 - 15:30",
        "chi_phi": "Day tours usually start from 350,000 VND",
        "thoi_gian_de_xuat": "Summer and calm sea days",
        "hoat_dong_noi_bat": "Boat rides, swimming, snorkeling, visiting marine museum",
        "phu_hop": "Students, nature enthusiasts, explorers",
    },
    "Công viên suối khoáng nóng Núi Thần Tài": {
        "loai": "Hot spring resort",
        "dia_chi": "Hoa Phu commune, Hoa Vang district, about 25–30 km from Da Nang city center",
        "mo_ta": "Located in Ba Na - Nui Chua Nature Reserve with cool forest mountain scenery.",
        "gio_mo_cua": "About 08:30 - 17:30 daily",
        "chi_phi": "Entrance tickets from 200,000 VND and up",
        "thoi_gian_de_xuat": "Summer and calm sea days",
        "hoat_dong_noi_bat": "Soaking in mineral springs, relaxing in pools, enjoying spa services",
        "phu_hop": "Families, friends, resort lovers",
    },
    "Đỉnh bàn cờ": {
        "loai": "Scenic viewpoint",
        "dia_chi": "Located on Son Tra Peninsula - Son Tra District, Da Nang",
        "mo_ta": "The highest point of the peninsula (about 700 m), famous for the statue of a chess-playing sage.",
        "gio_mo_cua": "Open all year round",
        "chi_phi": "Free entrance",
        "thoi_gian_de_xuat": "Early morning or late afternoon to avoid strong sun",
        "hoat_dong_noi_bat": "Cloud viewing, enjoying cool air, sunrise/sunset photography",
        "phu_hop": "Families, friends, scenery and photography lovers",
    },
    "Đèo Hải Vân": {
        "loai": "Scenic viewpoint",
        "dia_chi": "Hai Van Pass is one of Vietnam's most beautiful and famous mountain passes, located on the Bach Ma range connecting Da Nang and Thua Thien Hue.",
        "mo_ta": "The winding terrain has mountains on one side and the sea on the other, known as 'The Most Majestic Pass in the Land'.",
        "gio_mo_cua": "Open all year round",
        "chi_phi": "Free entrance",
        "thoi_gian_de_xuat": "Early morning",
        "hoat_dong_noi_bat": "Viewing the blue sea and white sand, photography at scenic stops, enjoying fresh mountain air",
        "phu_hop": "Families, friends, scenic and photography lovers",
    },
    "Hải đăng Tiên Sa": {
        "loai": "Scenic viewpoint",
        "dia_chi": "Tien Sa Lighthouse is located on Son Tra Peninsula, about 10 km from Da Nang city center.",
        "mo_ta": "Tien Sa Lighthouse offers panoramic views of the city and the East Sea. Built in 1901, it remains operational and is a popular tourist spot.",
        "gio_mo_cua": "Open all year round",
        "chi_phi": "Free entrance",
        "thoi_gian_de_xuat": "Before sunset for the best city and sea views",
        "hoat_dong_noi_bat": "Visiting a historic lighthouse, watching sunrise and sunset",
        "phu_hop": "Families, friends, sea and landscape lovers",
    },
    "Trạm Radar 29 (Mắt thần Đông Dương)": {
        "loai": "Scenic viewpoint",
        "dia_chi": "Located on Son Tra Peninsula",
        "mo_ta": "Located on the high mountain area, with panoramic views of the East Sea and Da Nang city. Radar Station 29 is a popular scenic viewpoint on Son Tra Peninsula.",
        "gio_mo_cua": "Open all year round",
        "chi_phi": "Free entrance",
        "thoi_gian_de_xuat": "Sunrise for the best views of the East Sea",
        "hoat_dong_noi_bat": "Enjoying 360-degree views, photography, sunrise and sunset",
        "phu_hop": "Families, friends, campers, nature and photography lovers",
    },
    "Cây đa ngàn năm tuổi": {
        "loai": "Scenic viewpoint",
        "dia_chi": "Located on Son Tra Peninsula",
        "mo_ta": "The thousand-year-old banyan tree refers to ancient Ficus trees that are hundreds or thousands of years old. In Vietnam they carry historical, cultural and spiritual value.",
        "gio_mo_cua": "Open all year round",
        "chi_phi": "Free entrance",
        "thoi_gian_de_xuat": "Before sunset for magical light and cool air",
        "hoat_dong_noi_bat": "Sightseeing, photography, enjoying fresh air, reflecting on history and spirituality",
        "phu_hop": "Families, friends, plant and nature lovers",
    },
    "Bãi biển Mỹ Khê": {
        "loai": "Scenic viewing, beach bathing",
        "dia_chi": "Located in Son Tra and Ngu Hanh Son districts, Da Nang City",
        "mo_ta": "My Khe Beach is famous for its white sand and clear blue water. It is ideal for swimming, water sports and relaxation.",
        "gio_mo_cua": "Open all year round, especially pleasant in summer.",
        "chi_phi": "Food costs vary by restaurant, usually from 100,000 VND and up.",
        "thoi_gian_de_xuat": "Before sunset for beautiful light and pleasant air",
        "hoat_dong_noi_bat": "Swimming, relaxing, seaside dining, water sports such as surfing and kayaking, sunrise and sunset watching",
        "phu_hop": "Families, friends, water sports lovers, leisure and photography enthusiasts",
    },
    "Art in Paradise (Bảo tàng 3D)": {
        "loai": "Scenic viewing, art experience",
        "dia_chi": "Son Tra District, Da Nang",
        "mo_ta": "Art in Paradise 3D Museum displays vivid 3D artworks that allow visitors to interact and take creative photos.",
        "gio_mo_cua": "08:30 - 18:00 daily",
        "chi_phi": "Entrance tickets usually start from 100,000 VND.",
        "thoi_gian_de_xuat": "Any time of day is suitable for visiting.",
        "hoat_dong_noi_bat": "Photography, exploring interactive 3D art",
        "phu_hop": "Families, friends, art and photography lovers",
    },
    "Sun World Ba Na Hills ": {
        "loai": "Scenic viewing, tourism, dining, entertainment",
        "dia_chi": "Located in Hoa Vang district, about 25 km from Da Nang center",
        "mo_ta": "Sun World Ba Na Hills is a famous resort area with the world's longest cable car, flower gardens, amusement park and unique architecture.",
        "gio_mo_cua": "Open all year round but best during the dry season (February to August). Closed at 22:00.",
        "chi_phi": "Entrance tickets usually start from 700,000 VND.",
        "thoi_gian_de_xuat": "Morning or afternoon to avoid crowds and to get good light for photos.",
        "hoat_dong_noi_bat": "Sightseeing, photography, rides, dining",
        "phu_hop": "Families, friends, explorers, photo lovers",
    },
    "Công viên Châu Á (Asia Park)": {
        "loai": "Scenic viewing, tourism, dining, entertainment, cultural experience",
        "dia_chi": "Near Da Nang city center, on the west bank of the Han River",
        "mo_ta": "Asia Park is a large amusement park with exciting rides, dining zones and cultural activities.",
        "gio_mo_cua": "15:00 - 22:00 daily",
        "chi_phi": "Admission usually starts from 400,000 VND.",
        "thoi_gian_de_xuat": "Morning or afternoon to avoid crowds and to get good photo lighting.",
        "hoat_dong_noi_bat": "Sightseeing, rides, dining, cultural exploration",
        "phu_hop": "Families, friends, entertainment lovers, culture fans",
    },
    "Bờ đông sông Hàn": {
        "loai": "Sightseeing, dining, culture, shopping",
        "dia_chi": "Located on the east bank of the Han River",
        "mo_ta": "A lively area with many famous bridges, restaurants, cafés and souvenir shops along the Han River.",
        "gio_mo_cua": "Open all year round. The evening is especially pleasant for river views.",
        "chi_phi": "Depends on services chosen, usually from 100,000 VND for dining and entertainment.",
        "thoi_gian_de_xuat": "Any time of day is suitable for visiting.",
        "hoat_dong_noi_bat": "Sightseeing, photography, dining, cultural activities, shopping",
        "phu_hop": "Families, friends, couples, food and entertainment lovers",
    },
    "Cầu Rồng": {
        "loai": "Landmark",
        "dia_chi": "Starting from the east bank of the Han River, connecting the city center with Son Tra Peninsula",
        "mo_ta": "A symbol of Da Nang's growth, shaped like a dragon facing the sea and representing the city's aspirations.",
        "gio_mo_cua": "Open all year round.",
        "chi_phi": "No cost for visiting Dragon Bridge.",
        "thoi_gian_de_xuat": "Any time of day is suitable for visiting.",
        "hoat_dong_noi_bat": "Sightseeing, photography, watching the dragon breathe fire and water on weekends or holidays.",
        "phu_hop": "Families, friends, cool-weather seekers, food and entertainment fans",
    },
    "Cầu Sông Hàn": {
        "loai": "Landmark",
        "dia_chi": "Starting from the east bank of the Han River, connecting the city center with Son Tra Peninsula",
        "mo_ta": "It is the first swing bridge designed and built entirely by Vietnamese engineers and workers. A symbol of Da Nang's development and pride.",
        "gio_mo_cua": "Open all year round.",
        "chi_phi": "No cost for visiting Han River Bridge.",
        "thoi_gian_de_xuat": "Any time of day is suitable for visiting.",
        "hoat_dong_noi_bat": "Sightseeing, photography, possibly watching the bridge rotate at night.",
        "phu_hop": "Families, friends, cool-weather seekers, food and entertainment fans",
    },
    "Chợ Cồn": {
        "loai": "Market",
        "dia_chi": "Located in the city center, easily accessible from many areas",
        "mo_ta": "A bustling market with a wide variety of goods from food and clothes to souvenirs. Visitors can enjoy local specialties in a lively shopping atmosphere.",
        "gio_mo_cua": "06:00 - 22:00 daily",
        "chi_phi": "No cost to visit Con Market.",
        "thoi_gian_de_xuat": "Any time of day during market hours.",
        "hoat_dong_noi_bat": "Sightseeing, shopping, tasting local food.",
        "phu_hop": "Families, friends, individuals",
    },
    "Vinwonders Nam Hội An": {
        "loai": "Theme park",
        "dia_chi": "Located in South Hoi An, about 30 km from Da Nang city center, accessible by bus or taxi",
        "mo_ta": "A major attraction for tourism, exploration and entertainment, with many rides, activities and a diverse dining area.",
        "gio_mo_cua": "Open all year round.",
        "chi_phi": "Entrance tickets usually start from 500,000 VND.",
        "thoi_gian_de_xuat": "09:00 - 19:00 daily",
        "hoat_dong_noi_bat": "Sightseeing, photography, shopping, dining and exploring regional Vietnamese culture.",
        "phu_hop": "Families, friends, individuals",
    },
    "Thánh địa Mỹ Sơn": {
        "loai": "Historical site",
        "dia_chi": "Located in My Son village, Thu Bon commune, Da Nang city",
        "mo_ta": "An ancient Champa temple complex with distinctive historical and cultural value. Visitors can learn about Champa civilization and admire unique temple architecture.",
        "gio_mo_cua": "Open all year round.",
        "chi_phi": "Entrance tickets usually start from 100,000 VND.",
        "thoi_gian_de_xuat": "06:00 - 17:00 daily",
        "hoat_dong_noi_bat": "Sightseeing, photography, learning history and culture, exploring temple architecture.",
        "phu_hop": "Families, friends, individuals",
    },
    "Cổng trời Đông Giang": {
        "loai": "Eco-tourism",
        "dia_chi": "Dong Giang, Da Nang",
        "mo_ta": "Dong Giang Heaven Gate eco-tourism area is currently one of Da Nang's most famous destinations. Visitors immerse themselves in nature and experience Co Tu cultural life.",
        "gio_mo_cua": "Open all year round.",
        "chi_phi": "Admission usually starts from 300,000 VND.",
        "thoi_gian_de_xuat": "07:00 - 22:00 daily",
        "hoat_dong_noi_bat": "Sightseeing, photography, learning local culture, enjoying activities like canoeing and cable car rides.",
        "phu_hop": "Families, friends, individuals",
    },
}


def khoi_tao_du_lieu():
    return [
        DiaDiem(
            "Phố cổ Hội An",
            "Văn hóa - lịch sử",
            "Trung tâm phố cổ Hội An, Đà Nẵng",
            "Khu phố cổ nổi tiếng với kiến trúc cổ, đèn lồng rực rỡ và không gian đi bộ đặc trưng.",
            "Cả ngày, đẹp nhất từ 16:00 - 21:30",
            "Vé tham quan phố cổ từ 80.000 - 120.000 đồng",
            "Buổi chiều và buổi tối",
            "Đi bộ, chụp ảnh, tham quan nhà cổ, ngắm đèn lồng",
            "Học sinh, gia đình, du khách yêu văn hóa",
            5,
            "pho-co-hoi-an.png",
            "https://www.youtube.com/watch?v=9nYDcx31DlU",
        ),
        DiaDiem(
            "Chùa Cầu",
            "Văn hóa - lịch sử",
            "Đường Nguyễn Thị Minh Khai, Hội An, Đà Nẵng",
            "Công trình biểu tượng của Hội An, nổi bật với giá trị lịch sử và kiến trúc độc đáo.",
            "07:00 - 21:00",
            "Thường nằm trong tuyến vé phố cổ",
            "Buổi sáng sớm hoặc buổi tối",
            "Nghe giới thiệu lịch sử, chụp ảnh lưu niệm",
            "Người thích tìm hiểu lịch sử và kiến trúc",
            5,
            "chua-cau.png",
            "https://youtu.be/5yg10ueG5FQ",
        ),
        DiaDiem(
            "Hội quán Phúc Kiến",
            "Văn hóa - tâm linh",
            "46 Trần Phú, Hội An, Đà Nẵng",
            "Công trình tâm linh nổi bật với cổng tam quan đẹp, nhiều hoa văn và không gian trang nghiêm.",
            "07:00 - 17:00",
            "Thường nằm trong tuyến vé phố cổ",
            "Buổi sáng",
            "Tham quan kiến trúc, tìm hiểu văn hóa Hoa kiều",
            "Học sinh học lịch sử, du khách yêu chụp ảnh",
            4,
            "hoi-quan-phuc-kien.png",
            "https://www.youtube.com/watch?v=HJWq-FV54es&pp=ygUYSOG7mWkgcXXDoW4gUGjDumMgS2nhur9u",
        ),
        DiaDiem(
            "Làng gốm Thanh Hà",
            "Làng nghề truyền thống",
            "Thanh Hà, Hội An, Đà Nẵng",
            "Làng nghề làm gốm lâu đời, nơi du khách có thể xem nghệ nhân tạo sản phẩm và tự tay nặn gốm.",
            "08:00 - 17:30",
            "Khoảng 35.000 đồng/người",
            "Buổi sáng hoặc đầu giờ chiều",
            "Xem làm gốm, nặn thử sản phẩm, mua quà lưu niệm",
            "Học sinh, gia đình, nhóm trải nghiệm",
            4,
            "lang-gom-thanh-ha.png",
            "https://www.youtube.com/watch?v=GWN-jDhTRlM&pp=ygUVTMOgbmcgZ-G7kW0gVGhhbmggSMOg",
        ),
        DiaDiem(
            "Làng rau Trà Quế",
            "Sinh thái - làng nghề",
            "Cẩm Hà, Hội An, Đà Nẵng",
            "Làng rau sạch nổi tiếng với không gian xanh mát và các hoạt động làm nông dân một ngày.",
            "07:00 - 17:00",
            "Từ 30.000 đồng trở lên tùy hoạt động",
            "Buổi sáng",
            "Tưới rau, cuốc đất, học cách trồng rau hữu cơ",
            "Học sinh, gia đình, người thích trải nghiệm xanh",
            4,
            "lang-rau-tra-que.png",
            "https://www.youtube.com/watch?v=PZUC2CynyW8&pp=ygUUTMOgbmcgcmF1IFRyw6AgUXXhur8%3D",
        ),
        DiaDiem(
            "Rừng dừa Bảy Mẫu",
            "Sinh thái sông nước",
            "Cẩm Thanh, Hội An, Đà Nẵng",
            "Khu du lịch sinh thái nổi tiếng với thuyền thúng, rừng dừa nước và các tiết mục dân gian vui nhộn.",
            "07:30 - 17:00",
            "Khoảng 100.000 - 150.000 đồng/người",
            "Buổi sáng hoặc xẩm chiều",
            "Đi thuyền thúng, xem quay thúng, tìm hiểu đời sống sông nước",
            "Nhóm bạn, gia đình, du khách thích hoạt động ngoài trời",
            4,
            "rung-dua-bay-mau.png",
            "https://www.youtube.com/watch?v=FGEUpvyZmN0&pp=ygUYUuG7q25nIGThu6thIELhuqN5IE3huqt1",
        ),
        DiaDiem(
            "Biển An Bàng",
            "Biển nghỉ dưỡng",
            "Cẩm An, Hội An, Đà Nẵng",
            "Bãi biển đẹp với cát mịn, sóng êm và nhiều quán ăn hải sản gần bờ biển.",
            "Cả ngày",
            "Không thu vé vào bãi biển",
            "Sáng sớm hoặc chiều muộn",
            "Tắm biển, ngắm hoàng hôn, thưởng thức hải sản",
            "Gia đình, nhóm bạn, người thích nghỉ dưỡng",
            4,
            "bien-an-bang.png",
            "https://www.youtube.com/watch?v=TU9_1cOuslU&pp=ygUPQmnhu4NuIEFuIELDoG5n",
        ),
        DiaDiem(
            "Cù Lao Chàm",
            "Biển đảo - bảo tồn",
            "Xã đảo Tân Hiệp, Hội An, Đà Nẵng",
            "Cụm đảo nổi tiếng với biển trong, hệ sinh thái đa dạng và các hoạt động khám phá biển đảo.",
            "Thường đi trong ngày từ 07:30 - 15:30",
            "Tour trong ngày thường từ 350.000 đồng trở lên",
            "Mùa hè, những ngày biển yên",
            "Đi canô, tắm biển, lặn ngắm san hô, tham quan bảo tàng biển",
            "Học sinh, du khách yêu thiên nhiên và khám phá",
            5,
            "cu-lao-cham.png",
            "https://www.youtube.com/watch?v=vPXrBuUN-Lw&pp=ygUNQ8O5IExhbyBDaMOgbQ%3D%3D",
        ),
        DiaDiem(
            "Công viên suối khoáng nóng Núi Thần Tài",
            "Suối khoáng nóng - nghỉ dưỡng",
            "Xã Hòa Phú, huyện Hòa Vang, cách trung tâm Đà Nẵng khoảng 25–30 km",
            "Nằm trong khu bảo tồn thiên nhiên Bà Nà – Núi Chúa, không gian núi rừng mát mẻ",
            "Khoảng 8h30 – 17h30 hằng ngày",
            "Vé vào cổng từ 200.000 đồng trở lên",
            "Mùa hè, những ngày biển yên",
            "Tắm suối khoáng nóng, thư giãn tại hồ bơi, trải nghiệm dịch vụ spa",
            "Gia đình, nhóm bạn, người thích nghỉ dưỡng",
            5,
            "nui-than-tai.png",
            "https://www.youtube.com/watch?v=StDnYfS8N3k&pp=ygUxQ8O0bmcgdmnDqm4gc3Xhu5FpIGtob8OhbmcgbsOzbmcgTsO6aSBUaOG6p24gVMOgaQ%3D%3D",
        ),
        DiaDiem(
            "Đỉnh bàn cờ",
            "Ngắm cảnh",
            "Nằm trên Bán đảo Sơn Trà - Thuộc quận Sơn Trà, TP Đà Nẵng",
            "Là điểm cao nhất của bán đảo (khoảng 700 m). Nổi tiếng với bức tượng tiên ông ngồi đánh cờ",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí",
            "Thời gian lý tưởng là sáng sớm hoặc chiều muộn để tránh nắng gắt",
            "Ngắm mây, tận hưởng không khí mát mẻ. Ngắm bình minh hoặc hoàng hôn. Check-in với tượng tiên và background thành phố",
            "Gia đình, nhóm bạn, người thích phong cảnh và chụp ảnh",
            5,
            "dinh-ban-co.png",
            "https://www.youtube.com/watch?v=PmO7-jd1-PY&pp=ygURxJDhu4luaCBiw6BuIGPhu50%3D",
        ),
        DiaDiem(
            "Đèo Hải Vân",
            "Ngắm cảnh",
            "Đèo Hải Vân là một trong những cung đường đèo đẹp và nổi tiếng nhất Việt Nam, nằm trên dãy núi Bạch Mã, nối liền Đà Nẵng và Thừa Thiên Huế.",
            "Địa hình uốn lượn quanh co, một bên là núi, một bên là biển. Được mệnh danh là “Thiên hạ đệ nhất hùng quan” (cửa ải hùng vĩ nhất)",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí",
            "Thời gian lý tưởng là sáng sớm",
            "Nhìn xuống thấy biển xanh, bãi cát trắng tuyệt đẹp. Check-in với biển và núi làm background. Có thể dừng chân tại các điểm dừng để chụp ảnh và tận hưởng không khí trong lành của đèo.",
            "Gia đình, nhóm bạn, người thích phong cảnh và chụp ảnh",
            4,
            "deo-hai-van.png",
            "https://www.youtube.com/watch?v=DmxDaY-Jbws&pp=ygUXxJDDqG8gSOG6o2kgVsOibiByZXZpZXc%3D",
        ),
        DiaDiem(
            "Hải đăng Tiên Sa",
            "Ngắm cảnh",
            "Hải đăng Tiên Sa nằm trên bán đảo Sơn Trà, cách trung tâm Đà Nẵng khoảng 10 km.",
            "Hải đăng Tiên Sa là điểm cao, từ đây có thể nhìn toàn cảnh thành phố và biển Đông. Được xây dựng từ năm 1901, hải đăng vẫn hoạt động và là điểm tham quan nổi tiếng.",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí",
            "Thời gian lý tưởng trước khi mặt trời lặn để ngắm cảnh thành phố và biển đẹp nhất",
            "Là một trong những hải đăng cổ và đẹp nhất Việt Nam. Chiều cao khoảng 15–16m. Ngắm bình minh và hoàng hôn rất đẹp",
            "Gia đình, nhóm bạn, người thích phong cảnh, thích biển và chụp ảnh",
            4,
            "hai-dang-tien-sa.png",
            "https://www.youtube.com/watch?v=wKBeivjc4Io&pp=ygUcSOG6o2kgxJHEg25nIFRpw6puIFNhIHJldmlldw%3D%3D",
        ),
        DiaDiem(
            "Trạm Radar 29 (Mắt thần Đông Dương)",
            "Ngắm cảnh",
            "Nằm trên Bán đảo Sơn Trà",
            "Thuộc vùng núi cao, có tầm nhìn bao quát biển Đông và thành phố Đà Nẵng. Trạm Radar 29 là một trong những điểm ngắm cảnh nổi tiếng trên bán đảo Sơn Trà, được nhiều du khách yêu thích.",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí",
            "Thời gian lý tưởng bình minh để có thể ngắm cảnh mặt trời mọc trên biển Đông",
            "Bao quát khu vực rộng lớn của Đông Dương với tầm nhìn 360 độ vì vậy được ví như “con mắt thần” quan sát toàn vùng. Ngắm bình minh và hoàng hôn rất đẹp",
            "Gia đình, nhóm bạn, cắm trại, thích thiên nhiên và chụp ảnh",
            4,
            "tram-radar-29.png",
            "https://www.youtube.com/watch?v=HaJOKjkc7Qc&pp=ygU0cmV2aWV3IFRy4bqhbSBSYWRhciAyOSAoTeG6r3QgdGjhuqduIMSQw7RuZyBExrDGoW5nKQ%3D%3D",
        ),
        DiaDiem(
            "Cây đa ngàn năm tuổi",
            "Ngắm cảnh",
            "Nằm trên Bán đảo Sơn Trà",
            "Cây đa ngàn năm là cách gọi chung những cây đa (thuộc loài Ficus benghalensis hoặc các loài họ sung) có tuổi đời rất lâu, thường từ vài trăm đến hàng nghìn năm. Ở Việt Nam, những cây này không chỉ là thực vật mà còn mang giá trị lịch sử, văn hóa và tâm linh sâu sắc.",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí",
            "Thời gian lý tưởng trước khi mặt trời lặn vì ánh sáng lúc này sẽ tạo nên khung cảnh huyền ảo, rất thích hợp để chụp ảnh và tận hưởng không khí trong lành của bán đảo Sơn Trà.",
            "Ngắm cảnh, chụp hình, tận hưởng không khí, mang ý nghĩa tâm linh và lịch sử sâu sắc.",
            "Gia đình, nhóm bạn, người yêu thích thực vật, thiên nhiên",
            4,
            "cay-da-ngan-nam.png",
            "https://www.youtube.com/watch?v=7s4u0tCXgjI&pp=ygUhcmV2aWV3IEPDonkgxJFhIG5nw6BuIG7Eg20gdHXhu5Vp",
        ),
        DiaDiem(
            "Bãi biển Mỹ Khê",
            "Ngắm cảnh, tắm biển",
            "Nằm ở quận Sơn Trà và Ngũ Hành Sơn, TP Đà Nẵng",
            "Bãi biển Mỹ Khê nổi tiếng với bãi cát trắng mịn và nước biển trong xanh. Đây là điểm đến lý tưởng để tắm biển, tham gia các hoạt động thể thao dưới nước và thư giãn.",
            "Khách du lịch có thể tham quan quanh năm, đặc biệt là vào mùa hè.",
            "Chi phí ăn uống tùy vào nhà hàng lựa chọn, thường từ 100.000 đồng trở lên.",
            "Thời gian lý tưởng trước khi mặt trời lặn vì ánh sáng lúc này sẽ tạo nên khung cảnh huyền ảo, rất thích hợp để chụp ảnh và tận hưởng không khí trong lành của bán đảo Sơn Trà.",
            "Tắm biển, nghỉ dưỡng. Dạo biển, ăn hải sản gần bờ. Chơi thể thao dưới nước như lướt ván, chèo thuyền kayak. Ngắm bình minh và hoàng hôn rất đẹp",
            "Gia đình, nhóm bạn, đam mê các bộ môn thể thao dưới nước, người thích nghỉ dưỡng và chụp ảnh",
            4,
            "bai-bien-my-khe.png",
            "https://www.youtube.com/watch?v=MKEccdIacUQ&pp=ygUccmV2aWV3IELDo2kgYmnhu4NuIE3hu7kgS2jDqg%3D%3D",
        ),
        DiaDiem(
            "Art in Paradise (Bảo tàng 3D)",
            "Ngắm cảnh, trải nghiệm nghệ thuật",
            "Quận Sơn Trà, Đà Nẵng",
            "Bảo tàng 3D Art in Paradise là nơi trưng bày các tác phẩm nghệ thuật 3D sống động, tạo cơ hội cho du khách tương tác và chụp ảnh sáng tạo.",
            "08:30 - 18:00 hằng ngày",
            "Chi phí vào cửa thường từ 100.000 đồng trở lên.",
            "Thời điểm nào trong ngày cũng thích hợp để tham quan.",
            "Chụp ảnh, tham quan, trải nghiệm nghệ thuật 3D.",
            "Gia đình, nhóm bạn, người yêu thích nghệ thuật và chụp ảnh",
            5,
            "art-in-paradise.png",
            "https://www.youtube.com/watch?v=40l2JjcMEow&pp=ygUncmV2aWV3IEFydCBpbiBQYXJhZGlzZSAoQuG6o28gdMOgbmcgM0Qp",
        ),
        DiaDiem(
            "Sun World Ba Na Hills ",
            "Ngắm cảnh, du lịch, thưởng thức ẩm thực, trò chơi giải trí",
            "Thuộc huyện Hòa Vang, cách trung tâm Đà Nẵng ~25 km",
            "Sun World Ba Na Hills là khu du lịch nổi tiếng với cáp treo dài nhất thế giới, vườn hoa, khu vui chơi và kiến trúc độc đáo.",
            "Khách du lịch có thể tham quan quanh năm. Tuy nhiên, thời điểm lý tưởng là vào mùa khô (tháng 2 đến tháng 8) để tránh mưa và có trải nghiệm tốt nhất. Và đóng cửa lúc 22:00",
            "Chi phí vào cửa thường từ 700.000 đồng trở lên.",
            "Thời gian lý tưởng là buổi sáng hoặc buổi chiều để tránh đông khách và có ánh sáng tốt cho chụp ảnh.",
            "Tham quan, chụp ảnh, trải nghiệm các trò chơi và thưởng thức ẩm thực.",
            "Gia đình, nhóm bạn, thích khám phá, người yêu thích cảnh đẹp và chụp ảnh",
            5,
            "ba-na-hills.png",
            "https://www.youtube.com/watch?v=VytjN7RGCb4",
        ),
        DiaDiem(
            "Công viên Châu Á (Asia Park)",
            "Ngắm cảnh, du lịch, thưởng thức ẩm thực, trò chơi giải trí, tận hưởng văn hóa",
            "Gần trung tâm Đà Nẵng, bên bờ tây sông Hàn",
            "Công viên Châu Á (Asia Park) là khu vui chơi giải trí lớn với nhiều trò chơi hấp dẫn, khu ẩm thực và các hoạt động văn hóa.",
            "15:00 - 22:00 hằng ngày",
            "Chi phí vào cửa thường từ 400.000 đồng trở lên.",
            "Thời gian lý tưởng là buổi sáng hoặc buổi chiều để tránh đông khách và có ánh sáng tốt cho chụp ảnh.",
            "Tham quan, chụp ảnh, trải nghiệm các trò chơi, thưởng thức ẩm thực, khám phá văn hóa các nước khu vực châu Á ngay chính tại Việt Nam.",
            "Gia đình, nhóm bạn, thích các trò chơi giải trí, người yêu thích văn hóa",
            5,
            "asia-park.png",
            "https://www.youtube.com/watch?v=Tog5bmzGxDY&pp=ygUncmV2aWV3IEPDtG5nIHZpw6puIENow6J1IMOBIChBc2lhIFBhcmsp",
        ),
        DiaDiem(
            "Bờ đông sông Hàn",
            "Ngắm nhìn sông Hàn, các cây cầu nổi tiếng, thưởng thức ẩm thực, văn hóa, shopping,...",
            "Nằm tại bờ đông sông Hàn",
            "Nhiều cây cầu nổi tiếng như Cầu Rồng, Cầu Trần Thị Lý, Cầu Sông Hàn. Cùng nhiều biểu tượng đẹp như cầu Tình yêu, Cá chép hóa rồng,... Đây là khu vực sầm uất, tập trung nhiều nhà hàng, quán cà phê, cửa hàng lưu niệm và các hoạt động giải trí về đêm.",
            "Khách du lịch có thể tham quan quanh năm. Sẽ tuyệt vời nếu đến đây vào chiều tối, khi thời tiết mát mẻ và có thể ngắm cảnh hoàng hôn trên sông Hàn.",
            "Tùy vào dịch vụ lựa chọn, thường từ 100.000 đồng trở lên cho ăn uống và giải trí.",
            "Thời điểm nào trong ngày cũng thích hợp để tham quan.",
            "Tham quan, chụp ảnh, trải nghiệm các trò chơi, thưởng thức ẩm thực, khám phá văn hóa các nước khu vực châu Á ngay chính tại Việt Nam.",
            "Gia đình, nhóm bạn, người yêu, thích ăn uống, giải trí và chụp ảnh",
            4,
            "bo-dong-song-han.png",
            "https://www.youtube.com/watch?v=pEQ394sMbTg&pp=ygUdcmV2aWV3IELhu50gxJHDtG5nIHPDtG5nIEjDoG7SBwkJ0woBhyohjO8%3D"
        ),
        DiaDiem(
            "Cầu Rồng",
            "Cầu Rồng là một trong những biểu tượng nổi bật nhất của thành phố Đà Nẵng",
            "Bắt đầu từ bờ đông sông Hàn, nối liền khu vực trung tâm với bán đảo Sơn Trà",
            "Biểu tượng cho sự phát triển và vươn lên của Đà Nẵng, với hình dáng rồng hướng ra biển thể hiện khát vọng hội nhập và phát triển",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí khi tham quan Cầu Rồng.",
            "Thời điểm nào trong ngày cũng thích hợp để tham quan.",
            "Tham quan, chụp ảnh, trải nghiệm rồng phun lửa và nước vào cuối tuần hoặc dịp lễ.",
            "Gia đình, nhóm bạn, thích không khí mát mẻ, thích ăn uống, giải trí và chụp ảnh",
            4,
            "cau-rong.png",
            "https://www.youtube.com/watch?v=9IOeQp_GCC8&pp=ygUTcmV2aWV3IEPhuqd1IFLhu5NuZw%3D%3D",
        ),
        DiaDiem(
            "Cầu Sông Hàn",
            "Cầu Sông Hàn là một trong những biểu tượng nổi bật của thành phố Đà Nẵng",
            "Bắt đầu từ bờ đông sông Hàn, nối liền khu vực trung tâm với bán đảo Sơn Trà",
            "BLà cây cầu quay đầu tiên do kỹ sư và công nhân Việt Nam tự thiết kế và xây dựng. Biểu tượng cho sự phát triển và niềm tự hào của Đà Nẵng",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí khi tham quan Cầu Sông Hàn.",
            "Thời điểm nào trong ngày cũng thích hợp để tham quan.",
            "Tham quan, chụp ảnh, nếu may mắn có thể chứng kiến cầu quay vào ban đêm.",
            "Gia đình, nhóm bạn, thích không khí mát mẻ, thích ăn uống, giải trí và chụp ảnh",
            4,
            "cau-song-han.png",
            "https://www.youtube.com/watch?v=41VR8B3Bbxg&pp=ygUXcmV2aWV3IEPhuqd1IFPDtG5nIEjDoG7SBwkJ0woBhyohjO8%3D",
        ),
        DiaDiem(
            "Chợ Cồn",
            "Chợ Cồn là một trong những điểm đến nổi bật của thành phố Đà Nẵng",
            "Nằm tại trung tâm thành phố, dễ dàng tiếp cận từ nhiều khu vực khác nhau",
            "Là nơi tập trung nhiều mặt hàng đa dạng, từ thực phẩm, quần áo đến đồ lưu niệm. Đây cũng là nơi du khách có thể thưởng thức nhiều món ăn đặc sản của Đà Nẵng trong không gian chợ sầm uất và nhộn nhịp",
            "Khách du lịch có thể tham quan quanh năm.",
            "Không tốn chi phí khi tham quan Chợ Cồn.",
            "6:00 - 22:00 hằng ngày",
            "Tham quan, chụp ảnh, mua sắm và thưởng thức ẩm thực địa phương.",
            "Gia đình, nhóm bạn, cá nhân",
            4,
            "cho-con.png",
            "https://www.youtube.com/watch?v=gNi989JEzBA&pp=ygUScmV2aWV3IENo4bujIEPhu5Nu",
        ),
        DiaDiem(
            "Vinwonders Nam Hội An",
            "Vinwonders Nam Hội An là một điểm du lịch, khám phá và giải trí nổi bật của thành phố Đà Nẵng",
            "Nằm ở Nam Hội An, cách trung tâm Đà Nẵng khoảng 30 km, dễ dàng tiếp cận bằng xe buýt hoặc taxi",
            "Là nơi tập trung nhiều trò chơi, hoạt động giải trí và khu vực ẩm thực đa dạng. Đây cũng là nơi du khách có thể thưởng thức nhiều món ăn đặc sản của Đà Nẵng trong không gian vui chơi sôi động",
            "Khách du lịch có thể tham quan quanh năm.",
            "Chi phí vào cửa thường từ 500.000 đồng trở lên.",
            "9:00 - 19:00 hằng ngày",
            "Tham quan, chụp ảnh, mua sắm và thưởng thức ẩm thực, khám phá văn hóa đặc trưng vùng miền của Việt Nam,...",
            "Gia đình, nhóm bạn, cá nhân",
            5,
            "vinwonders.png",
            "https://www.youtube.com/watch?v=ExfOu0KDosk&pp=ygUecmV2aWV3IFZpbndvbmRlcnMgTmFtIEjhu5lpIEFu",
        ),
        DiaDiem(
            "Thánh địa Mỹ Sơn",
            "Thánh địa Mỹ Sơn là một khu di tích lịch sử và văn hóa nổi bật của thành phố Đà Nẵng",
            "Nằm ở thôn Mỹ Sơn, xã Thu Bồn, thành phố Đà Nẵng",
            "Là quần thể đền tháp Chăm Pa cổ kính, mang giá trị lịch sử và văn hóa đặc sắc. Đây cũng là nơi du khách có thể tìm hiểu về nền văn minh Chăm Pa và chiêm ngưỡng kiến trúc độc đáo của các đền tháp",
            "Khách du lịch có thể tham quan quanh năm.",
            "Vé tham quan thường từ 100.000 đồng trở lên.",
            "6:00 - 17:00 hằng ngày",
            "Tham quan, chụp ảnh, tìm hiểu lịch sử và văn hóa, khám phá kiến trúc độc đáo của các đền tháp",
            "Gia đình, nhóm bạn, cá nhân",
            5,
            "my-son.png",
            "https://www.youtube.com/watch?v=guWPa3Pu6lk&pp=ygUecmV2aWV3IFRow6FuaCDEkeG7i2EgTeG7uSBTxqFu0gcJCdMKAYcqIYzv",
        ),
        DiaDiem(
            "Cổng trời Đông Giang",
            "Khu du lịch sinh thái Cổng trời Đông Giang là điểm đến nổi tiếng nhất tại Đà Nẵng hiện nay. Đến đây du khách được hoà mình vào thiên nhiên, trải nghiệm văn hoá bản địa của đồng bào người Cơ Tu. Nét văn hóa của đồng bào được thể hiện qua văn hóa ẩm thực vùng cao Đà Nẵng được hun đúc bởi khí hậu và thổ nhưỡng riêng biệt để rồi cùng hòa mình vào điệu Tungtung Yayá của người Cơ Tu",
            "Đông Giang, Đà Nẵng",
            "Cổng Trời Đông Giang bạn được khám phá hệ thống Hang Động, chiêm ngưỡng những Thác Nước và hiểu sâu hơn về văn hoá người Cơ Tu. Bạn được trải nghiệm miễn phí hệ thống cáp treo lên đỉnh Bảo Lâm, được lướt mình trên những chiếc thuyền Sup và chèo thuyền trên dòng sông Tình Yêu",
            "Khách du lịch có thể tham quan quanh năm.",
            "Vé tham quan thường từ 300.000 đồng trở lên.",
            "7:00 - 22:00 hằng ngày",
            "Tham quan, chụp ảnh, tìm hiểu lịch sử và văn hóa, trải nghiệm các hoạt động giải trí như chèo thuyền, đi cáp treo,...",
            "Gia đình, nhóm bạn, cá nhân",
            5,
            "dong-giang.png",
            "https://www.youtube.com/watch?v=oXtvSAkpsjc&pp=ygUhcmV2aWV3IEPhu5VuZyB0cuG7nWkgxJDDtG5nIEdpYW5n",
        ),
    ]


THONG_TIN_GIOI_THIEU = (
    "Mục tiêu là giới thiệu những điểm đến nổi bật của Đà Nẵng theo cách gần gũi. Ứng dụng có giao diện thân thiện, dễ sử dụng, phù hợp với nhiều đối tượng. Dữ liệu được trình bày đầy đủ, có thể tương tác để khám phá thêm thông tin chi tiết về từng địa điểm. Sản phẩm là một cẩm nang du lịch tổng hợp, giúp người xem có cái nhìn toàn diện về những gì Đà Nẵng mang lại, từ văn hóa, lịch sử đến thiên nhiên và ẩm thực. Hướng dẫn demo sẽ giúp người xem dễ dàng trải nghiệm các tính năng tương tác của ứng dụng."
)

THONG_TIN_GIOI_THIEU_EN = (
    "The objective is to introduce prominent destinations in Da Nang in an approachable way. The application has a user-friendly interface that is easy to use and suitable for various audiences. The data is presented comprehensively and interactively to explore more detailed information about each location. The product is a comprehensive travel guide that helps viewers get a complete picture of what Da Nang offers, from culture and history to nature and cuisine. The demo guide will help viewers easily experience the interactive features of the application."
)

THONG_TIN_TONG_QUAN = [
    ("Vị trí", "Thành phố Đà Nẵng"),
    ("Điểm nổi bật", "Phố cổ, làng nghề truyền thống, danh lam thắng cảnh, biển, đảo và ẩm thực đặc sắc."),
    ("Thời điểm đẹp", "Mỗi địa điểm du lịch ở Đà Nẵng có thời điểm đẹp riêng, nhưng nhìn chung mùa khô từ tháng 2 đến tháng 8 là lý tưởng để tham quan."),
    ("Phương tiện", "Xe máy, xe đạp, taxi, xe buýt, canô đi Cù Lao Chàm."),
    ("Chi phí gợi ý", "Khoảng 300.000 - 1.000.000 đồng/ngày tùy lịch trình."),
    ("Giá trị văn hóa", "Thành phố Đà Nẵng có rất nhiều điểm đến, mỗi điểm đều mang giá trị văn hóa riêng, từ kiến trúc hiện đại đến di sản lịch sử."),
]

THONG_TIN_TONG_QUAN_EN = [
    ("Location", "Da Nang City"),
    ("Highlights", "Ancient towns, traditional crafts, scenic spots, beaches, islands and distinctive cuisine."),
    ("Best Time", "Each tourist destination in Da Nang has its own best time to visit, but generally the dry season from February to August is ideal for sightseeing."),
    ("Transportation", "Motorcycles, bicycles, taxis, buses, boats to Cu Lao Cham."),
    ("Suggested Budget", "Approximately 300,000 - 1,000,000 VND per day depending on itinerary."),
    ("Cultural Value", "Da Nang city has many destinations, each with its own cultural value, from modern architecture to historical heritage."),
]

LICH_TRINH_DU_LICH = [
    {
        "tieu_de": "LỊCH TRÌNH 1 NGÀY",
        "mo_ta": "Lịch trình tham khảo (Đà Nẵng)",
        "noi_dung": [
            "07:00 - 08:00 : Ăn sáng với bún chả cá hoặc mì Quảng.",
            "08:00 - 10:00 : Tham quan Chùa Linh Ứng (Sơn Trà) và ngắm toàn cảnh biển.",
            "10:00 - 11:00 : Ghé Bảo tàng Điêu khắc Chăm, tìm hiểu lịch sử và văn hóa.",
            "11:00 - 13:00 : Ăn trưa với đặc sản bánh tráng cuốn thịt heo, nghỉ ngơi tại quán cà phê.",
            "13:30 - 15:00 : Khám phá danh thắng Ngũ Hành Sơn hoặc Làng đá mỹ nghệ Non Nước.",
            "15:30 - 17:00 : Đi dạo mát hoặc tắm biển tại bãi biển Mỹ Khê.",
            "18:00 - 21:00 : Ăn tối hải sản, xem Cầu Rồng (nếu vào cuối tuần) hoặc đi Chợ đêm Sơn Trà.",
            "Chi phí tham khảo : Khoảng 500.000 - 800.000 đồng/ngày. Lưu ý: Chi phí này dành cho các điểm đến quanh trung tâm thành phố, chưa bao gồm vé đi các khu du lịch lớn như Bà Nà Hills.",
        ],
    },
    {
        "tieu_de": "LỊCH TRÌNH 2 NGÀY",
        "mo_ta": "Lịch trình tham khảo: Ngày 1 (Đà Nẵng - Rừng dừa Bảy Mẫu - Phố cổ Hội An)",
        "noi_dung": [
            "07:00 - 08:00 : Ăn sáng tại Đà Nẵng với mì Quảng hoặc bún chả cá.",
            "08:00 - 10:30 : Tham quan Bán đảo Sơn Trà, viếng Chùa Linh Ứng và ngắm cảnh biển Mỹ Khê.",
            "10:30 - 11:30 : Di chuyển từ Đà Nẵng vào Hội An, nhận phòng khách sạn hoặc gửi hành lý.",
            "11:30 - 13:00 : Ăn trưa với đặc sản Cơm gà Hội An và nghỉ ngơi.",
            "13:30 - 15:30 : Trải nghiệm đi thuyền thúng tại Rừng dừa Bảy Mẫu, xem múa thúng và giăng lưới.",
            "15:30 - 18:00 : Quay lại trung tâm tham quan Phố cổ Hội An, Chùa Cầu, các Hội quán và chụp ảnh với tường vàng.",
            "18:00 - 21:00 : Ăn tối với cao lầu, đi dạo ngắm phố đèn lồng, đi thuyền thả hoa đăng trên sông Hoài và chợ đêm.",
            "Chi phí tham khảo (Ngày 1) : Khoảng 600.000 - 800.000 đồng/người. Bao gồm ăn uống, vé Rừng dừa Bảy Mẫu, vé tham quan Phố cổ và đi thuyền.",
        ],
    },
    {
        "tieu_de": "",
        "mo_ta": "Lịch trình tham khảo: Ngày 2 (VinWonders Nam Hội An - Đà Nẵng)",
        "noi_dung": [
            "07:30 - 08:30 : Ăn sáng nhẹ nhàng tại Hội An với bánh mì Phượng hoặc Madam Khánh, cà phê.",
            "08:30 - 09:30 : Di chuyển từ Hội An đến khu vui chơi VinWonders Nam Hội An, có thể đi xe buýt của VinWonders hoặc taxi/grab.",
            "09:30 - 12:30 : Tham quan River Safari, công viên bảo tồn động vật hoang dã trên sông, và check-in Bến cảng Giao thoa.",
            "12:30 - 14:00 : Ăn trưa buffet hoặc gọi món tại nhà hàng trong khu VinWonders và nghỉ ngơi tránh nắng.",
            "14:00 - 17:00 : Vui chơi tại Công viên nước, các trò chơi cảm giác mạnh ngoài trời hoặc khám phá Đảo văn hóa dân gian.",
            "17:00 - 18:30 : Rời VinWonders, di chuyển quay trở lại thành phố Đà Nẵng.",
            "18:30 - 21:00 : Ăn tối hải sản bên bờ biển Đà Nẵng, dạo mát ngắm Cầu Rồng, Cầu Tình Yêu hoặc mua sắm đặc sản làm quà.",
            "Chi phí tham khảo (Ngày 2) : Khoảng 1.200.000 - 1.500.000 đồng/người. Bao gồm vé VinWonders khoảng 600.000 đồng, ăn uống và chi phí di chuyển.",
        ],
    },
    {
        "tieu_de": "LỊCH TRÌNH 3 NGÀY",
        "mo_ta": "Lịch trình 3 ngày kết hợp Đà Nẵng, Hội An và khu du lịch Bà Nà Hills.",
        "noi_dung": [],
    },
    {
        "tieu_de": "",
        "mo_ta": "Lịch trình tham khảo: Ngày 1 (Khám phá Đà Nẵng - Ngũ Hành Sơn - Phố cổ Hội An)",
        "noi_dung": [
            "07:30 - 08:30 : Ăn sáng với bún chả cá hoặc mì Quảng tại Đà Nẵng.",
            "08:30 - 10:00 : Tham quan Bán đảo Sơn Trà, viếng Chùa Linh Ứng và ngắm toàn cảnh thành phố từ trên cao.",
            "10:00 - 11:30 : Dạo quanh Công viên Biển Đông, check-in Cầu Tình Yêu và biểu tượng Cá chép hóa rồng.",
            "11:30 - 13:00 : Ăn trưa với đặc sản bánh tráng cuốn thịt heo hai đầu da và nghỉ ngơi.",
            "13:30 - 15:00 : Di chuyển về hướng Hội An, trên đường ghé tham quan danh thắng Ngũ Hành Sơn và Làng đá mỹ nghệ Non Nước.",
            "15:30 - 18:00 : Đến Phố cổ Hội An, tham quan Chùa Cầu, Hội quán Phúc Kiến và các ngôi nhà cổ.",
            "18:00 - 21:00 : Ăn tối với cao lầu hoặc cơm gà, ngắm phố đèn lồng, đi thuyền thả hoa đăng trên sông Hoài. Sau đó quay về Đà Nẵng nghỉ đêm.",
            "Chi phí tham khảo (Ngày 1) : Khoảng 500.000 - 700.000 đồng/người. Gồm ăn uống, vé Ngũ Hành Sơn, vé tham quan Phố cổ.",
        ],
    },
    {
        "tieu_de": "",
        "mo_ta": "Lịch trình tham khảo: Ngày 2 (Khám phá chốn tiên cảnh Bà Nà Hills)",
        "noi_dung": [
            "07:00 - 08:00 : Ăn sáng tại khách sạn ở Đà Nẵng.",
            "08:00 - 09:30 : Di chuyển đến khu du lịch Sun World Ba Na Hills và làm thủ tục lên cáp treo.",
            "09:30 - 11:30 : Trải nghiệm tuyến cáp treo đạt kỷ lục, check-in Cầu Vàng, tham quan Vườn hoa Le Jardin D'Amour và Hầm rượu cổ Debay.",
            "11:30 - 13:30 : Thưởng thức bữa trưa buffet tại nhà hàng trong Khu Làng Pháp và nghỉ ngơi.",
            "13:30 - 16:00 : Vui chơi tại công viên trong nhà Fantasy Park, khám phá Lâu đài Mặt Trăng hoặc dạo bước chụp ảnh tại Làng Pháp.",
            "16:00 - 17:30 : Xếp hàng xuống cáp treo, lên xe di chuyển về lại trung tâm thành phố Đà Nẵng.",
            "18:00 - 21:00 : Ăn tối với hải sản tươi sống bên bờ biển Mỹ Khê, tự do dạo biển hoặc đi Chợ đêm Helio.",
            "Chi phí tham khảo (Ngày 2) : Khoảng 1.400.000 - 1.600.000 đồng/người. Chủ yếu là vé cáp treo, buffet trưa Bà Nà và chi phí ăn tối.",
        ],
    },
    {
        "tieu_de": "",
        "mo_ta": "Lịch trình tham khảo: Ngày 3 (Tắm biển - Mua sắm đặc sản - Tiễn khách)",
        "noi_dung": [
            "07:00 - 08:30 : Dậy sớm tắm biển Mỹ Khê, ngắm bình minh và ăn sáng với bún hải sản hoặc xôi gà.",
            "08:30 - 10:30 : Ghé Chợ Hàn hoặc Chợ Cồn để tham quan và mua sắm các loại đặc sản làm quà như chả bò, mực rim me, bánh kẹo.",
            "10:30 - 11:30 : Tham quan Bảo tàng Điêu khắc Chăm để tìm hiểu thêm về lịch sử, hoặc ngồi cà phê thư giãn ngắm sông Hàn.",
            "11:30 - 13:00 : Ăn trưa với cơm niêu Đà Nẵng hoặc bánh xèo tôm nhảy.",
            "13:00 - 14:00 : Trở về khách sạn sắp xếp hành lý, làm thủ tục trả phòng và di chuyển ra sân bay/ga tàu.",
            "Chi phí tham khảo (Ngày 3) : Khoảng 300.000 - 500.000 đồng/người. Chưa bao gồm chi phí mua sắm cá nhân làm quà.",
        ],
    },
]


LICH_TRINH_DU_LICH_EN = [
    {
        "tieu_de": "1-DAY ITINERARY",
        "mo_ta": "Suggested itinerary (Da Nang)",
        "noi_dung": [
            "07:00 - 08:00 : Breakfast with fish cake noodle soup or Quang noodles.",
            "08:00 - 10:00 : Visit Linh Ung Pagoda (Son Tra) and enjoy panoramic sea views.",
            "10:00 - 11:00 : Visit Cham Sculpture Museum to learn about history and culture.",
            "11:00 - 13:00 : Lunch with specialty pork rice paper rolls and rest at a coffee shop.",
            "13:30 - 15:00 : Explore Ngu Hanh Son attraction or Non Nuoc stone carving village.",
            "15:30 - 17:00 : Stroll or swim at My Khe beach.",
            "18:00 - 21:00 : Dinner with seafood, watch Dragon Bridge (if weekend) or visit Son Tra night market.",
            "Estimated cost : Around 500,000 - 800,000 VND/day. Note: This cost is for attractions in central city, excluding tickets for large tourist areas like Ba Na Hills.",
        ],
    },
    {
        "tieu_de": "2-DAY ITINERARY",
        "mo_ta": "Suggested itinerary: Day 1 (Da Nang - Coconut Forest - Hoi An Ancient Town)",
        "noi_dung": [
            "07:00 - 08:00 : Breakfast in Da Nang with Quang noodles or fish cake noodle soup.",
            "08:00 - 10:30 : Visit Son Tra Peninsula, Linh Ung Pagoda and enjoy My Khe beach views.",
            "10:30 - 11:30 : Travel to Hoi An, check into hotel or drop off luggage.",
            "11:30 - 13:00 : Lunch with specialty Hoi An chicken rice and rest.",
            "13:30 - 15:30 : Experience basket boat rides in Cam Kim coconut forest, watch basket boat dances and fishing techniques.",
            "15:30 - 18:00 : Return to ancient town center, visit Cau Bridge, guild houses and take photos at yellow-walled streets.",
            "18:00 - 21:00 : Dinner with cao lau, stroll in lantern-lit streets, enjoy basket boat rides with floating flowers on Hoai River and night markets.",
            "Estimated cost (Day 1) : Around 600,000 - 800,000 VND/person. Includes meals, Cam Kim coconut forest ticket, ancient town admission and boat rides.",
        ],
    },
    {
        "tieu_de": "",
        "mo_ta": "Suggested itinerary: Day 2 (VinWonders Nam Hoi An - Da Nang)",
        "noi_dung": [
            "07:30 - 08:30 : Light breakfast in Hoi An with Phuong banh mi or Madam Khanh's cafe.",
            "08:30 - 09:30 : Travel from Hoi An to VinWonders Nam Hoi An theme park via VinWonders shuttle, taxi or ride-sharing.",
            "09:30 - 12:30 : Visit River Safari, wildlife conservation park on river and dock at Confluence Bay.",
            "12:30 - 14:00 : Buffet lunch at restaurants in VinWonders and rest avoiding midday heat.",
            "14:00 - 17:00 : Enjoy water park rides or adrenaline-packed outdoor activities or explore traditional cultural island.",
            "17:00 - 18:30 : Leave VinWonders and travel back to Da Nang city.",
            "18:30 - 21:00 : Seafood dinner by Da Nang beach, stroll and watch Dragon Bridge, Love Bridge or shop for souvenirs.",
            "Estimated cost (Day 2) : Around 1,200,000 - 1,500,000 VND/person. Includes VinWonders ticket around 600,000 VND, meals and transportation fees.",
        ],
    },
    {
        "tieu_de": "3-DAY ITINERARY",
        "mo_ta": "3-day itinerary combining Da Nang, Hoi An and Ba Na Hills resort.",
        "noi_dung": [],
    },
    {
        "tieu_de": "",
        "mo_ta": "Suggested itinerary: Day 1 (Explore Da Nang - Ngu Hanh Son - Hoi An Ancient Town)",
        "noi_dung": [
            "07:30 - 08:30 : Breakfast with fish cake noodle soup or Quang noodles in Da Nang.",
            "08:30 - 10:00 : Visit Son Tra Peninsula, Linh Ung Pagoda and enjoy panoramic city views from above.",
            "10:00 - 11:30 : Stroll through East Sea Park, check-in at Love Bridge and Love Dolphin monument.",
            "11:30 - 13:00 : Lunch with specialty two-layer pork belly rice paper rolls and rest.",
            "13:30 - 15:00 : Travel to Hoi An, visit Ngu Hanh Son attraction and Non Nuoc stone carving village on the way.",
            "15:30 - 18:00 : Visit Hoi An ancient town, see Cau Bridge, guild houses and ancient homes.",
            "18:00 - 21:00 : Dinner with cao lau or chicken rice, enjoy lantern-lit streets, floating flower rides on Hoai River. Return to Da Nang for overnight.",
            "Estimated cost (Day 1) : Around 500,000 - 700,000 VND/person. Includes meals, Ngu Hanh Son ticket, ancient town admission.",
        ],
    },
    {
        "tieu_de": "",
        "mo_ta": "Suggested itinerary: Day 2 (Explore Ba Na Hills enchanted land)",
        "noi_dung": [
            "07:00 - 08:00 : Breakfast at hotel in Da Nang.",
            "08:00 - 09:30 : Travel to Sun World Ba Na Hills resort and check in for cable car.",
            "09:30 - 11:30 : Experience record-breaking cable car ride, visit Golden Bridge, Le Jardin D'Amour flower garden and Debay ancient wine cellar.",
            "11:30 - 13:30 : Enjoy buffet lunch at restaurant in French Village area and rest.",
            "13:30 - 16:00 : Play at indoor Fantasy Park, explore Moon Castle or take photos at French Village.",
            "16:00 - 17:30 : Queue for cable car descent and travel back to Da Nang city center.",
            "18:00 - 21:00 : Fresh seafood dinner by My Khe beach, free beach stroll or visit Helio night market.",
            "Estimated cost (Day 2) : Around 1,400,000 - 1,600,000 VND/person. Mainly cable car ticket, Ba Na lunch buffet and dinner expenses.",
        ],
    },
    {
        "tieu_de": "",
        "mo_ta": "Suggested itinerary: Day 3 (Beach swim - Shopping souvenirs - Farewell)",
        "noi_dung": [
            "07:00 - 08:30 : Early morning swim at My Khe beach, watch sunrise and breakfast with seafood noodles or chicken sticky rice.",
            "08:30 - 10:30 : Visit Han Market or Con market to shop for souvenirs like beef jerky, tamarind squid, cookies, coconut candy.",
            "10:30 - 11:30 : Visit Cham Sculpture Museum to learn more history or sit at cafes enjoying Han River views.",
            "11:30 - 13:00 : Lunch with Da Nang clay pot rice or crispy pancakes with jumping shrimp.",
            "13:00 - 14:00 : Return to hotel, pack luggage, check out and travel to airport/station.",
            "Estimated cost (Day 3) : Around 300,000 - 500,000 VND/person. Does not include personal souvenir shopping expenses.",
        ],
    },
]


AM_THUC = [
    {
        "vung": "Ẩm thực Đà Nẵng",
        "mo_ta": "Tổng hợp các món ăn tiêu biểu trong hành trình khám phá Đà Nẵng, kết hợp một số hương vị xứ Quảng gần gũi với du khách.",
        "mon_an": [
            "Bún chả cá Đà Nẵng: Nước dùng thanh ngọt, chả cá dai thơm, thường ăn kèm rau sống và mắm ruốc. Địa chỉ: 319 Hùng Vương, Vĩnh Trung, Thanh Khê.",
            "Mì Quảng Đà Nẵng: Sợi mì mềm, nước nhân đậm vị, có thể dùng với gà, tôm, thịt, trứng cút và bánh tráng mè. Quán Mì Quảng Bà Mua - 19-21 Trần Bình Trọng, Hải Châu.",
            "Bánh tráng cuốn thịt heo: Thịt heo hai đầu da cuốn cùng rau sống, dưa leo, chuối chát và chấm mắm nêm. Quán Bà Mụa - 93 Nguyễn Chí Thanh hoặc Quán Trần - 46 Phan Thanh.",
            "Hải sản Mỹ Khê - Sơn Trà: Tôm, cua, mực, nghêu, sò được chế biến theo nhiều kiểu như hấp, nướng, rang me. Nhà hàng Mỹ Hạnh Seafood - 18 Võ Nguyên Giáp, Sơn Trà hoặc Hải sản Bé Mặn - Lô 14 Võ Nguyên Giáp.",
            "Bánh xèo, nem lụi: Món ăn vặt phổ biến, ăn kèm rau sống, đồ chua và nước chấm béo thơm. Bánh Xèo Bà Dưỡng - K280/23 Hoàng Diệu, Hải Châu.",
            "Gỏi cá Nam Ô: Đặc sản có vị cay nồng, thường ăn cùng rau rừng, bánh tráng và nước chấm đậm đà. Gỏi Cá Thanh Hương - 1029 Nguyễn Lương Bằng, Liên Chiểu.",
            "Chè xoa xoa hạt lựu: Món tráng miệng mát lạnh, phù hợp sau khi tham quan hoặc đi biển. Chè Xoa Xoa Cô Châm - 187 Hải Phòng, Thanh Khê hoặc 46 Trần Bình Trọng.",
            "Cao lầu Hội An: Sợi mì vàng dai, ăn cùng thịt xá xíu, rau sống Trà Quế và tóp mì giòn. Cao Lầu Bà Thanh - 26 Thái Phiên, Minh An.",
            "Cơm gà Hội An: Cơm nấu bằng nước luộc gà, ăn với gà xé, gỏi đu đủ, rau răm và nước mạ đậm vị. Cơm Gà Bà Buội - 22 Phan Chu Trinh, Minh An.",
            "Mì Quảng xứ Quảng: Món ăn biểu tượng của Quảng Nam, nổi bật với nước nhân ít nhưng đậm đà. Quán mì Quảng nổi tiếng tại Hội An.",
            "Bánh mì Hội An: Ổ bánh mì giòn, nhân phong phú, được nhiều du khách yêu thích khi ghé phố cổ. Bánh Mì Phượng - 23 Trần Cao Vân, Minh An.",
            "Bánh đập, hến xào Cẩm Nam: Bánh tráng nướng kết hợp bánh ướt, ăn cùng hến xào và nước mắm pha. Quán tại Cẩm Nam, Hội An.",
            "Bê thui Cầu Mống: Thịt bê mềm ngọt, thái mỏng, cuốn bánh tráng với rau sống và chấm mắm nêm. Quán tại Cầu Mống, Hội An.",
            "Ram tôm đất: Món cuốn chiên giòn, nhân tôm đất thơm, thường xuất hiện trong các bữa ăn gia đình xứ Quảng. Quán tại Hội An và vùng quốc lộ.",
            "Rượu Hồng Đào: Thức uống truyền thống thường được nhắc đến trong văn hóa ẩm thực Quảng Nam. Có thể tìm thấy tại các quán bia và nhà hàng địa phương.",
        ],
    },
]

AM_THUC_EN = [
    {
        "vung": "Da Nang Cuisine",
        "mo_ta": "A collection of typical dishes in Da Nang exploration journey, combining some flavors from Quang region that appeal to tourists.",
        "mon_an": [
            "Da Nang Fish Cake Noodle Soup: Clear and sweet broth, chewy and fragrant fish cakes, usually served with fresh vegetables and shrimp paste. Address: 319 Hung Vuong, Vinh Trung, Thanh Khe.",
            "Quang Noodles Da Nang: Soft noodles with rich broth, can be served with chicken, shrimp, pork, quail eggs and sesame crackers. Quan Mi Quang Ba Mua - 19-21 Tran Binh Trong, Hai Chau.",
            "Rice Paper Rolls with Pork: Two-layer pork belly rolled with fresh vegetables, cucumber, and bitter banana, dipped in fish sauce. Quan Ba Mua - 93 Nguyen Chi Thanh or Quan Tran - 46 Phan Thanh.",
            "My Khe - Son Tra Seafood: Shrimp, crabs, squid, clams, and scallops prepared in many ways such as steamed, grilled or stir-fried with tamarind. Nha Hang My Hanh Seafood - 18 Vo Nguyen Giap, Son Tra or Hai San Be Man - Lot 14 Vo Nguyen Giap.",
            "Banh Xeo and Nem Lui: Popular street food, served with fresh vegetables, pickles and rich dipping sauce. Banh Xeo Ba Duong - K280/23 Hoang Dieu, Hai Chau.",
            "Nam O Fish Salad: A specialty with a spicy flavor, usually eaten with wild herbs, rice paper and rich sauce. Goi Ca Thanh Huong - 1029 Nguyen Luong Bang, Lien Chieu.",
            "Che Xoa Xoa: A cold dessert drink, perfect after sightseeing or beach visits. Che Xoa Xoa Co Cham - 187 Hai Phong, Thanh Khe or 46 Tran Binh Trong.",
            "Hoi An Cao Lau: Chewy yellow noodles eaten with roast pork, fresh Tra Que herbs and crispy crackers. Cao Lau Ba Thanh - 26 Thai Phien, Minh An.",
            "Hoi An Chicken Rice: Rice cooked in chicken broth, served with shredded chicken, papaya salad, Vietnamese herb and savory sauce. Com Ga Ba Buoi - 22 Phan Chu Trinh, Minh An.",
            "Quang Region Noodles: An iconic dish of Quang Nam, featuring thin but flavorful broth. Famous Mi Quang restaurants in Hoi An.",
            "Hoi An Banh Mi: Crispy baguette with rich fillings, loved by many tourists when visiting the ancient town. Banh Mi Phuong - 23 Tran Cao Van, Minh An.",
            "Banh Dap and Clam Stir-fry: Grilled rice paper combined with soft rice cakes, eaten with stir-fried clams and fish sauce. Restaurants in Cam Nam, Hoi An.",
            "Grilled Beef at Cau Mong: Tender and sweet beef, thinly sliced, wrapped in rice paper with fresh vegetables and dipping sauce. Restaurants at Cau Mong, Hoi An.",
            "Fried Shrimp Paste Rolls: Crispy rolls with fragrant shrimp paste filling, often appearing in family meals of Quang people. Restaurants in Hoi An and along the national highway.",
            "Rose Apple Wine: A traditional beverage often mentioned in Quang Nam food culture. Can be found at local beer bars and restaurants.",
        ],
    },
]

KINH_NGHIEM = [
    {
        "tieu_de": "Chuẩn bị trước chuyến đi",
        "noi_dung": [
            "Lên lịch trình theo số ngày ở lại để tránh đi quá nhiều điểm trong một ngày.",
            "Mang giày thể thao, mũ, kính râm, kem chống nắng và áo khoác mỏng khi đi biển hoặc tham quan ngoài trời.",
            "Chuẩn bị nước uống, khăn giấy, pin dự phòng và một ít tiền mặt để dùng ở chợ hoặc quán nhỏ.",
            "Lưu sẵn địa chỉ khách sạn, số điện thoại người thân và các điểm cần đến trên bản đồ điện thoại.",
        ],
    },
    {
        "tieu_de": "Thời điểm tham quan phù hợp",
        "noi_dung": [
            "Mùa khô từ khoảng tháng 2 đến tháng 8 thường thuận lợi cho tắm biển, chụp ảnh và tham quan ngoài trời.",
            "Nên đi các điểm nắng nhiều như Ngũ Hành Sơn, Sơn Trà, Bà Nà Hills vào buổi sáng để đỡ mệt.",
            "Buổi chiều muộn phù hợp để đi biển Mỹ Khê, dạo sông Hàn hoặc chụp ảnh ở Cầu Tình Yêu.",
            "Nếu đi vào mùa mưa, nên xem dự báo thời tiết và chuẩn bị áo mưa, túi chống nước cho điện thoại.",
        ],
    },
    {
        "tieu_de": "Di chuyển trong thành phố",
        "noi_dung": [
            "Nhóm gia đình có thể chọn taxi hoặc xe công nghệ để di chuyển an toàn và đỡ mất sức.",
            "Nếu thuê xe máy, cần đội mũ bảo hiểm, kiểm tra phanh, đèn xe và hỏi rõ giá thuê trước khi nhận xe.",
            "Khi đi các điểm xa như Bà Nà Hills, Hội An hoặc VinWonders Nam Hội An, nên dự trù thời gian di chuyển và giờ quay về.",
            "Không nên xếp lịch quá sát nhau vì có thể mất thời gian gửi xe, mua vé hoặc chờ cáp treo.",
        ],
    },
    {
        "tieu_de": "Chi phí và mua vé",
        "noi_dung": [
            "Nên chuẩn bị ngân sách riêng cho ăn uống, vé tham quan, di chuyển và mua quà.",
            "Với các khu du lịch lớn như Bà Nà Hills hoặc VinWonders, nên kiểm tra giá vé trước khi đi để tránh thiếu chi phí.",
            "Khi mua tour, thuê xe hoặc đặt dịch vụ, nên hỏi rõ giá đã bao gồm những gì.",
            "Giữ lại vé hoặc hóa đơn cần thiết, đặc biệt khi đi theo đoàn hoặc tham gia chương trình dự thi.",
        ],
    },
    {
        "tieu_de": "An toàn khi tham quan",
        "noi_dung": [
            "Không leo trèo, chen lấn hoặc đứng quá sát lan can tại các điểm cao, cầu, núi và khu đông người.",
            "Khi tắm biển cần quan sát cờ báo hiệu, không bơi quá xa bờ và nên đi cùng người lớn nếu là học sinh.",
            "Giữ điện thoại, ví tiền và giấy tờ cá nhân cẩn thận ở chợ đêm, bãi biển hoặc nơi đông khách du lịch.",
            "Nếu bị lạc đoàn, nên đứng ở vị trí dễ thấy và liên hệ ngay với giáo viên, phụ huynh hoặc trưởng nhóm.",
        ],
    },
    {
        "tieu_de": "Ăn uống và mua sắm đặc sản",
        "noi_dung": [
            "Nên thử các món địa phương như bún chả cá, mì Quảng, bánh tráng cuốn thịt heo, hải sản và cao lầu.",
            "Khi ăn hải sản, nên hỏi giá theo ký hoặc theo phần trước khi gọi món.",
            "Các đặc sản dễ mua làm quà gồm chả bò, mực rim me, bánh khô mè, tré, nước mắm và bánh dừa nướng.",
            "Nếu mua ở chợ, nên hỏi giá lịch sự và kiểm tra hạn sử dụng, bao bì trước khi thanh toán.",
        ],
    },
    {
        "tieu_de": "Ứng xử văn minh khi du lịch",
        "noi_dung": [
            "Không xả rác, không viết vẽ lên di tích, cây cối, đá hoặc tường ở nơi tham quan.",
            "Nói chuyện vừa đủ nghe tại bảo tàng, chùa, khu tưởng niệm hoặc những nơi cần sự trang nghiêm.",
            "Tôn trọng người dân địa phương, xếp hàng khi mua vé và không chen lấn khi chụp ảnh.",
            "Nếu chụp ảnh người khác, đặc biệt là người bán hàng hoặc người dân địa phương, nên xin phép trước.",
        ],
    },
]


KINH_NGHIEM_EN = [
    {
        "tieu_de": "Preparation Before Trip",
        "noi_dung": [
            "Plan your itinerary according to the number of days to avoid visiting too many places in one day.",
            "Bring sports shoes, hat, sunglasses, sunscreen and light jacket when going to beach or outdoor sightseeing.",
            "Prepare drinking water, tissues, backup battery and some cash for local markets or small shops.",
            "Save hotel addresses, relatives' phone numbers and locations to visit on your phone map.",
        ],
    },
    {
        "tieu_de": "Suitable Visiting Time",
        "noi_dung": [
            "The dry season from February to August is generally favorable for beach bathing, photography and outdoor sightseeing.",
            "It is best to visit sunny places like Ngu Hanh Son, Son Tra, Ba Na Hills in the morning to avoid fatigue.",
            "Late afternoon is suitable for visiting My Khe beach, walking along Han River or taking photos at Love Bridge.",
            "If visiting during rainy season, check the weather forecast and prepare rain jacket and waterproof phone case.",
        ],
    },
    {
        "tieu_de": "Transportation in the City",
        "noi_dung": [
            "Family groups can choose taxi or ride-sharing apps for safe and convenient travel.",
            "If renting a motorcycle, wear a helmet, check brakes and lights, and ask about rental price before taking the bike.",
            "When visiting far attractions like Ba Na Hills, Hoi An or VinWonders Nam Hoi An, plan travel time and return time.",
            "Do not schedule too tightly as you may spend time parking, buying tickets or waiting for cable cars.",
        ],
    },
    {
        "tieu_de": "Cost and Tickets",
        "noi_dung": [
            "Prepare separate budget for food, entrance fees, transportation and souvenirs.",
            "For large tourist areas like Ba Na Hills or VinWonders, check ticket prices before going to avoid insufficient funds.",
            "When buying tours, renting vehicles or booking services, ask clearly what the price includes.",
            "Keep tickets or receipts if necessary, especially when traveling in groups or participating in contests.",
        ],
    },
    {
        "tieu_de": "Safety When Sightseeing",
        "noi_dung": [
            "Do not climb, push or stand too close to railings at high points, bridges, mountains and crowded areas.",
            "When swimming, observe warning flags, don't swim too far from shore and go with adults if you are a student.",
            "Keep your phone, money and personal documents carefully at night markets, beaches or crowded tourist areas.",
            "If you get separated from the group, stand in a visible position and immediately contact your teacher, parents or group leader.",
        ],
    },
    {
        "tieu_de": "Food and Shopping for Souvenirs",
        "noi_dung": [
            "You should try local dishes such as fish cake noodle soup, Quang noodles, pork rice paper rolls, seafood and cao lau.",
            "When eating seafood, ask the price per kilogram or per portion before ordering.",
            "Easy souvenirs to buy include beef jerky, squid cooked with tamarind, dried cookies, coconut candy and fish sauce.",
            "If shopping at markets, politely ask prices and check expiration dates and packaging before paying.",
        ],
    },
    {
        "tieu_de": "Civilized Conduct When Traveling",
        "noi_dung": [
            "Do not litter, do not write or draw on relics, trees, rocks or walls at sightseeing places.",
            "Speak quietly at museums, temples, memorials or places requiring solemnity.",
            "Respect local people, queue when buying tickets and don't push when taking photos.",
            "If taking photos of others, especially vendors or local people, ask permission first.",
        ],
    },
]

class CamNangDuLichApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Da Nang Travel Guide")
        self.root.geometry("1220x660")
        self.root.minsize(1040, 580)
        self.root.configure(bg="#f4efe6")

        # Language support
        self.current_language = tk.StringVar(value="vietnamese")
        self.translations = TRANSLATIONS
        
        self.ds_dia_diem = khoi_tao_du_lieu()
        self.ds_hien_thi = list(self.ds_dia_diem)
        self.search_var = tk.StringVar()
        self.trang_thai_var = tk.StringVar(value=self._get_text("status_ready"))
        self.anh_hien_tai = None
        self.loi_anh_hien_tai = ""

        self.tao_style()
        self.tao_khung_chinh()
        self.hien_thi_gioi_thieu()
    
    def _get_text(self, key, *args):
        """Get translated text by key."""
        lang = self.current_language.get()
        text = self.translations[lang].get(key, key)
        if args:
            return text.format(*args)
        return text

    def _get_place_name(self, dia_diem):
        if self.current_language.get() == "english":
            return LOCATION_NAME_TRANSLATIONS.get(dia_diem.ten, dia_diem.ten)
        return dia_diem.ten

    def _get_place_name_for_search(self, dia_diem):
        if self.current_language.get() == "english":
            return LOCATION_NAME_TRANSLATIONS.get(dia_diem.ten, dia_diem.ten)
        return dia_diem.ten

    def _get_place_field(self, dia_diem, field_name):
        if self.current_language.get() == "english":
            return ENGLISH_LOCATION_DATA.get(dia_diem.ten, {}).get(field_name, getattr(dia_diem, field_name))
        return getattr(dia_diem, field_name)

    def _phan_nhom_dia_diem(self, loai):
        text = (loai or "").lower()
        if any(keyword in text for keyword in ["chợ", "market"]):
            return "market"
        if any(keyword in text for keyword in ["theme park", "vinwonders", "asia park", "art experience", "trò chơi", "giải trí", "du lịch", "shopping", "thưởng thức ẩm thực"]):
            return "entertainment"
        if any(keyword in text for keyword in ["biển", "tắm biển", "đảo", "sea", "beach"]):
            return "beach"
        if any(keyword in text for keyword in ["eco", "sinh thái", "suối khoáng", "hot spring", "conservation", "rừng dừa", "sông nước"]):
            return "nature"
        if any(keyword in text for keyword in ["landmark", "cầu", "ngắm cảnh", "viewpoint", "hải đăng", "ngắm nhìn"]):
            return "landmark"
        if any(keyword in text for keyword in ["văn hóa", "lịch sử", "tâm linh", "truyền thống", "historical", "culture", "heritage"]):
            return "culture"
        return "other"

    def tao_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Sidebar.TFrame", background="#173f35")
        style.configure("Content.TFrame", background="#f4efe6")
        style.configure("Card.TFrame", background="#fffaf2")
        style.configure(
            "Nav.TButton",
            background="#245b4b",
            foreground="white",
            padding=(14, 10),
            borderwidth=0,
            font=(FONT_CHU, 11, "bold"),
        )
        style.map("Nav.TButton", background=[("active", "#2f725f")])
        style.configure(
            "Action.TButton",
            background="#bf6d2e",
            foreground="white",
            padding=(12, 8),
            font=(FONT_CHU, 10, "bold"),
        )
        style.map("Action.TButton", background=[("active", "#d78343")])
        style.configure(
            "Light.TButton",
            background="#dfe8dd",
            foreground="#173f35",
            padding=(10, 7),
            font=(FONT_CHU, 10, "bold"),
        )
        style.map("Light.TButton", background=[("active", "#eef5eb")])
        style.configure("Header.TLabel", background="#f4efe6", foreground="#173f35", font=(FONT_CHU, 24, "bold"))
        style.configure("SubHeader.TLabel", background="#f4efe6", foreground="#7c4a23", font=(FONT_CHU, 12))
        style.configure("TitleCard.TLabel", background="#fffaf2", foreground="#173f35", font=(FONT_CHU, 16, "bold"))
        style.configure("Body.TLabel", background="#fffaf2", foreground="#2f302b", font=(FONT_CHU, 11), wraplength=650, justify="left")
        style.configure("StatLabel.TLabel", background="#fffaf2", foreground="#173f35", font=(FONT_CHU, 11, "bold"))
        style.configure("Status.TLabel", background="#e8ddd0", foreground="#173f35", font=(FONT_CHU, 10))

    def tao_khung_thoi_tiet(self, parent):
        self.weather_data = self._fallback_weather_data()
        self.weather_frame = tk.Frame(parent, bg="#fff8e5", bd=1, relief="solid", padx=8, pady=8)
        self.weather_frame.pack(anchor="ne", pady=(0, 4))

        self.weather_title_label = tk.Label(
            self.weather_frame,
            text=self._get_text("weather_title"),
            bg="#fff8e5",
            fg="#173f35",
            font=(FONT_CHU, 10, "bold"),
        )
        self.weather_title_label.pack(anchor="w")

        khung_dong_chinh = tk.Frame(self.weather_frame, bg="#fff8e5")
        khung_dong_chinh.pack(fill="x", pady=(4, 3))

        self.weather_icon_label = tk.Label(
            khung_dong_chinh,
            text="☀️",
            bg="#fff8e5",
            fg="#f2a91a",
            font=(FONT_CHU, 16),
        )
        self.weather_icon_label.pack(side="left")

        self.weather_main_label = tk.Label(
            khung_dong_chinh,
            text=f"{self.weather_data.get('temperature', '--')} | {self.weather_data.get('condition', '--')}",
            bg="#fff8e5",
            fg="#173f35",
            font=(FONT_CHU, 11, "bold"),
            anchor="w",
            justify="left",
        )
        self.weather_main_label.pack(side="left", padx=(8, 0))

        self.weather_suggestion_label = tk.Label(
            self.weather_frame,
            text=f"{self._get_text('weather_suggestion_prefix')} {self.weather_data.get('suggestion', '--')}",
            bg="#fff8e5",
            fg="#2f302b",
            font=(FONT_CHU, 9),
            wraplength=180,
            justify="left",
        )
        self.weather_suggestion_label.pack(anchor="w")

        self.weather_update_label = tk.Label(
            self.weather_frame,
            text="",
            bg="#fff8e5",
            fg="#7c7c7c",
            font=(FONT_CHU, 8),
            anchor="w",
            justify="left",
        )
        self.weather_update_label.pack(anchor="w", pady=(8, 0))

        # weather_data is already initialized at the start of tao_khung_thoi_tiet

    def cap_nhat_widget_thoi_tiet(self, weather=None):
        if weather is None:
            weather = getattr(self, "weather_data", {})
        icon = weather.get("icon") or self._chon_icon_thoi_tiet(
            weather.get("condition", ""), weather.get("temperature", "")
        )
        self.weather_icon_label.config(text=icon)
        self.weather_title_label.config(text=self._get_text("weather_title"))
        self.weather_main_label.config(
            text=f"{weather.get('temperature', '--')} | {weather.get('condition', '--')}"
        )
        self.weather_suggestion_label.config(
            text=f"{self._get_text('weather_suggestion_prefix')} {weather.get('suggestion', '--')}"
        )
        updated_text = weather.get("updated", "")
        if updated_text:
            self.weather_update_label.config(text=self._get_text("weather_updated").format(updated_text))
        else:
            self.weather_update_label.config(text="")
        if hasattr(self, "weather_refresh_button"):
            self.weather_refresh_button.config(text=self._get_text("weather_refresh"))

    def cap_nhat_thoi_tiet(self):
        self.weather_main_label.config(text=self._get_text("weather_fetching"))
        self.weather_suggestion_label.config(text="")
        self.weather_update_label.config(text="")

        def worker():
            weather = self.lay_du_lieu_thoi_tiet_tu_ai()
            self.weather_data = weather
            self.root.after(0, lambda: self.cap_nhat_widget_thoi_tiet(weather))

        threading.Thread(target=worker, daemon=True).start()

    def lay_du_lieu_thoi_tiet_tu_ai(self):
        api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_APIKEY") or CONFIG_API_KEY
        if not api_key:
            return self._fallback_weather_data()

        language = self.current_language.get()
        if language == "english":
            user_prompt = (
                "You are a weather assistant. Provide a short, accurate weather summary for Da Nang, Vietnam. "
                "Return only valid JSON with keys: temperature, condition, suggestion, icon. "
                "Use temperature in Celsius with °C, and choose a travel suggestion based on temperature and weather condition. "
                "If it is sunny and hot, recommend beaches or outdoor coastal areas. "
                "If it is rainy or stormy, recommend indoor museums, markets, or covered attractions. "
                "Choose an emoji icon that best matches the weather and temperature."
            )
        else:
            user_prompt = (
                "Bạn là một trợ lý thời tiết. Hãy cung cấp tóm tắt thời tiết chính xác cho Đà Nẵng, Việt Nam. "
                "Chỉ trả về JSON hợp lệ với các khóa: temperature, condition, suggestion, icon. "
                "Dùng nhiệt độ bằng °C và chọn gợi ý du lịch theo nhiệt độ cùng điều kiện thời tiết. "
                "Nếu trời nắng và nóng, gợi ý đi biển hoặc khu vực ven biển. "
                "Nếu trời mưa hoặc giông, gợi ý tham quan bảo tàng, chợ hoặc địa điểm có mái che. "
                "Chọn biểu tượng emoji phù hợp nhất với thời tiết và nhiệt độ."
            )

        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "You are a helpful assistant that outputs only JSON."},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 120,
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

        try:
            request = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=15) as response:
                response_text = response.read().decode("utf-8")
                data = json.loads(response_text)
                content = data["choices"][0]["message"]["content"]
                weather = self._parse_ai_weather_response(content)
                if weather:
                    weather["updated"] = datetime.now().strftime("%H:%M")
                    return weather
        except Exception:
            pass

        return self._fallback_weather_data()

    def _parse_ai_weather_response(self, text):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                weather = parsed
            else:
                weather = {}
        except Exception:
            weather = {}

        if not weather:
            try:
                lines = [line.strip() for line in text.splitlines() if line.strip()]
                for line in lines:
                    if ":" in line:
                        key, value = line.split(":", 1)
                        weather[key.strip().lower()] = value.strip()
            except Exception:
                weather = {}

        if weather:
            temperature = weather.get("temperature", weather.get("nhiệt độ", "--"))
            condition = weather.get("condition", weather.get("trạng thái", "--"))
            suggestion = weather.get("suggestion", weather.get("gợi ý", "")).strip()
            icon = weather.get("icon", "").strip()
            if not suggestion:
                suggestion = self._goi_y_du_lich_theo_thoi_tiet(condition, temperature)
            if not icon:
                icon = self._chon_icon_thoi_tiet(condition, temperature)
            return {
                "temperature": temperature,
                "condition": condition,
                "suggestion": suggestion,
                "icon": icon,
            }

        return None

    def _goi_y_du_lich_theo_thoi_tiet(self, condition, temperature):
        temp_value = self._lay_nhiet_do(temperature)
        condition_text = (condition or "").lower()
        if self.current_language.get() == "english":
            if any(keyword in condition_text for keyword in ["rain", "mưa", "storm", "stormy", "showers", "thunder", "giông", "dông"]):
                return "Carry an umbrella; visit museums or indoor markets."
            if any(keyword in condition_text for keyword in ["fog", "mist", "haze", "sương", "mù"]):
                return "Choose indoor sights and morning photography spots."
            if temp_value is None:
                return "Choose beach or indoor activities depending on current conditions."
            if temp_value >= 33:
                return "Visit the beach and Son Tra."
            if temp_value >= 28:
                return "Enjoy the beach or Han River area."
            if temp_value >= 24:
                return "Explore the Old Quarter and cultural attractions."
            if temp_value >= 20:
                return "Visit temples, museums, and food markets."
            if temp_value >= 15:
                return "Take a city walk and visit indoor sites."
            return "Stay warm with indoor attractions and markets."

        if any(keyword in condition_text for keyword in ["mưa", "rain", "storm", "stormy", "showers", "giông", "dông"]):
            return "Mang theo ô, tham quan bảo tàng hoặc chợ trong nhà."
        if any(keyword in condition_text for keyword in ["sương", "fog", "mist", "haze", "mù"]):
            return "Chọn tham quan trong nhà và chụp ảnh buổi sáng."
        if temp_value is None:
            return "Chọn đi biển hoặc hoạt động trong nhà tùy điều kiện hiện tại."
        if temp_value >= 33:
            return "Đi biển, Sơn Trà."
        if temp_value >= 28:
            return "Tắm biển hoặc dạo khu vực sông Hàn."
        if temp_value >= 24:
            return "Khám phá phố cổ và các điểm văn hóa."
        if temp_value >= 20:
            return "Thăm chùa, bảo tàng và chợ ẩm thực."
        if temp_value >= 15:
            return "Đi bộ khám phá thành phố và vào điểm trong nhà."
        return "Giữ ấm và tham quan bảo tàng, chợ trong nhà."

    def _lay_nhiet_do(self, temperature):
        if not temperature:
            return None
        temp_text = str(temperature)
        match = re.search(r"(-?\d+)\s*°?\s*C", temp_text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        match = re.search(r"(-?\d+)", temp_text)
        if match:
            return int(match.group(1))
        return None

    def _chon_icon_thoi_tiet(self, condition, temperature=None):
        condition_text = (condition or "").lower()
        temp_value = self._lay_nhiet_do(temperature)

        if any(keyword in condition_text for keyword in ["bão", "storm", "stormy", "thunder", "giông", "dông"]):
            return "⛈️"
        if any(keyword in condition_text for keyword in ["mưa", "rain", "showers", "drizzle"]):
            return "🌧️"
        if any(keyword in condition_text for keyword in ["tuyết", "snow", "flurries"]):
            return "🌨️"
        if any(keyword in condition_text for keyword in ["sương", "fog", "mist", "haze", "sương mù"]):
            return "🌫️"
        if any(keyword in condition_text for keyword in ["gió", "wind", "breezy"]):
            return "🌬️"
        if any(keyword in condition_text for keyword in ["mây", "cloud", "cloudy", "overcast"]):
            if temp_value is not None and temp_value >= 25:
                return "⛅"
            return "☁️"
        if any(keyword in condition_text for keyword in ["quang", "sunny", "clear", "nắng"]):
            if temp_value is not None:
                if temp_value >= 38:
                    return "☀️🔥"
                if temp_value >= 33:
                    return "☀️"
                if temp_value >= 28:
                    return "🌞"
                if temp_value >= 24:
                    return "🌤️"
                return "🌥️"
            return "☀️"
        if any(keyword in condition_text for keyword in ["nóng", "hot"]):
            return "🔥"
        if any(keyword in condition_text for keyword in ["mát", "cool", "pleasant"]):
            return "🌤️"

        if temp_value is not None:
            if temp_value <= 0:
                return "❄️"
            if temp_value <= 10:
                return "🥶"
            if temp_value <= 15:
                return "🌧️"
            if temp_value <= 20:
                return "🌥️"
            if temp_value <= 25:
                return "⛅"
            if temp_value <= 30:
                return "🌤️"
            if temp_value <= 33:
                return "☀️"
            return "☀️🔥"

        return "☀️"

    def _fallback_weather_data(self):
        if self.current_language.get() == "english":
            return {
                "temperature": "32°C",
                "condition": "Sunny",
                "suggestion": "Go to the beach, Son Tra",
                "icon": "☀️",
                "updated": datetime.now().strftime("%H:%M"),
            }
        return {
            "temperature": "32°C",
            "condition": "Nắng",
            "suggestion": "Đi biển, Sơn Trà",
            "icon": "☀️",
            "updated": datetime.now().strftime("%H:%M"),
        }

    def tao_khung_chinh(self):
        self.khung_banner = tk.Frame(self.root, bg="#c96b2c", height=140)
        self.khung_banner.pack(fill="x")
        self.khung_banner.pack_propagate(False)

        # Banner content frame
        khung_banner_content = tk.Frame(self.khung_banner, bg="#c96b2c")
        khung_banner_content.pack(fill="both", expand=True, padx=26, pady=(22, 12))
        
        tk.Label(
            khung_banner_content,
            text=self._get_text("app_title"),
            bg="#c96b2c",
            fg="white",
            font=(FONT_CHU, 22, "bold"),
        ).pack(side="left", anchor="w")

        # Right-side banner area for weather and language selector
        banner_right = tk.Frame(khung_banner_content, bg="#c96b2c")
        banner_right.pack(side="right", anchor="e")

        weather_container = tk.Frame(banner_right, bg="#c96b2c")
        weather_container.pack(side="left", anchor="n", padx=(0, 12))
        self.tao_khung_thoi_tiet(weather_container)

        right_controls = tk.Frame(banner_right, bg="#c96b2c")
        right_controls.pack(side="left", anchor="n")

        khung_language = tk.Frame(right_controls, bg="#c96b2c")
        khung_language.pack(anchor="e")
        
        tk.Label(
            khung_language,
            text=self._get_text("language") + ":",
            bg="#c96b2c",
            fg="white",
            font=(FONT_CHU, 10),
        ).pack(side="left", padx=(0, 8))
        
        # Create a StringVar to hold the display name
        self.language_display = tk.StringVar(value=LANGUAGE_DISPLAY_NAMES["vietnamese"])
        language_combo = ttk.Combobox(
            khung_language,
            textvariable=self.language_display,
            values=[LANGUAGE_DISPLAY_NAMES[lang] for lang in ["vietnamese", "english"]],
            state="readonly",
            width=11,
            font=(FONT_CHU, 10),
        )
        language_combo.pack(side="left")
        language_combo.bind("<<ComboboxSelected>>", self.doi_ngon_ngu)

        self.weather_refresh_button = ttk.Button(
            right_controls,
            text=self._get_text("weather_refresh"),
            style="Light.TButton",
            command=self.cap_nhat_thoi_tiet,
        )
        self.weather_refresh_button.pack(anchor="e", pady=(8, 0))

        # Initial weather display after refresh button exists
        self.cap_nhat_widget_thoi_tiet(self.weather_data)
        self.cap_nhat_thoi_tiet()

        khung_than = ttk.Frame(self.root, style="Content.TFrame")
        khung_than.pack(fill="both", expand=True)

        self.sidebar = ttk.Frame(khung_than, style="Sidebar.TFrame", width=250)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = ttk.Frame(khung_than, style="Content.TFrame")
        self.content.pack(side="left", fill="both", expand=True, padx=18, pady=18)

        self.tao_sidebar()
        self.tao_thanh_trang_thai()
    
    def doi_ngon_ngu(self, _event=None):
        """Handle language change."""
        # Convert display name back to language code
        display_name = self.language_display.get()
        for lang_code, display in LANGUAGE_DISPLAY_NAMES.items():
            if display == display_name:
                self.current_language.set(lang_code)
                break
        # Update window title
        self.root.title(self._get_text("app_title"))
        # Refresh current view
        if hasattr(self, 'sidebar'):
            self.tao_sidebar()
            self.hien_thi_gioi_thieu()
        if hasattr(self, 'weather_data'):
            self.weather_data = self._fallback_weather_data()
            self.cap_nhat_widget_thoi_tiet(self.weather_data)
            self.cap_nhat_thoi_tiet()

    def tao_sidebar(self):
        # Clear sidebar first
        for widget in self.sidebar.winfo_children():
            widget.destroy()
        
        tk.Label(
            self.sidebar,
            text=self._get_text("navigation"),
            bg="#173f35",
            fg="#f6e7d1",
            font=(FONT_CHU, 18, "bold"),
        ).pack(anchor="w", padx=20, pady=(24, 8))

        tk.Label(
            self.sidebar,
            text=self._get_text("select_feature"),
            bg="#173f35",
            fg="#bdd2c8",
            font=(FONT_CHU, 10),
        ).pack(anchor="w", padx=20, pady=(0, 18))

        nut = [
            (self._get_text("intro"), self.hien_thi_gioi_thieu),
            (self._get_text("overview"), self.hien_thi_tong_quan),
            (self._get_text("explore"), self.hien_thi_kham_pha),
            (self._get_text("itinerary"), self.hien_thi_lich_trinh),
            (self._get_text("food"), self.hien_thi_am_thuc),
            (self._get_text("experience"), self.hien_thi_kinh_nghiem),
            (self._get_text("stats"), self.hien_thi_thong_ke),
        ]

        for ten, lenh in nut:
            ttk.Button(self.sidebar, text=ten, style="Nav.TButton", command=lenh).pack(fill="x", padx=18, pady=6)

        tk.Frame(self.sidebar, bg="#3c695d", height=2).pack(fill="x", padx=18, pady=22)
        tk.Label(
            self.sidebar,
            text="",
            bg="#173f35",
            fg="#dce7e2",
            justify="left",
            font=(FONT_CHU, 10),
        ).pack(anchor="w", padx=20)

    def tao_thanh_trang_thai(self):
        self.thanh_trang_thai = tk.Label(
            self.root,
            textvariable=self.trang_thai_var,
            bg="#e8ddd0",
            fg="#173f35",
            anchor="w",
            padx=16,
            pady=8,
            font=(FONT_CHU, 10),
        )
        self.thanh_trang_thai.pack(fill="x", side="bottom")

    def xoa_noi_dung(self):
        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")
        for widget in self.content.winfo_children():
            widget.destroy()

    def tao_the(self, parent, title, body=None):
        card = ttk.Frame(parent, style="Card.TFrame", padding=18)
        card.pack(fill="x", pady=8)
        ttk.Label(card, text=title, style="TitleCard.TLabel").pack(anchor="w")
        if body:
            ttk.Label(card, text=body, style="Body.TLabel").pack(anchor="w", pady=(8, 0))
        return card

    def tao_tieu_de_trang(self, tieu_de, mo_ta=""):
        ttk.Label(self.content, text=tieu_de, style="Header.TLabel").pack(anchor="w")
        if mo_ta:
            ttk.Label(self.content, text=mo_ta, style="SubHeader.TLabel").pack(anchor="w", pady=(4, 18))

    def tao_khung_cuon(self):
        khung_cuon = tk.Frame(self.content, bg="#f4efe6")
        khung_cuon.pack(fill="both", expand=True)

        canvas = tk.Canvas(khung_cuon, bg="#f4efe6", highlightthickness=0)
        thanh_cuon = tk.Scrollbar(khung_cuon, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=thanh_cuon.set)

        thanh_cuon.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        noi_dung_cuon = ttk.Frame(canvas, style="Content.TFrame")
        cua_so_noi_dung = canvas.create_window((0, 0), window=noi_dung_cuon, anchor="nw")

        def cap_nhat_vung_cuon(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def cap_nhat_do_rong(event):
            canvas.itemconfig(cua_so_noi_dung, width=event.width)

        def cuon_chuot(event):
            if not canvas.winfo_exists():
                return
            if getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0:
                canvas.yview_scroll(-1, "units")
            else:
                canvas.yview_scroll(1, "units")

        noi_dung_cuon.bind("<Configure>", cap_nhat_vung_cuon)
        canvas.bind("<Configure>", cap_nhat_do_rong)
        self.root.bind_all("<MouseWheel>", cuon_chuot)
        self.root.bind_all("<Button-4>", cuon_chuot)
        self.root.bind_all("<Button-5>", cuon_chuot)

        return noi_dung_cuon

    def hien_thi_gioi_thieu(self):
        self.xoa_noi_dung()
        self.tao_tieu_de_trang(
            self._get_text("intro_title"),
        )

        noi_dung_cuon = self.tao_khung_cuon()

        intro_data = THONG_TIN_GIOI_THIEU_EN if self.current_language.get() == "english" else THONG_TIN_GIOI_THIEU
        the_chinh = self.tao_the(
            noi_dung_cuon,
            self._get_text("intro_objective"),
            intro_data,
        )

        khung_diem_nhan = tk.Frame(the_chinh, bg="#fffaf2")
        khung_diem_nhan.pack(fill="x", pady=(14, 0))

        mucs = [
            (self._get_text("friendly"), self._get_text("friendly_desc")),
            (self._get_text("complete"), self._get_text("complete_desc")),
        ]
        for tieu_de, noi_dung in mucs:
            box = tk.Frame(khung_diem_nhan, bg="#efe1cf", padx=14, pady=12)
            box.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(box, text=tieu_de, bg="#efe1cf", fg="#7c4a23", font=(FONT_CHU, 12, "bold")).pack(anchor="w")
            tk.Label(box, text=noi_dung, bg="#efe1cf", fg="#2f302b", justify="left", wraplength=180, font=(FONT_CHU, 10)).pack(anchor="w", pady=(6, 0))

        self.tao_the(
            noi_dung_cuon,
            self._get_text("demo_title"),
            self._get_text("demo_guide"),
        )
        self.trang_thai_var.set(self._get_text("status_intro"))

    def hien_thi_tong_quan(self):
        self.xoa_noi_dung()
        self.tao_tieu_de_trang(
            self._get_text("overview_title"),
            self._get_text("overview_desc"),
        )

        noi_dung_cuon = self.tao_khung_cuon()
        
        # Use language-appropriate overview data
        thong_tin = THONG_TIN_TONG_QUAN_EN if self.current_language.get() == "english" else THONG_TIN_TONG_QUAN
        
        for tieu_de, noi_dung in thong_tin:
            self.tao_the(noi_dung_cuon, tieu_de, noi_dung)

        self.trang_thai_var.set(self._get_text("status_overview"))

    def hien_thi_kham_pha(self):
        self.xoa_noi_dung()
        self.tao_tieu_de_trang(
            self._get_text("explore"),
            self._get_text("hint_explore"),
        )

        tk.Label(
            self.content,
            text=self._get_text("note_explore"),
            bg="#fff4df",
            fg="#7c4a23",
            justify="left",
            wraplength=820,
            padx=14,
            pady=10,
            font=(FONT_CHU, 10, "italic"),
        ).pack(fill="x", pady=(0, 12))

        khung_tim = ttk.Frame(self.content, style="Content.TFrame")
        khung_tim.pack(fill="x", pady=(0, 12))

        self.search_entry = tk.Entry(
            khung_tim,
            textvariable=self.search_var,
            font=(FONT_CHU, 11),
            relief="flat",
            bg="white",
            fg="#173f35",
            insertbackground="#173f35",
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=8)

        ttk.Button(khung_tim, text=self._get_text("search"), style="Action.TButton", command=self.tim_kiem_dia_diem).pack(side="left", padx=10)
        ttk.Button(khung_tim, text=self._get_text("show_all"), style="Light.TButton", command=self.hien_tat_ca_dia_diem).pack(side="left")

        khung_du_lieu = ttk.Frame(self.content, style="Content.TFrame")
        khung_du_lieu.pack(fill="both", expand=True)

        khung_trai = tk.Frame(khung_du_lieu, bg="#efe6da", width=270, padx=10, pady=10)
        khung_trai.pack(side="left", fill="y")
        khung_trai.pack_propagate(False)

        tk.Label(
            khung_trai,
            text=self._get_text("list_places"),
            bg="#efe6da",
            fg="#173f35",
            font=(FONT_CHU, 14, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        self.listbox = tk.Listbox(
            khung_trai,
            width=28,
            height=20,
            font=(FONT_CHU, 11),
            bg="#fffaf2",
            fg="#bf6d2e",
            selectbackground="#c96b2c",
            selectforeground="white",
            activestyle="none",
            relief="flat",
            highlightthickness=0,
        )
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.khi_chon_dia_diem)

        self.nhan_ket_qua = tk.Label(
            khung_trai,
            text="8 địa điểm sẵn sàng để khám phá.",
            bg="#efe6da",
            fg="#7c4a23",
            justify="left",
            wraplength=250,
            font=(FONT_CHU, 10),
        )
        self.nhan_ket_qua.pack(anchor="w", pady=(10, 0))

        self.khung_chi_tiet_ngoai = tk.Frame(
            khung_du_lieu,
            bg="#fffaf2",
            width=620,
            highlightbackground="#decdb7",
            highlightthickness=1,
        )
        self.khung_chi_tiet_ngoai.pack(side="left", fill="both", expand=True, padx=(16, 0))
        self.do_rong_wrap_chi_tiet = 560
        self.nhan_wrap_chi_tiet = []
        self.canvas_chi_tiet = tk.Canvas(self.khung_chi_tiet_ngoai, bg="#fffaf2", highlightthickness=0)
        thanh_cuon_chi_tiet = tk.Scrollbar(
            self.khung_chi_tiet_ngoai,
            orient="vertical",
            command=self.canvas_chi_tiet.yview,
        )
        self.canvas_chi_tiet.configure(yscrollcommand=thanh_cuon_chi_tiet.set)
        thanh_cuon_chi_tiet.pack(side="right", fill="y")
        self.canvas_chi_tiet.pack(side="left", fill="both", expand=True)

        self.khung_chi_tiet = tk.Frame(self.canvas_chi_tiet, bg="#fffaf2", padx=22, pady=22)
        self.cua_so_chi_tiet = self.canvas_chi_tiet.create_window(
            (0, 0),
            window=self.khung_chi_tiet,
            anchor="nw",
        )

        def cap_nhat_vung_cuon_chi_tiet(_event=None):
            self.canvas_chi_tiet.configure(scrollregion=self.canvas_chi_tiet.bbox("all"))

        def cap_nhat_do_rong_chi_tiet(event):
            self.do_rong_wrap_chi_tiet = max(event.width - 70, 260)
            self.canvas_chi_tiet.itemconfig(self.cua_so_chi_tiet, width=event.width)
            for nhan in list(self.nhan_wrap_chi_tiet):
                if nhan.winfo_exists():
                    nhan.config(wraplength=self.do_rong_wrap_chi_tiet)
                else:
                    self.nhan_wrap_chi_tiet.remove(nhan)

        def cuon_chi_tiet(event):
            if getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0:
                self.canvas_chi_tiet.yview_scroll(-1, "units")
            else:
                self.canvas_chi_tiet.yview_scroll(1, "units")
            return "break"

        def dang_ky_cuon_chi_tiet(widget):
            widget.bind("<MouseWheel>", cuon_chi_tiet)
            widget.bind("<Button-4>", cuon_chi_tiet)
            widget.bind("<Button-5>", cuon_chi_tiet)

        def dang_ky_wrap_chi_tiet(widget):
            widget.config(wraplength=self.do_rong_wrap_chi_tiet)
            self.nhan_wrap_chi_tiet.append(widget)

        self.dang_ky_cuon_chi_tiet = dang_ky_cuon_chi_tiet
        self.dang_ky_wrap_chi_tiet = dang_ky_wrap_chi_tiet
        self.canvas_chi_tiet.bind("<Configure>", cap_nhat_do_rong_chi_tiet)
        self.khung_chi_tiet.bind("<Configure>", cap_nhat_vung_cuon_chi_tiet)
        for widget in (self.khung_chi_tiet_ngoai, self.canvas_chi_tiet, self.khung_chi_tiet):
            self.dang_ky_cuon_chi_tiet(widget)

        self.khung_anh = tk.Frame(
            self.khung_chi_tiet,
            bg="#efe1cf",
            height=280,
            highlightbackground="#decdb7",
            highlightthickness=1,
        )
        self.khung_anh.pack(fill="x")
        self.khung_anh.pack_propagate(False)
        self.dang_ky_cuon_chi_tiet(self.khung_anh)

        self.nhan_anh = tk.Label(
            self.khung_anh,
            text=self._get_text("image_placeholder"),
            bg="#efe1cf",
            fg="#7c4a23",
            justify="center",
            font=(FONT_CHU, 13, "bold"),
            wraplength=self.do_rong_wrap_chi_tiet,
        )
        self.nhan_anh.pack(fill="both", expand=True)
        self.dang_ky_cuon_chi_tiet(self.nhan_anh)
        self.dang_ky_wrap_chi_tiet(self.nhan_anh)

        self.nhan_anh_phu = tk.Label(
            self.khung_chi_tiet,
            text=self._get_text("image_tip"),
            bg="#fffaf2",
            fg="#9a6b45",
            anchor="w",
            justify="left",
            font=(FONT_CHU, 10),
            wraplength=self.do_rong_wrap_chi_tiet,
        )
        self.nhan_anh_phu.pack(anchor="w", fill="x", pady=(8, 12))
        self.dang_ky_cuon_chi_tiet(self.nhan_anh_phu)
        self.dang_ky_wrap_chi_tiet(self.nhan_anh_phu)

        self.ten_chi_tiet = tk.Label(
            self.khung_chi_tiet,
            text=self._get_text("select_place"),
            bg="#fffaf2",
            fg="#173f35",
            font=(FONT_CHU, 20, "bold"),
            justify="left",
            anchor="w",
            wraplength=self.do_rong_wrap_chi_tiet,
        )
        self.ten_chi_tiet.pack(anchor="w", fill="x")
        self.dang_ky_cuon_chi_tiet(self.ten_chi_tiet)
        self.dang_ky_wrap_chi_tiet(self.ten_chi_tiet)

        self.loai_chi_tiet = tk.Label(
            self.khung_chi_tiet,
            text=self._get_text("info_here"),
            bg="#fffaf2",
            fg="#bf6d2e",
            font=(FONT_CHU, 12, "bold"),
            justify="left",
            anchor="w",
            wraplength=self.do_rong_wrap_chi_tiet,
        )
        self.loai_chi_tiet.pack(anchor="w", fill="x", pady=(6, 16))
        self.dang_ky_cuon_chi_tiet(self.loai_chi_tiet)
        self.dang_ky_wrap_chi_tiet(self.loai_chi_tiet)

        self.khung_noi_dung_chi_tiet = tk.Frame(self.khung_chi_tiet, bg="#fffaf2")
        self.khung_noi_dung_chi_tiet.pack(fill="x")
        self.dang_ky_cuon_chi_tiet(self.khung_noi_dung_chi_tiet)

        self.khung_chi_tiet_ngoai.update_idletasks()
        self.ds_hien_thi = list(self.ds_dia_diem)
        self.cap_nhat_listbox()
        self.trang_thai_var.set(self._get_text("status_explore"))

    def hien_thi_lich_trinh(self):
        self.xoa_noi_dung()
        self.tao_tieu_de_trang(
            self._get_text("itinerary_title"),
            self._get_text("itinerary_desc"),
        )

        khung = tk.Frame(self.content, bg="#fffaf2", padx=18, pady=14)
        khung.pack(fill="both", expand=True)

        khung_nhap = tk.Frame(khung, bg="#fffaf2")
        khung_nhap.pack(fill="x", pady=(0, 14))

        tk.Label(
            khung_nhap,
            text=self._get_text("itinerary_input_label"),
            bg="#fffaf2",
            fg="#173f35",
            font=(FONT_CHU, 12, "bold"),
        ).pack(side="left", anchor="w")

        self.itinerary_days_var = tk.StringVar(value="")
        entry_lich_trinh = tk.Entry(
            khung_nhap,
            textvariable=self.itinerary_days_var,
            font=(FONT_CHU, 12),
            width=4,
            justify="center",
            relief="solid",
            bd=1,
            highlightthickness=0,
            bg="#ffffff",
            fg="#2f302b",
        )
        entry_lich_trinh.pack(side="left", padx=(10, 10), ipady=4)

        ttk.Button(
            khung_nhap,
            text=self._get_text("itinerary_input_button"),
            style="Action.TButton",
            command=self.cap_nhat_lich_trinh
        ).pack(side="left")

        thanh_cuon = tk.Scrollbar(khung)
        thanh_cuon.pack(side="right", fill="y")

        self.noi_dung_lich_trinh = tk.Text(
            khung,
            wrap="word",
            bg="#fffaf2",
            fg="#2f302b",
            relief="flat",
            font=(FONT_CHU, 11),
            padx=4,
            pady=4,
            yscrollcommand=thanh_cuon.set,
        )
        self.noi_dung_lich_trinh.pack(side="left", fill="both", expand=True)
        thanh_cuon.config(command=self.noi_dung_lich_trinh.yview)

        self.noi_dung_lich_trinh.tag_configure("tieu_de", font=(FONT_CHU, 15, "bold"), foreground="#173f35", spacing1=10, spacing3=6)
        self.noi_dung_lich_trinh.tag_configure(
            "mo_ta",
            font=(FONT_CHU, 12, "bold"),
            foreground="#7c4a23",
            spacing1=4,
            spacing3=8,
            rmargin=18,
        )
        self.noi_dung_lich_trinh.tag_configure("dong", font=(FONT_CHU, 11), foreground="#2f302b", spacing3=3, lmargin1=18, lmargin2=36)

        self.noi_dung_lich_trinh.configure(state="disabled")
        self.trang_thai_var.set(self._get_text("status_itinerary"))

    def cap_nhat_lich_trinh(self):
        try:
            so_ngay = int(self.itinerary_days_var.get().strip())
        except ValueError:
            so_ngay = None

        lich_trinh_data = LICH_TRINH_DU_LICH_EN if self.current_language.get() == "english" else LICH_TRINH_DU_LICH
        if so_ngay == 1:
            phan_chon = lich_trinh_data[0:1]
        elif so_ngay == 2:
            phan_chon = lich_trinh_data[1:3]
        elif so_ngay == 3:
            phan_chon = lich_trinh_data[3:7]
        else:
            phan_chon = None

        self.noi_dung_lich_trinh.configure(state="normal")
        self.noi_dung_lich_trinh.delete("1.0", tk.END)

        if phan_chon is None:
            self.noi_dung_lich_trinh.insert(tk.END, self._get_text("itinerary_invalid"))
            self.noi_dung_lich_trinh.configure(state="disabled")
            return

        for muc in phan_chon:
            if muc["tieu_de"]:
                self.noi_dung_lich_trinh.insert(tk.END, muc["tieu_de"] + "\n", "tieu_de")
            if muc["mo_ta"]:
                self.noi_dung_lich_trinh.insert(tk.END, muc["mo_ta"] + "\n", "mo_ta")
            for dong in muc["noi_dung"]:
                self.noi_dung_lich_trinh.insert(tk.END, "• " + dong + "\n", "dong")
            self.noi_dung_lich_trinh.insert(tk.END, "\n")

        self.noi_dung_lich_trinh.configure(state="disabled")

    def hien_thi_am_thuc(self):
        self.xoa_noi_dung()
        self.tao_tieu_de_trang(
            self._get_text("food_title"),
            self._get_text("food_desc"),
        )

        khung = tk.Frame(self.content, bg="#fffaf2", padx=18, pady=14)
        khung.pack(fill="both", expand=True)

        thanh_cuon = tk.Scrollbar(khung)
        thanh_cuon.pack(side="right", fill="y")

        noi_dung = tk.Text(
            khung,
            wrap="word",
            bg="#fffaf2",
            fg="#2f302b",
            relief="flat",
            font=(FONT_CHU, 11),
            padx=4,
            pady=4,
            yscrollcommand=thanh_cuon.set,
        )
        noi_dung.pack(side="left", fill="both", expand=True)
        thanh_cuon.config(command=noi_dung.yview)

        noi_dung.tag_configure("tieu_de", font=(FONT_CHU, 14, "bold"), foreground="#173f35", spacing1=8, spacing3=5, justify="center")
        noi_dung.tag_configure("dong", font=(FONT_CHU, 11), foreground="#2f302b", spacing3=3, lmargin1=18, lmargin2=36, justify="left")
        noi_dung.tag_configure("mon_an_bold", font=(FONT_CHU, 11, "bold"), foreground="#2f302b", justify="left")

        am_thuc_data = AM_THUC_EN if self.current_language.get() == "english" else AM_THUC
        for nhom in am_thuc_data:
            noi_dung.insert(tk.END, nhom["vung"] + "\n", "tieu_de")
            noi_dung.insert(tk.END, nhom["mo_ta"] + "\n\n", "dong")
            for mon in nhom["mon_an"]:
                if ": " in mon:
                    ten_mon, mo_ta_mon = mon.split(": ", 1)
                    noi_dung.insert(tk.END, "• " + ten_mon + ": ", "mon_an_bold")
                    noi_dung.insert(tk.END, mo_ta_mon + "\n", "dong")
                else:
                    noi_dung.insert(tk.END, "• " + mon + "\n", "dong")
            noi_dung.insert(tk.END, "\n", "dong")

        noi_dung.config(state="disabled")

    def hien_thi_kinh_nghiem(self):
        self.xoa_noi_dung()
        self.tao_tieu_de_trang(
            self._get_text("experience_title"),
            self._get_text("experience_desc"),
        )

        khung = tk.Frame(self.content, bg="#fffaf2", padx=18, pady=14)
        khung.pack(fill="both", expand=True)

        thanh_cuon = tk.Scrollbar(khung)
        thanh_cuon.pack(side="right", fill="y")

        noi_dung = tk.Text(
            khung,
            wrap="word",
            bg="#fffaf2",
            fg="#2f302b",
            relief="flat",
            font=(FONT_CHU, 11),
            padx=4,
            pady=4,
            yscrollcommand=thanh_cuon.set,
        )
        noi_dung.pack(side="left", fill="both", expand=True)
        thanh_cuon.config(command=noi_dung.yview)

        noi_dung.tag_configure("tieu_de", font=(FONT_CHU, 14, "bold"), foreground="#173f35", spacing1=8, spacing3=5)
        noi_dung.tag_configure("dong", font=(FONT_CHU, 11), foreground="#2f302b", spacing3=3, lmargin1=18, lmargin2=36)

        kinh_nghiem_data = KINH_NGHIEM_EN if self.current_language.get() == "english" else KINH_NGHIEM
        for nhom in kinh_nghiem_data:
            noi_dung.insert(tk.END, nhom["tieu_de"] + "\n", "tieu_de")
            for meo in nhom["noi_dung"]:
                noi_dung.insert(tk.END, "• " + meo + "\n", "dong")

        self.trang_thai_var.set(self._get_text("status_experience"))

    def hien_thi_thong_ke(self):
        self.xoa_noi_dung()
        self.tao_tieu_de_trang(self._get_text("stats"), self._get_text("quick_stats"))

        tong_dia_diem = len(self.ds_dia_diem)
        diem_5_sao = sum(1 for d in self.ds_dia_diem if d.muc_do_noi_bat >= 5)
        nhom_van_hoa = sum(1 for d in self.ds_dia_diem if self._phan_nhom_dia_diem(d.loai) == "culture")
        nhom_sinh_thai = sum(1 for d in self.ds_dia_diem if self._phan_nhom_dia_diem(d.loai) == "nature")
        nhom_bien_dao = sum(1 for d in self.ds_dia_diem if self._phan_nhom_dia_diem(d.loai) == "beach")
        tong_nhom_khac = sum(1 for d in self.ds_dia_diem if self._phan_nhom_dia_diem(d.loai) == "other")

        khung = tk.Frame(self.content, bg="#f4efe6")
        khung.pack(fill="x")

        thong_ke = [
            (self._get_text("total_places"), str(tong_dia_diem), "#efe1cf"),
            (self._get_text("five_stars"), str(diem_5_sao), "#e3eedb"),
            (self._get_text("culture_group"), str(nhom_van_hoa), "#dfe7f5"),
            (self._get_text("nature_group"), str(nhom_sinh_thai), "#f5dfd3"),
            (self._get_text("beach_group"), str(nhom_bien_dao), "#f2dfd0"),
        ]

        for tieu_de, gia_tri, mau in thong_ke:
            box = tk.Frame(khung, bg=mau, padx=16, pady=14)
            box.pack(side="left", fill="both", expand=True, padx=6, pady=6)
            tk.Label(box, text=tieu_de, bg=mau, fg="#7c4a23", font=(FONT_CHU, 11, "bold")).pack(anchor="w")
            tk.Label(box, text=gia_tri, bg=mau, fg="#173f35", font=(FONT_CHU, 20, "bold")).pack(anchor="w", pady=(6, 0))

        card = self.tao_the(self.content, self._get_text("place_groups"))
        ttk.Label(card, text=f"{self._get_text('culture_category')}: {nhom_van_hoa}", style="StatLabel.TLabel").pack(anchor="w", pady=3)
        ttk.Label(card, text=f"{self._get_text('eco_category')}: {nhom_sinh_thai}", style="StatLabel.TLabel").pack(anchor="w", pady=3)
        ttk.Label(card, text=f"{self._get_text('sea_category')}: {nhom_bien_dao}", style="StatLabel.TLabel").pack(anchor="w", pady=3)

        breakdown = self.tao_the(self.content, self._get_text("category_breakdown_title"))
        ttk.Label(breakdown, text=f"{self._get_text('culture_group')}: {nhom_van_hoa}", style="StatLabel.TLabel").pack(anchor="w", pady=2)
        ttk.Label(breakdown, text=f"{self._get_text('nature_group')}: {nhom_sinh_thai}", style="StatLabel.TLabel").pack(anchor="w", pady=2)
        ttk.Label(breakdown, text=f"{self._get_text('beach_group')}: {nhom_bien_dao}", style="StatLabel.TLabel").pack(anchor="w", pady=2)
        ttk.Label(breakdown, text=f"{self._get_text('entertainment_group')}: {sum(1 for d in self.ds_dia_diem if self._phan_nhom_dia_diem(d.loai) == 'entertainment')}", style="StatLabel.TLabel").pack(anchor="w", pady=2)
        ttk.Label(breakdown, text=f"{self._get_text('landmark_group')}: {sum(1 for d in self.ds_dia_diem if self._phan_nhom_dia_diem(d.loai) == 'landmark')}", style="StatLabel.TLabel").pack(anchor="w", pady=2)
        ttk.Label(breakdown, text=f"{self._get_text('market_group')}: {sum(1 for d in self.ds_dia_diem if self._phan_nhom_dia_diem(d.loai) == 'market')}", style="StatLabel.TLabel").pack(anchor="w", pady=2)
        if tong_nhom_khac:
            ttk.Label(breakdown, text=f"{self._get_text('other_group')}: {tong_nhom_khac}", style="StatLabel.TLabel").pack(anchor="w", pady=2)

        canvas = tk.Canvas(card, bg="#fffaf2", height=180, highlightthickness=0)
        canvas.pack(fill="x", pady=(16, 0))
        self.ve_bieu_do(canvas, [nhom_van_hoa, nhom_sinh_thai, nhom_bien_dao], [self._get_text("chart_culture"), self._get_text("chart_eco"), self._get_text("chart_sea")])

        self.trang_thai_var.set(self._get_text("status_stats"))

    def cap_nhat_listbox(self):
        self.listbox.delete(0, tk.END)
        for dia_diem in self.ds_hien_thi:
            ten_hien_thi = self._get_place_name(dia_diem)
            nhan = f"{ten_hien_thi}  |  {'★' * dia_diem.muc_do_noi_bat}"
            self.listbox.insert(tk.END, nhan)

        if self.ds_hien_thi:
            self.listbox.selection_set(0)
            self.hien_thi_chi_tiet(self.ds_hien_thi[0])
            self.nhan_ket_qua.config(text=self._get_text("places_found", len(self.ds_hien_thi)))
        else:
            self.hien_thi_chi_tiet(None)
            self.nhan_ket_qua.config(text=self._get_text("no_places"))

    def hien_thi_chi_tiet(self, dia_diem):
        for widget in self.khung_noi_dung_chi_tiet.winfo_children():
            widget.destroy()

        def them_nhan(parent, **kwargs):
            kwargs.setdefault("anchor", "w")
            kwargs.setdefault("wraplength", self.do_rong_wrap_chi_tiet)
            label = tk.Label(parent, **kwargs)
            label.pack(anchor="w", fill="x")
            if hasattr(self, "dang_ky_cuon_chi_tiet"):
                self.dang_ky_cuon_chi_tiet(label)
            if hasattr(self, "dang_ky_wrap_chi_tiet"):
                self.dang_ky_wrap_chi_tiet(label)
            return label

        def them_muc(tieu_de, gia_tri):
            khung_muc = tk.Frame(self.khung_noi_dung_chi_tiet, bg="#fffaf2")
            khung_muc.pack(fill="x", pady=(0, 14))
            if hasattr(self, "dang_ky_cuon_chi_tiet"):
                self.dang_ky_cuon_chi_tiet(khung_muc)

            them_nhan(
                khung_muc,
                text=f"{tieu_de}:",
                bg="#fffaf2",
                fg="#173f35",
                justify="left",
                font=(FONT_CHU, 11, "bold"),
            )
            them_nhan(
                khung_muc,
                text=gia_tri,
                bg="#fffaf2",
                fg="#2f302b",
                justify="left",
                font=(FONT_CHU, 11),
            )

        def them_link_youtube(link):
            khung_muc = tk.Frame(self.khung_noi_dung_chi_tiet, bg="#fffaf2")
            khung_muc.pack(fill="x", pady=(0, 14))
            if hasattr(self, "dang_ky_cuon_chi_tiet"):
                self.dang_ky_cuon_chi_tiet(khung_muc)

            them_nhan(
                khung_muc,
                text=self._get_text("youtube_video"),
                bg="#fffaf2",
                fg="#173f35",
                justify="left",
                font=(FONT_CHU, 11, "bold"),
            )
            nhan_link = them_nhan(
                khung_muc,
                text=link,
                bg="#fffaf2",
                fg="#0b66c3",
                justify="left",
                font=(FONT_CHU, 11, "underline"),
                cursor="hand2",
            )
            nhan_link.bind("<Button-1>", lambda _event, url=link: webbrowser.open_new_tab(url))

        if dia_diem is None:
            self.cap_nhat_khung_anh(None)
            self.ten_chi_tiet.config(text=self._get_text("no_data"))
            self.loai_chi_tiet.config(text=self._get_text("try_other"))
            them_muc(
                "Gợi ý",
                self._get_text("no_data_hint"),
            )
            self.khung_chi_tiet.update_idletasks()
            self.canvas_chi_tiet.configure(scrollregion=self.canvas_chi_tiet.bbox("all"))
            self.canvas_chi_tiet.yview_moveto(0)
            return

        self.cap_nhat_khung_anh(dia_diem)
        ten_hien_thi = self._get_place_name(dia_diem)
        self.ten_chi_tiet.config(text=ten_hien_thi)
        self.loai_chi_tiet.config(text=f"{self._get_place_field(dia_diem, 'loai')} | {self._get_text('attractiveness', '★' * dia_diem.muc_do_noi_bat)}")

        noi_dung = [
            (self._get_text("address"), self._get_place_field(dia_diem, "dia_chi")),
            (self._get_text("description"), self._get_place_field(dia_diem, "mo_ta")),
            (self._get_text("hours"), self._get_place_field(dia_diem, "gio_mo_cua")),
            (self._get_text("cost"), self._get_place_field(dia_diem, "chi_phi")),
            (self._get_text("recommended_time"), self._get_place_field(dia_diem, "thoi_gian_de_xuat")),
            (self._get_text("highlights"), self._get_place_field(dia_diem, "hoat_dong_noi_bat")),
            (self._get_text("suitable_for"), self._get_place_field(dia_diem, "phu_hop")),
        ]

        for tieu_de, gia_tri in noi_dung:
            them_muc(tieu_de, gia_tri)

        if dia_diem.link_youtube:
            them_link_youtube(dia_diem.link_youtube)

        self.khung_chi_tiet.update_idletasks()
        self.canvas_chi_tiet.configure(scrollregion=self.canvas_chi_tiet.bbox("all"))
        self.canvas_chi_tiet.yview_moveto(0)
        self.trang_thai_var.set(self._get_text("status_viewing", ten_hien_thi))

    def khi_chon_dia_diem(self, _event):
        if not self.listbox.curselection():
            return
        chi_so = self.listbox.curselection()[0]
        if 0 <= chi_so < len(self.ds_hien_thi):
            self.hien_thi_chi_tiet(self.ds_hien_thi[chi_so])

    def tim_kiem_dia_diem(self):
        tu_khoa = self.search_var.get().strip().lower()
        if not tu_khoa:
            self.ds_hien_thi = list(self.ds_dia_diem)
            self.cap_nhat_listbox()
            self.trang_thai_var.set(self._get_text("status_empty_search"))
            return

        self.ds_hien_thi = [
            d
            for d in self.ds_dia_diem
            if tu_khoa in d.ten.lower()
            or tu_khoa in self._get_place_name_for_search(d).lower()
            or tu_khoa in self._get_place_field(d, 'loai').lower()
            or tu_khoa in self._get_place_field(d, 'hoat_dong_noi_bat').lower()
        ]
        self.cap_nhat_listbox()
        self.trang_thai_var.set(self._get_text("status_search", self.search_var.get().strip()))

    def hien_tat_ca_dia_diem(self):
        self.search_var.set("")
        self.ds_hien_thi = list(self.ds_dia_diem)
        self.cap_nhat_listbox()
        self.trang_thai_var.set(self._get_text("status_show_all"))

    def xac_dinh_dinh_dang_thuc_te(self, duong_dan):
        try:
            with open(duong_dan, "rb") as tep:
                dau = tep.read(16)
        except OSError:
            return ""

        if dau.startswith(b"\x89PNG\r\n\x1a\n"):
            return "png"
        if dau.startswith(b"\xff\xd8\xff"):
            return "jpeg"
        if dau[:6] in {b"GIF87a", b"GIF89a"}:
            return "gif"
        if dau.startswith(b"RIFF") and dau[8:12] == b"WEBP":
            return "webp"
        return ""

    def tai_anh_theo_kich_thuoc(self, duong_dan, rong_toi_da=560, cao_toi_da=190):
        self.loi_anh_hien_tai = ""
        duoi = duong_dan.suffix.lower()

        if CO_PILLOW:
            try:
                hinh_goc = Image.open(duong_dan).convert("RGBA")
                hinh_goc.thumbnail((rong_toi_da, cao_toi_da))
                nen = Image.new("RGBA", (rong_toi_da, cao_toi_da), "#efe1cf")
                vi_tri = (
                    (rong_toi_da - hinh_goc.width) // 2,
                    (cao_toi_da - hinh_goc.height) // 2,
                )
                nen.paste(hinh_goc, vi_tri, hinh_goc)
                return ImageTk.PhotoImage(nen.convert("RGB"))
            except Exception:
                self.loi_anh_hien_tai = "Pillow không đọc được tệp ảnh này."
                return None

        if duoi not in {".png", ".gif", ".ppm", ".pgm"}:
            self.loi_anh_hien_tai = "Tkinter mặc định chỉ đọc tốt PNG/GIF/PPM/PGM."
            return None

        try:
            anh = tk.PhotoImage(file=str(duong_dan))
        except tk.TclError:
            self.loi_anh_hien_tai = "Tkinter không đọc được tệp ảnh này."
            return None

        he_so = max(
            (anh.width() + rong_toi_da - 1) // rong_toi_da,
            (anh.height() + cao_toi_da - 1) // cao_toi_da,
            1,
        )
        if he_so > 1:
            anh = anh.subsample(he_so, he_so)
        return anh

    def cap_nhat_khung_anh(self, dia_diem):
        self.anh_hien_tai = None

        if dia_diem is None:
            self.nhan_anh.config(
                image="",
                text=self._get_text("no_image"),
                compound="center",
            )
            self.nhan_anh_phu.config(text=self._get_text("try_other"))
            return

        duong_dan = THU_MUC_ANH / dia_diem.tep_anh
        if not duong_dan.exists():
            self.nhan_anh.config(
                image="",
                text=self._get_text("no_illustration", dia_diem.tep_anh),
                compound="center",
            )
            self.nhan_anh_phu.config(
                text=self._get_text("expected_path", dia_diem.tep_anh)
            )
            return

        rong_anh = min(max(getattr(self, "do_rong_wrap_chi_tiet", 560), 260), 560)
        anh = self.tai_anh_theo_kich_thuoc(duong_dan, rong_toi_da=rong_anh, cao_toi_da=260)
        if anh is None:
            dinh_dang_thuc_te = self.xac_dinh_dinh_dang_thuc_te(duong_dan)
            thong_bao = self.loi_anh_hien_tai or "Không thể đọc ảnh này."

            if dinh_dang_thuc_te == "webp" and duong_dan.suffix.lower() != ".webp":
                thong_bao = (
                    "Tệp này thực ra là ảnh WebP nhưng đang đặt tên .png.\n"
                    "Hãy đổi đuôi thành .webp hoặc cài Pillow để đọc ổn định hơn."
                )
            elif dinh_dang_thuc_te == "webp" and not CO_PILLOW:
                thong_bao = (
                    "Ảnh này là WebP. Tkinter mặc định không đọc tốt WebP.\n"
                    "Hãy cài Pillow hoặc đổi sang PNG thật."
                )

            self.nhan_anh.config(
                image="",
                text=thong_bao,
                compound="center",
            )
            self.nhan_anh_phu.config(
                text=f"Tệp hiện tại: {dia_diem.tep_anh}"
            )
            return

        self.anh_hien_tai = anh
        self.nhan_anh.config(image=self.anh_hien_tai, text="", compound="center")
        self.nhan_anh_phu.config(text="")

    def ve_bieu_do(self, canvas, gia_tri, nhan):
        canvas.delete("all")
        mau = ["#c96b2c", "#5b8f6d", "#5379b6"]
        chieu_cao = 120
        khoang_cach = 140
        max_value = max(gia_tri) if max(gia_tri) > 0 else 1

        for i, value in enumerate(gia_tri):
            x1 = 60 + i * khoang_cach
            x2 = x1 + 70
            bar_height = int((value / float(max_value)) * chieu_cao)
            y1 = 145 - bar_height
            y2 = 145
            canvas.create_rectangle(x1, y1, x2, y2, fill=mau[i], outline="")
            canvas.create_text((x1 + x2) / 2, y1 - 12, text=str(value), fill="#173f35", font=(FONT_CHU, 11, "bold"))
            canvas.create_text((x1 + x2) / 2, 162, text=nhan[i], fill="#7c4a23", font=(FONT_CHU, 10))


def main():
    if tk is None:
        raise SystemExit(
            "Không tìm thấy tkinter trong môi trường Python này. "
            "Hãy cài Python bản đầy đủ có Tk hoặc chạy file trên máy có hỗ trợ GUI. "
            f"Chi tiết: {LOI_TKINTER}"
        )

    root = tk.Tk()
    app = CamNangDuLichApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
