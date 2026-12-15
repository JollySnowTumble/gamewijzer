# GameWijzer (gamewijzer.netlify.app)

Blog tiếng Hà Lan giải thích game trình duyệt miễn phí, bố cục theo mainseru-simulator.netlify.app; nút chơi dẫn về spelletjeshihi.com và các trang vệ tinh.

- Nội dung bài viết: `build/content.py` (mỗi bài có danh sách nguồn)
- Sinh trang: `python3 build/gen.py` → thư mục `public/` (Netlify tự chạy khi deploy, xem `netlify.toml`)
- CSS/JS/logo: `static/`
- Ảnh bìa lấy từ spelletjeshihi.com/assets/og/<game>.png lúc build

Thêm bài: thêm 1 mục vào `ARTIKELEN` trong `build/content.py`, push lên `main` là Netlify tự build lại.
