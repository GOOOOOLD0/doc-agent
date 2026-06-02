"""封装 OpenAI Responses API 调用，统一读取模型和密钥配置。"""

import os
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


MODEL_NAME = os.getenv("OPENAI_MODEL")
API_KEY = os.getenv("OPENAI_API_KEY")


if not API_KEY:
    raise ValueError("OPENAI_API_KEY is not set. Please check your .env file.")


client = OpenAI(api_key=API_KEY)


def call_llm(prompt: str, max_output_tokens: int = 3000) -> str:
    response = client.responses.create(
        model=MODEL_NAME,
        input=[
            {
                "role": "system",
                "content": (
                    "你是一个严谨的官方文档分析助手。"
                    "你的任务是把原始文档整理成结构化 Markdown Wiki 页面。"
                    "不得编造信息；证据不足时必须写“未明确”或“待核查”。"
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.2,
        max_output_tokens=max_output_tokens,
    )

    return response.output_text