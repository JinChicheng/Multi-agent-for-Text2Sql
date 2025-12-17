import json
import traceback  # 1. 导入 traceback 模块

from utils.model_client import ModelClient
from utils.file_utils import load_json_file


class SchemaLinker:
    def __init__(self, model_config, few_shot_path):
        self.model_client = ModelClient(
            model_name=model_config["model_name"],
            api_key=model_config["api_key"],
            base_url=model_config["base_url"]
        )
        self.few_shots = load_json_file(few_shot_path) or []

    def generate_schema_link(self, question, table_schemas, knowledge):
        """
        生成schema link：将问题中的实体/属性与表结构中的字段关联
        """
        # 构建few shot提示
        few_shot_examples = "\n\n".join([
            f"问题: {ex['q']}\n 思考步骤: {json.dumps(ex['a'], ensure_ascii=False)}\n关联结果: {ex['schema_links']}"
            for ex in self.few_shots
        ])

        # 构建用户提示
        user_prompt = f"""
        任务：分析问题，根据问题将所要用到的表结构进行关联，输出schema link结果。

        示例：
        {few_shot_examples}
        
    
        当前任务：
        问题：{question}
        表结构：{json.dumps(table_schemas, indent=2, ensure_ascii=False)}
        提示：{knowledge}
        -学习示例中如何找到schema link的方式，所有的内容要来自表内数据,最终返回一个列表。
        -结合上面信息，专注分析问题，生成schema link列表，[]。
        -一步接一步地思考，最后仅返回这个列表的字符串形式，不包含其他内容。
        """

        # 调用模型
        system_prompt = "你是一个schema linking专家，擅长将自然语言问题和数据库中的表结构进行精准关联。"
        response = self.model_client.call(system_prompt, user_prompt.strip(),temperature=0.3)

        return response
