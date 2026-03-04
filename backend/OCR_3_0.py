import os
import json
import requests
import pdfplumber
from dotenv import load_dotenv
from openai import OpenAI

# 加载环境变量
load_dotenv()

class PDFAbstractExtractor:
    def __init__(self, api_key=None, base_url="https://api.deepseek.com/v1"):
        # 配置通用 API 密钥
        self.api_key = api_key
        if not self.api_key:
            raise ValueError("未配置 API 密钥")
        
        # 初始化通用客户端 (兼容 OpenAI 格式)
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=base_url
        )
        
        # 默认使用 DeepSeek 的 OCR 接口（如果需要其他 OCR 可以再扩展）
        # 注意：如果使用非 DeepSeek 模型，OCR 逻辑可能需要 DeepSeek Key
        self.ocr_api_url = "https://api.deepseek.com/v1/ocr/v1/general"

    def deepseek_ocr(self, img_path):
        """调用DeepSeek OCR接口（纯HTTP，无SDK依赖）"""
        with open(img_path, "rb") as f:
            img_data = f.read()
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        files = {"file": (os.path.basename(img_path), img_data, "image/png")}
        data = {"return_text": True, "detect_orientation": True}

        try:
            resp = requests.post(
                self.ocr_api_url,
                headers=headers,
                files=files,
                data=data,
                timeout=30
            )
            resp.raise_for_status()
            result = resp.json()
            if result["code"] == 0:
                return "\n".join([line["text"] for line in result["data"]["lines"]])
            else:
                raise RuntimeError(f"OCR失败：{result['msg']}")
        except Exception as e:
            raise RuntimeError(f"OCR调用失败：{str(e)}")

    def extract_pdf_text(self, pdf_path, page_range=(0, 5)):
        """提取PDF文本（纯文本+OCR兜底）"""
        full_text = ""
        with pdfplumber.open(pdf_path) as pdf:
            pages = pdf.pages[page_range[0]:page_range[1]]
            for idx, page in enumerate(pages):
                text = page.extract_text()
                if text and text.strip():
                    full_text += f"\n=== 第{idx+1}页（纯文本） ===\n{text.strip()}"
                else:
                    # 如果需要 OCR，这里逻辑默认尝试使用传入的 Key 访问 DeepSeek OCR
                    try:
                        print(f"第{idx+1}页启用OCR...")
                        img_path = f"temp_page_{idx+1}.png"
                        page.to_image(resolution=300).save(img_path)
                        ocr_text = self.deepseek_ocr(img_path)
                        full_text += f"\n=== 第{idx+1}页（OCR） ===\n{ocr_text}"
                        os.remove(img_path)
                    except:
                        full_text += f"\n=== 第{idx+1}页 ===\n[无法解析该页内容]"
        
        if not full_text.strip():
            raise ValueError("PDF无可用文本")
        return full_text

    def parse_abstract_intro(self, raw_text, model_name="deepseek-chat"):
        """精准提取摘要和引言"""
        prompt = f"""
请从以下文本中提取「摘要」和「引言」，按JSON输出（仅JSON，无其他内容）：
{{
"abstract": "结构化摘要（背景→方法→结果→结论）",
"introduction": "结构化引言（背景→问题→动机→目标）",
"abstract_raw": "原始摘要文本",
"introduction_raw": "原始引言文本"
}}
文本：{raw_text[:100000]}
"""
        resp_text = "未获取到返回内容"
        try:
            resp = self.client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=3000
            )
            resp_text = resp.choices[0].message.content.strip()
            clean_json = resp_text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_json)
        except Exception as e:
            raise RuntimeError(f"模型[{model_name}]解析失败：{str(e)}\n响应内容：{resp_text}")
