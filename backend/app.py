from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from OCR_3_0 import PDFAbstractExtractor

# 加载环境变量
load_dotenv()

app = Flask(__name__)
CORS(app)

# 从环境变量获取 API Key
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

@app.route("/api/extract", methods=["POST"])
def extract_knowledge():
    """提取PDF文献的摘要和引言"""
    try:
        # 1. 接收前端参数
        file = request.files.get("file")
        api_key = request.form.get("api_key")
        model_name = request.form.get("model_name", "deepseek-chat")
        base_url = request.form.get("base_url", "https://api.deepseek.com/v1")
        
        if not api_key:
            return jsonify({"code": 400, "msg": "请提供 API Key"})

        if not file:
            return jsonify({"code": 400, "msg": "请上传PDF文件"})

        # 2. 保存上传的PDF
        temp_pdf_path = f"temp_{file.filename}"
        file.save(temp_pdf_path)

        # 3. 执行提取
        try:
            extractor = PDFAbstractExtractor(api_key=api_key, base_url=base_url)
            
            # 提取文本
            full_text = extractor.extract_pdf_text(temp_pdf_path)
            
            # 使用指定模型解析
            result = extractor.parse_abstract_intro(full_text, model_name=model_name)
            
            os.remove(temp_pdf_path)
            return jsonify({"code": 200, "msg": "提取成功", "data": result})
            
        except Exception as e:
            if os.path.exists(temp_pdf_path): os.remove(temp_pdf_path)
            return jsonify({"code": 500, "msg": str(e)})
            
        except ValueError as ve:
            # 清理临时文件
            if os.path.exists(temp_pdf_path):
                os.remove(temp_pdf_path)
            return jsonify({"code": 400, "msg": f"PDF处理失败：{str(ve)}"})
        
        except RuntimeError as re:
            # 清理临时文件
            if os.path.exists(temp_pdf_path):
                os.remove(temp_pdf_path)
            return jsonify({"code": 400, "msg": f"LLM调用失败：{str(re)}"})

    except Exception as e:
        # 清理临时文件
        if 'temp_pdf_path' in locals() and os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)
        
        print(f"提取失败：{str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"code": 500, "msg": f"服务器错误：{str(e)}"})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)