from utils.model_client import ModelClient
from utils.file_utils import load_json_file
import json


class Planner:
    def __init__(self, model_config, few_shot_path):
        self.model_client = ModelClient(
            model_name=model_config["model_name"],
            api_key=model_config["api_key"],
            base_url=model_config["base_url"],

        )
        self.few_shots = load_json_file(few_shot_path) or []

    def generate_plan(self, question, schema_link, table_schemas, knowledge):
        """
        根据问题和schema link生成解决计划
        """
        # 构建few shot提示
        # few_shot_examples = "\n\n".join([
        #     f"问题: {ex['Q']}\nSchema Link: {json.dumps(ex['schema_links'], ensure_ascii=False)}\n计划: {ex['A']}"
        #     for ex in self.few_shots
        # ])

        # 构建用户提示
        user_prompt = f"""
        任务：根据问题和下面给出的所有信息,将复杂问题分解为一个个小问题，并给出可执行的计划
        当前任务：
        问题：{question}
        Schema Link：{json.dumps(schema_link, indent=2, ensure_ascii=False)}
        表结构：{json.dumps(table_schemas, indent=2, ensure_ascii=False)}
        提示：{knowledge}
        一步接一步地思考，最后输出解决该问题的步骤计划，分点描述，清晰说明每个步骤需要完成的操作。
        """

        # 调用模型
        system_prompt = "你是一个starrocks的sql查询生成分析专家，擅长将自然语言问题拆分为清晰、可执行的计划进而解决。"
        return self.model_client.call_lite(system_prompt, user_prompt.strip(),temperature=0.3)