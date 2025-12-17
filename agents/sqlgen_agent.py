from utils.model_client import ModelClient
from utils.file_utils import load_json_file
import json


class SQLGenAgent:
    def __init__(self, model_config, few_shot_path):
        self.model_client = ModelClient(
            model_name=model_config["model_name"],
            api_key=model_config["api_key"],
            base_url=model_config["base_url"]
        )
        self.few_shots = load_json_file(few_shot_path) or []

    def generate_sql(self, question, schema_link, plan, table_schemas):
        """
        根据问题、schema link和计划生成初始SQL
        """
        # 构建few shot提示
        few_shot_examples = "\n\n".join([
            f"问题: {ex['Q']}\n SQL: {ex['SQL']}"
            for ex in self.few_shots
        ])

        # 构建用户提示
        user_prompt = f"""
        任务：根据下面所给信息，依照schema link, 表结构和解决计划，生成能够解决问题的，符合StarRocks语法的SQL查询。

        示例：
        {few_shot_examples}

        当前任务：
        问题：{question}
        Schema Link：{json.dumps(schema_link, indent=2, ensure_ascii=False)}
        解决计划：{plan}
        表结构：{json.dumps(table_schemas, indent=2, ensure_ascii=False)}
        
        只输出最终的SQL查询语句，不要输出其他任何内容（开始不要出现```sql，直接保留sql语句），确保所用函数符合StarRocks语法。
        输出要求：
        1. 只输出最终的SQL查询语句，不要输出其他任何内容
        2. 不要包含 ```sql 标记或注释
        3. 确保函数、语法符合StarRocks规范
        4. 严格根据表结构中的字段名、表名生成SQL query，避免拼写错误
        """

        # 调用模型
        system_prompt = "你是一个SQL生成专家，且对游戏数据非常熟悉，能生成正确的sql语句符合starRocks的语法标准，且能解决问题。"
        return self.model_client.call(system_prompt, user_prompt.strip())