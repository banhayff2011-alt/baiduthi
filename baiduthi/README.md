# Cẩm nang du lịch Đà Nẵng

Ứng dụng hướng dẫn du lịch Đà Nẵng với giao diện thân thiện.

## Tính năng
- Khám phá địa điểm du lịch
- Lịch trình du lịch 1-3 ngày
- Thông tin ẩm thực
- Kinh nghiệm du lịch
- Thống kê địa điểm
- Widget thời tiết động (sử dụng OpenAI API)

## Cài đặt
1. Đảm bảo có Python 3.7+
2. Cài đặt dependencies: `pip install requests` (nếu cần)
3. Chạy ứng dụng: `python main.py`

## Thời tiết
- Widget thời tiết ở góc trên phải sẽ tự động cập nhật
- Sử dụng OpenAI API để lấy dữ liệu thời tiết thực tế
- Nếu không có API key, sẽ dùng dữ liệu mẫu

## Lưu ý bảo mật
- File `config.py` chứa API key - KHÔNG commit lên Git
- Ưu tiên đặt API key trong biến môi trường: `OPENAI_API_KEY`