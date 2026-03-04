# from openai import OpenAI
# import json

# def extract_battery_knowledge(api_key: str, model: str, prompt: str) -> dict:
#     """
#     调用LLM提取结构化知识（支持OpenAI API，可替换为本地LLM）
#     """
#     # 初始化OpenAI客户端
#     client = OpenAI(api_key=api_key, base_url="https://api.openai.com/v1")

#     # 发送请求
#     response = client.chat.completions.create(
#         model=model,
#         messages=[
#             {"role": "system", "content": "你是专业的电池材料知识提取工具，输出必须是严格符合Schema的JSON格式"},
#             {"role": "user", "content": prompt}
#         ],
#         temperature=0.3,  # 降低随机性，保证准确性
#         response_format={"type": "json_object"}
#     )

#     # 解析JSON结果
#     result = json.loads(response.choices[0].message.content)
#     return result

# # 若使用本地LLM（如Llama、ChatGLM），替换为以下逻辑：
# # def extract_battery_knowledge(api_key: str, model: str, prompt: str) -> dict:
# #     import requests
# #     local_llm_url = "http://localhost:8000/v1/chat/completions"  # 本地LLM接口
# #     headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
# #     data = {
# #         "model": model,
# #         "messages": [{"role": "user", "content": prompt}],
# #         "temperature": 0.3,
# #         "response_format": {"type": "json_object"}
# #     }
# #     res = requests.post(local_llm_url, json=data, headers=headers)
# #     return res.json()["choices"][0]["message"]["content"]
# from openai import OpenAI
# import json
# import requests  # 用于DeepSeek API调用

# def extract_battery_knowledge(api_key: str, model: str, prompt: str) -> dict:
#     """
#     调用LLM提取结构化知识（支持OpenAI API、DeepSeek API和本地LLM）
#     """
#     # 区分模型类型，适配不同API
#     if model.startswith("deepseek-"):
#         # DeepSeek API调用逻辑（参考官方文档）
#         deepseek_url = "https://api.deepseek.com/v1/chat/completions"
#         headers = {
#             "Content-Type": "application/json",
#             "Authorization": f"Bearer {api_key}"
#         }
#         data = {
#             "model": model,
#             "messages": [
#                 {"role": "system", "content": "你是专业的电池材料知识提取工具，输出必须是严格符合Schema的JSON格式"},
#                 {"role": "user", "content": prompt}
#             ],
#             "temperature": 0.3,
#             "response_format": {"type": "json_object"}
#         }
#         response = requests.post(deepseek_url, json=data, headers=headers)
#         response.raise_for_status()  # 检查HTTP错误
#         return json.loads(response.json()["choices"][0]["message"]["content"])
    
#     elif model.startswith(("gpt-", "openai-")):
#         # OpenAI API调用逻辑
#         client = OpenAI(api_key=api_key, base_url="https://api.openai.com/v1")
#         response = client.chat.completions.create(
#             model=model,
#             messages=[
#                 {"role": "system", "content": "你是专业的电池材料知识提取工具，输出必须是严格符合Schema的JSON格式"},
#                 {"role": "user", "content": prompt}
#             ],
#             temperature=0.3,
#             response_format={"type": "json_object"}
#         )
#         return json.loads(response.choices[0].message.content)
    
#     else:
#         # 本地LLM调用逻辑（原逻辑保留）
#         local_llm_url = "http://localhost:8000/v1/chat/completions"
#         headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
#         data = {
#             "model": model,
#             "messages": [
#                 {"role": "system", "content": "你是专业的电池材料知识提取工具，输出必须是严格符合Schema的JSON格式"},
#                 {"role": "user", "content": prompt}
#             ],
#             "temperature": 0.3,
#             "response_format": {"type": "json_object"}
#         }
#         res = requests.post(local_llm_url, json=data, headers=headers)
#         res.raise_for_status()
#         return json.loads(res.json()["choices"][0]["message"]["content"])
import json
import requests
from typing import Dict, Optional, Any
from openai import OpenAI, APIError, Timeout

class LLMKnowledgeExtractor:
    """LLM知识提取器，支持多种模型和API类型"""
    
    def __init__(self, api_key: str, default_model: str = "deepseek-chat"):
        self.api_key = api_key
        self.default_model = default_model
        self.openai_client = OpenAI(
            api_key=api_key,
            base_url="https://api.openai.com/v1"  # 默认OpenAI地址，可覆盖
        )

    def set_openai_base_url(self, base_url: str):
        """设置OpenAI兼容API的基础地址（适用于本地部署模型）"""
        self.openai_client = OpenAI(
            api_key=self.api_key,
            base_url=base_url
        )

    def _call_deepseek_api(self, model: str, prompt: str) -> Dict[str, Any]:
        """调用DeepSeek API的内部方法"""
        try:
            url = "https://api.deepseek.com/v1/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            data = {
                "model": model,
                "messages": [
                    {"role": "system", "content": "你是专业的电池材料知识提取工具，输出必须是严格符合Schema的JSON格式"},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3,
                "response_format": {"type": "json_object"}
            }
            
            response = requests.post(
                url, 
                json=data, 
                headers=headers,
                timeout=30  # 设置超时
            )
            response.raise_for_status()
            return json.loads(response.json()["choices"][0]["message"]["content"])
            
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"DeepSeek API请求失败: {str(e)}")
        except json.JSONDecodeError:
            raise RuntimeError("DeepSeek API返回非JSON格式内容")
        except KeyError:
            raise RuntimeError("DeepSeek API返回格式不符合预期")

    def _call_openai_api(self, model: str, prompt: str) -> Dict[str, Any]:
        """调用OpenAI API的内部方法"""
        try:
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "你是专业的电池材料知识提取工具，输出必须是严格符合Schema的JSON格式"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"},
                timeout=30
            )
            return json.loads(response.choices[0].message.content)
            
        except (APIError, Timeout) as e:
            raise RuntimeError(f"OpenAI API调用失败: {str(e)}")
        except json.JSONDecodeError:
            raise RuntimeError("OpenAI API返回非JSON格式内容")

    def extract_battery_knowledge(
        self, 
        prompt: str, 
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        提取电池材料结构化知识
        
        参数:
            prompt: 提示词
            model: 模型名称，如不指定使用默认模型
            
        返回:
            结构化知识的JSON字典
        """
        model = model or self.default_model
        
        try:
            if model.startswith("deepseek-"):
                return self._call_deepseek_api(model, prompt)
            elif model.startswith(("gpt-", "openai-")):
                return self._call_openai_api(model, prompt)
            else:
                # 对于本地模型，使用OpenAI兼容接口
                return self._call_openai_api(model, prompt)
                
        except Exception as e:
            # 增加错误上下文信息
            raise RuntimeError(f"模型[{model}]提取知识失败: {str(e)}") from e

# 便捷函数接口（保持向下兼容）
def extract_battery_knowledge(
    api_key: str, 
    model: str, 
    prompt: str,
    base_url: Optional[str] = None
) -> dict:
    extractor = LLMKnowledgeExtractor(api_key, default_model=model)
    if base_url:
        extractor.set_openai_base_url(base_url)
    return extractor.extract_battery_knowledge(prompt)

# 测试代码
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    API_KEY = os.getenv("DEEPSEEK_API_KEY") or "your_api_key"
    
    try:
        extractor = LLMKnowledgeExtractor(API_KEY)
        test_prompt = """
        请提取以下电池材料信息：
        锂电池正极材料LiFePO4具有良好的循环稳定性，理论容量为170 mAh/g，
        工作电压约为3.4V，适用于动力电池领域。
        输出格式：{"material": "", "property": {"capacity": "", "voltage": ""}, "application": ""}
        """
        result = extractor.extract_battery_knowledge(test_prompt, model="deepseek-chat")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except Exception as e:
        print(f"测试失败: {str(e)}")