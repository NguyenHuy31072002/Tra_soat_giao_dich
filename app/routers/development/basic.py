from fastapi import APIRouter, UploadFile, File
import numpy as np
import cv2
import json
import re
from app.core.llm import analyze_image
from app.config.config import DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD, DATABASE_HOST, DATABASE_PORT

import psycopg2
from psycopg2.extras import RealDictCursor

basic = APIRouter()


def query_transaction_from_db(transaction_id: str):
    if not transaction_id:
        return {"status": "error", "message": "transaction_id rỗng"}
    try:
        # Kết nối PostgreSQL
        conn = psycopg2.connect(
            dbname=DATABASE_NAME,
            user=DATABASE_USER,
            password=DATABASE_PASSWORD,
            host=DATABASE_HOST,  # có thể là '192.168.1.4' nếu DB chạy local
            port=DATABASE_PORT
        )
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Truy vấn transaction theo ID
        cur.execute("SELECT * FROM transactions WHERE transaction_id = %s", (transaction_id,))
        row = cur.fetchone()

        cur.close()
        conn.close()

        if row:
            return {"status": "found", "data": row}
        else:
            return {"status": "not_found", "message": "Không tìm thấy giao dịch"}

    except Exception as e:
        # Trả lỗi chi tiết
        return {"status": "error", "message": str(e)}


@basic.post("/uploadfile/")
async def create_upload_file(file: UploadFile = File(...)):
    file_bytes = await file.read()
    nparr = np.frombuffer(file_bytes, np.uint8)
    image_array = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if image_array is None:
        return {"error": "Không thể đọc file ảnh"}

    fixed_prompts = [
        """
        Hãy trích xuất thông tin từ ảnh giao dịch và trả về đúng JSON sau, 
        không giải thích thêm, không kèm chữ khác ngoài JSON:

        {
            "transaction_id": "",
            "sender_account": "",
            "sender_name": "",
            "receiver_account": "",
            "receiver_name": "",
            "amount": "",
            "currency": "",
            "transaction_time": "",
            "status": "",
            "description": ""
        }

        Quy tắc:
        - Nếu không có dữ liệu thì để giá trị là "".
        - amount: chỉ số (có 2 chữ số thập phân).
        - currency: ví dụ "VND", "USD".
        - transaction_time: định dạng YYYY-MM-DD HH:MM:SS.
        - Chỉ trả về JSON hợp lệ, không thêm giải thích.
        """
    ]

    # Bóc tách thông tin từ ảnh
    result = analyze_image(image_array, fixed_prompts)

    # Làm sạch output
    cleaned = re.sub(r"^```json|```$", "", result.strip(), flags=re.MULTILINE).strip()

    try:
        result_json = json.loads(cleaned)
    except Exception:
        result_json = {"raw_text": result, "error": "Không parse được JSON"}
        return {"filename": file.filename, "extracted_data": result_json, "db_result": None}

    # Lấy transaction_id và truy vấn DB
    transaction_id = result_json.get("transaction_id", "")
    db_result = query_transaction_from_db(transaction_id)

    return {
        "filename": file.filename,
        "extracted_data": result_json,
        "db_result": db_result
    }
