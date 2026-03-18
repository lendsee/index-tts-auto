import requests
import json
from config import OLLAMA_URL, MODEL

# 处理文本
def process_text(text):

    prompt = f"""
请完成以下任务：

1 将文案缩短到原长度60%-80%
2 按视频旁白节奏分句
3 每句10-20字
4 去掉句尾的标点
5 文章第一行的章数单独作为第一句

返回JSON：

{{ "sentences":[] }}

原文：
{text}
"""

    r = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        }
    )

    result = r.json()["response"]

    data = json.loads(result)

    return data["sentences"]