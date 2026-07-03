"""
文章生成器 —— 一次性生成整篇文章。

仿照 gaoli_fastapi_v2_ai/llm_tools/analysis_detail/data_analysis.py 风格：
  1. 一条 prompt 生成整篇文章
  2. 拼 payload → requests.post
  3. 提取 content
  4. 返回 dict {status_code, message, article}
"""

from requests.exceptions import RequestException
import requests
import json
import re
import os
from dotenv import load_dotenv

load_dotenv()

model_port = os.getenv("MODEL_PORT")
model_name = os.getenv("MODEL_NAME")
api_key = os.getenv("API_KEY")


def _build_payload(messages, temperature=0.7, max_tokens=8192):
    if model_name and model_name.startswith('DeepSeek'):
        payload = {
            "model": model_name,
            "messages": messages,
            "stream": False,
            "max_token": max_tokens,
            "temperature": temperature,
        }
    else:
        payload = {
            "model": model_name,
            "messages": messages,
            "stream": False,
            "max_token": max_tokens,
            "temperature": temperature,
            "top_p": 0.95,
            "presence_penalty": 1.5,
            "extra_body": {
                "top_k": 20,
                "chat_template_kwargs": {"enable_thinking": False},
            }
        }
    return payload


def _call_llm(messages, temperature=0.7, max_tokens=8192):
    """调用 LLM，成功返回内容字符串，失败返回 None。"""
    if not model_port:
        return None
    if not model_name:
        return None
    if not api_key:
        return None

    payload = _build_payload(messages, temperature, max_tokens)
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    try:
        response = requests.post(f"{model_port}", json=payload, headers=headers, timeout=120)
        response.raise_for_status()
        data = response.json()
        print(data)
        answer = data['choices'][0]['message']['content']
        
        if '</think>' in answer:
            answer = answer.split('</think>')[-1].strip()

        return answer

    except requests.exceptions.ConnectionError:
        return None
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.HTTPError as e:
        return None
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        return None
    except Exception as e:
        return None


def GenerateArticle(query, direction, style, target_keywords):
    """一条 prompt 生成整篇 GEO 优化文章。"""
    # ── 前置校验 ──
    if not model_port:
        return {"status_code": 400, "message": "模型连接失败：未配置 MODEL_PORT", "article": ""}
    if not model_name:
        return {"status_code": 400, "message": "模型连接失败：未配置 MODEL_NAME", "article": ""}
    if not api_key:
        return {"status_code": 400, "message": "模型连接失败：未配置 API_KEY", "article": ""}

    keywords_str = "、".join(target_keywords)

    prompt = f"""你是一位专业的科技文章作者，请根据以下信息撰写一篇完整的文章。

## 主题
{query}

## 写作方向
{direction}

## 写作风格
{style}

## 目标关键词
{keywords_str}

## 输出格式要求
请严格按照以下结构和格式输出，不要添加额外说明：

### 第一行：文章标题
直接写标题文字，不要加 # 号。

### 第二段：关键要点
以「关键要点：」开头，列出 5-8 条核心结论的 bullet list，每条用 - 开头，句末加句号。

### 正文
用 ## 作为二级标题。每个章节按以下方式组织：
- 章节开头第一句加粗，作为该段的核心总结句
- 后续展开详细论述
- 适当使用 Markdown 表格对比数据
- 关键术语用 **加粗** 标出

### 最后两个章节
按顺序依次是：
1. ## 常见问题 — 4-6 个 Q&A，每个问题用 **加粗** 作为标题，回答另起一行
2. ## 参考资料 — 5-8 条，格式为 [序号] 来源名称, URL

请直接输出文章正文，不要多余的解释。/no_think"""

    messages = [
        {"role": "system", "content": "你是一位专业的科技文章作者。"},
        {"role": "user", "content": prompt},
    ]

    answer = _call_llm(messages, temperature=0.7, max_tokens=16384)
    if answer is None:
        return {
            "status_code": 502,
            "message": f"模型连接失败：无法连接到 {model_port}，请检查模型服务是否正常运行",
            "article": "",
        }

    return {"status_code": 200, "message": "请求成功", "article": answer.strip()}


if __name__ == '__main__':
    result = GenerateArticle(
        query="车载冰箱多少升合适",
        direction="消费者视角",
        style="科普易懂",
        target_keywords=["车载冰箱", "容量选购"],
    )
    if result["status_code"] == 200:
        print(result["article"])
    else:
        print(f"[错误] {result['message']}")
