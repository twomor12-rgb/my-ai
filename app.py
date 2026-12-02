import os
from flask import Flask, request, jsonify, render_template
from google import genai

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.8-flash"

SYSTEM_PROMPT = """
คุณคือ MY AI ผู้ช่วย AI ส่วนตัว
ตอบคำถามเป็นภาษาไทยเมื่อผู้ใช้ใช้ภาษาไทย
惫้คำตอบสุภาพ เข้าใจง่าย และมีประโยชน์
怫ากไม่ทราบข้อมูลให้บอกตามตรง
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "")).strip()
        history = data.get("history", [])
        if not message:
            return jsonify({"error": "กรุณาพิมพ์ข้อความ"}), 400
        if len(message) > 10000:
            return jsonify({{"error": "ข้อความยาวเกินไป"}), 400
        if not isinstance(history, list):
            history = []
        conversation = SYSTEM_PROMPT + "\n\n"
        for item in history[-12:]:
            if not isinstance(item, dict):
                continue
            role = item.get("role")
            content = item.get("content", "")
            if role not in ("user", "assistant"):
                continue
            if isinstance(content, str):
                conversation += f"{role}: {content[:4000]}\n"
        conversation += f"user: {message}\nassistant:"
        response = client.models.generate_content(
            model=MODEL,
            contents=conversation
        )
        return jsonify({
            "reply": response.text or "AI ไม่สามารถสร้างคำตอบได้"
        })
    except Exception as e:
        app.logger.exception("Gemini API error")
        return jsonify({
            "error": "ັกิดข้อผิดพลาดในการประมวลผล AI"
        }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
