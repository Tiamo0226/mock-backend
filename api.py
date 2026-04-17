"""
測試用假後台 API
部署到 Render 後，把網址填入 bot 的 config.json
"""
from flask import Flask, jsonify, request

app = Flask(__name__)

# ── 假資料區（可以自由修改）──────────────────────

PRODUCTS = [
    {"id": 1, "name": "經典白T恤", "price": 590, "stock": 15, "category": "上衣", "colors": ["白", "黑", "灰"]},
    {"id": 2, "name": "牛仔長褲", "price": 1290, "stock": 8, "category": "下著", "colors": ["深藍", "淺藍"]},
    {"id": 3, "name": "格紋襯衫", "price": 890, "stock": 0, "category": "上衣", "colors": ["藍白", "紅白"]},
    {"id": 4, "name": "連帽外套", "price": 1890, "stock": 5, "category": "外套", "colors": ["黑", "軍綠"]},
    {"id": 5, "name": "洋裝", "price": 1490, "stock": 12, "category": "洋裝", "colors": ["粉紅", "米白", "天藍"]},
]

APPOINTMENTS = [
    {"date": "2025-05-01", "time": "10:00", "available": True},
    {"date": "2025-05-01", "time": "14:00", "available": False},
    {"date": "2025-05-01", "time": "16:00", "available": True},
    {"date": "2025-05-02", "time": "10:00", "available": True},
    {"date": "2025-05-02", "time": "11:00", "available": True},
    {"date": "2025-05-03", "time": "13:00", "available": False},
    {"date": "2025-05-03", "time": "15:00", "available": True},
]

# ── API 路由 ─────────────────────────────────────

@app.route("/")
def index():
    return jsonify({"status": "ok", "message": "測試後台運行中"})


@app.route("/api/products", methods=["GET"])
def get_products():
    """查詢所有商品，支援關鍵字搜尋"""
    keyword = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()

    results = PRODUCTS
    if keyword:
        results = [p for p in results if keyword in p["name"] or keyword in p["category"] or any(keyword in c for c in p["colors"])]
    if category:
        results = [p for p in results if category in p["category"]]

    return jsonify({
        "success": True,
        "count": len(results),
        "products": results
    })


@app.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    """查詢單一商品詳情"""
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        return jsonify({"success": False, "message": "找不到此商品"}), 404
    return jsonify({"success": True, "product": product})


@app.route("/api/stock", methods=["GET"])
def check_stock():
    """查詢庫存"""
    keyword = request.args.get("q", "").strip()
    if not keyword:
        return jsonify({"success": False, "message": "請提供商品名稱"}), 400

    results = [p for p in PRODUCTS if keyword in p["name"] or keyword in p["colors"]]
    if not results:
        return jsonify({"success": False, "message": f"找不到「{keyword}」相關商品"})

    return jsonify({
        "success": True,
        "results": [
            {
                "name": p["name"],
                "stock": p["stock"],
                "status": "有庫存" if p["stock"] > 0 else "已售完",
                "price": p["price"]
            }
            for p in results
        ]
    })


@app.route("/api/appointments", methods=["GET"])
def get_appointments():
    """查詢可預約時段"""
    date = request.args.get("date", "").strip()

    results = APPOINTMENTS
    if date:
        results = [a for a in results if a["date"] == date]

    available = [a for a in results if a["available"]]

    return jsonify({
        "success": True,
        "available_count": len(available),
        "slots": results
    })


@app.route("/api/price", methods=["GET"])
def get_price():
    """查詢商品價格"""
    keyword = request.args.get("q", "").strip()
    if not keyword:
        return jsonify({"success": False, "message": "請提供商品名稱"}), 400

    results = [p for p in PRODUCTS if keyword in p["name"]]
    if not results:
        return jsonify({"success": False, "message": f"找不到「{keyword}」的價格資訊"})

    return jsonify({
        "success": True,
        "results": [{"name": p["name"], "price": p["price"]} for p in results]
    })


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=False)
