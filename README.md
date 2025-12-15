# Maze War – Trò chơi chiến tranh mê cung (Distributed Multiplayer Game)

Maze War là một trò chơi nhiều người chơi theo mô hình **client–server phân tán**. Mỗi người chơi điều khiển một chiến binh trong một mê cung chung. Server đóng vai trò **authoritative** (quyết định trạng thái cuối cùng của trò chơi), trong khi client chỉ gửi hành động và hiển thị trạng thái nhận được từ server.

---

## 1. Luật chơi & Hành động

Mỗi chiến binh có thể thực hiện các hành động sau:

-   **Đi lên**: Phím mũi tên ↑
-   **Đi xuống**: Phím mũi tên ↓
-   **Đi sang trái**: Phím mũi tên ←
-   **Đi sang phải**: Phím mũi tên →
-   **Bắn**: Phím Space
-   **Thoát game**: Phím Q

Tất cả các hành động đều được gửi từ client lên server để xử lý.

---

## 2. Giao diện & Hiển thị

-   **Mê cung**: Lưới kích thước **32 × 16 cells**
    -   Mỗi cell có thể là:
        -   Tường
        -   Chiến binh
        -   Ô trống
-   **Góc nhìn**: Nhìn từ trên xuống (top-down), tất cả người chơi thấy **toàn bộ mê cung** giống nhau
-   **Đồng bộ hiển thị**: Màn hình được cập nhật giống nhau cho toàn bộ người chơi
-   **Bảng điểm**: Cập nhật điểm số hiện thời của các người chơi

---

## 3. Kiến trúc Server – Client (Tóm tắt sơ đồ)

### Server

-   Đóng vai trò **authoritative server**
-   Chịu trách nhiệm:
    -   Game loop (tick cố định)
    -   Xử lý input từ các client
    -   Cập nhật trạng thái game (players, bullets, maze)
    -   Broadcast trạng thái mới cho tất cả client

Luồng chính:

1. `server.main` khởi động server
2. `asyncio.start_server()` lắng nghe kết nối client
3. Mỗi client có một task `handle_client(reader, writer)` để đọc input
4. Input được đưa vào `input_queue`
5. Game loop chạy theo **TICK_RATE**:
    - Xử lý input
    - Áp dụng hành động (di chuyển, bắn, vào/ra game)
    - Cập nhật đạn và trạng thái người chơi
6. Tạo `newState` và `broadcast_state()` cho toàn bộ client

### Client

-   Không xử lý logic game
-   Chịu trách nhiệm:
    -   Đọc input từ bàn phím
    -   Gửi action lên server
    -   Nhận state từ server
    -   Render mê cung, trạng thái và bảng điểm

Luồng chính:

1. `client.main` khởi động client
2. Kết nối tới server
3. Chạy song song (qua `asyncio.gather`):
    - `input_loop()`: đọc phím và gửi action
    - `receive_loop()`: nhận state và render

---

## 4. Cấu trúc thư mục

```
maze_war/
├── client
│   ├── input_handler.py
│   ├── main.py
│   └── renderer.py
├── common
│   ├── constants.py
│   └── enums.py
├── README.md
├── requirements.txt
└── server
    ├── bullet.py
    ├── game_loop.py
    ├── game_server.py
    ├── main.py
    ├── maze.py
    ├── player.py
    └── state.py
```

---

## 5. Cách chạy chương trình

### Yêu cầu môi trường

-   Python **>= 3.10**

### Cài đặt dependency

```
pip install -r requirements.txt
```

### Chạy server

```
python -m server.main
```

### Chạy client

```
python -m client.main
```

Có thể chạy nhiều client cùng lúc để tham gia cùng một trận.

---

## 6. Ghi chú

-   Server là nguồn sự thật duy nhất (single source of truth)
-   Client không được tự ý cập nhật trạng thái game
-   Mô hình này phù hợp cho game thời gian thực đơn giản, dễ mở rộng và tránh gian lận

![demo](demo.png)
