import psycopg2
from app.config.config import DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD, DATABASE_HOST, DATABASE_PORT

# ===== Thông tin kết nối =====
DB_HOST = DATABASE_HOST
DB_NAME = DATABASE_NAME
DB_USER = DATABASE_USER
DB_PASS = DATABASE_PASSWORD

try:
    # ===== Kết nối đến PostgreSQL =====
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    cur = conn.cursor()
    print("✅ Kết nối thành công!")

    # ===== Tạo bảng transactions nếu chưa có =====
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id SERIAL PRIMARY KEY,
            transaction_id VARCHAR(50) UNIQUE,
            sender_account VARCHAR(20),
            sender_name VARCHAR(100),
            receiver_account VARCHAR(20),
            receiver_name VARCHAR(100),
            amount NUMERIC(18,2),
            currency VARCHAR(10),
            transaction_time TIMESTAMP,
            status VARCHAR(20),
            description TEXT
        );
    """)
    conn.commit()
    print("✅ Tạo bảng transactions thành công!")

    # ===== Truy vấn insert =====
    insert_query = """
        INSERT INTO transactions 
        (transaction_id, sender_account, sender_name, receiver_account, receiver_name, amount, currency, transaction_time, status, description) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (transaction_id) DO NOTHING;
    """

    # ===== Dữ liệu mẫu (data cũ) =====
    data = [
        ('MB123456789', '9704123456789012', 'Nguyen Van A', '9704987654321098', 'Tran Thi B', 5000000, 'VND', '2025-09-08 14:35:00', 'SUCCESS', 'Thanh toan hoa don 123'),
        ('VCB987654321', '9704234567890123', 'Le Thi C', '9704111122223333', 'Pham Van D', 2500000, 'VND', '2025-09-08 09:20:00', 'SUCCESS', 'Chuyen tien sinh hoat'),
        ('ACB555666777', '9704333344445555', 'Tran Van E', '9704999988887777', 'Nguyen Thi F', 10000000, 'VND', '2025-09-07 20:15:00', 'PENDING', 'Chuyen tien mua hang'),
        ('TPB222333444', '9704666611112222', 'Do Van G', '9704777722223333', 'Bui Thi H', 1500000, 'VND', '2025-09-06 15:45:00', 'FAILED', 'Sai thong tin tai khoan'),
        ('MB112233445', '9704888811112222', 'Nguyen Van I', '9704999911112222', 'Tran Thi K', 7500000, 'VND', '2025-09-05 11:00:00', 'SUCCESS', 'Thanh toan dich vu internet')
    ]

    # ===== Dữ liệu mới muốn thêm =====
    new_data = [
        ('10776136764', '9704000000001111', 'NGUYEN KHAC HUY', '9704000000002222', 'MBMCR1000725071105879', 1758000.00, 'VND', '2025-09-03 09:40:00', 'SUCCESS', 'NGUYEN KHAC HUY 1000725071105879 001202009872'),
        ('ACB888999000', '9704000000003333', 'Pham Van N', '9704000000004444', 'Le Thi O', 4500000, 'VND', '2025-09-08 17:25:00', 'PENDING', 'Chuyen tien mua do dung')
    ]

    # ===== Chèn dữ liệu cũ =====
    cur.executemany(insert_query, data)
    # ===== Chèn dữ liệu mới =====
    cur.executemany(insert_query, new_data)
    conn.commit()
    print("✅ Thêm dữ liệu transactions thành công!")

    # ===== Lấy dữ liệu để kiểm tra =====
    cur.execute("SELECT * FROM transactions;")
    rows = cur.fetchall()
    print("📌 Dữ liệu trong bảng transactions:")
    for row in rows:
        print(row)

    # ===== Đóng kết nối =====
    cur.close()
    conn.close()

except Exception as e:
    print("❌ Lỗi:", e)
