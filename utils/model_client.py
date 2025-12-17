from volcenginesdkarkruntime import Ark
import json

class ModelClient:
    def __init__(self, model_name, api_key, base_url):
        self.model_name = model_name
        self.client = Ark(
            base_url=base_url,
            api_key=api_key
        )

    def call(self, system_prompt, user_prompt, temperature=0.1):
        """调用模型API生成响应"""
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"模型调用错误（{self.model_name}）: {str(e)}")
            return None

    def call_lite(self, system_prompt, user_prompt, temperature=0.1):
        """调用模型API生成响应"""
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                reasoning_effort='high',
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"模型调用错误（{self.model_name}）: {str(e)}")
            return None