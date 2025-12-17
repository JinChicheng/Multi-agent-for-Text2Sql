from utils.model_client import ModelClient
from utils.file_utils import load_json_file
import json


class Debugger:
    def __init__(self, model_config, few_shot_path):
        self.model_client = ModelClient(
            model_name=model_config["model_name"],
            api_key=model_config["api_key"],
            base_url=model_config["base_url"]
        )
        self.few_shots = load_json_file(few_shot_path) or []

    def debug_sql(self, question, original_sql, error_msg, schema_link, table_schemas, knowledge):
        """
        根据错误信息调试SQL
        """
        # # 构建few shot提示
        # few_shot_examples = "\n\n".join([
        #     f"问题: {ex['question']}\n错误SQL: {ex['original_sql']}\n错误信息: {ex['error_msg']}\n表结构: {json.dumps(ex['table_schemas'], ensure_ascii=False)}\n修正后SQL: {ex['fixed_sql']}"
        #     for ex in self.few_shots
        # ])

        # 构建用户提示
        user_prompt = f"""
        任务：结合所给信息，根据错误信息修正SQL语句，确保符合StarRocks语法/mysql语法并能正确执行。
        
        当前任务：
        问题：{question}
        错误SQL：{original_sql}
        错误信息：{error_msg}
        Schema Link：{json.dumps(schema_link, indent=2, ensure_ascii=False)}
        表结构：{json.dumps(table_schemas, indent=2, ensure_ascii=False)}
        提示：{knowledge}
        #### Use the following instructions for fixing the SQL QUERY:
        1) Use the database values that are explicitly mentioned in the question.
        2) Pay attention to the columns that are used for the JOIN by using the Foreign_keys.
        3) Use DESC and DISTINCT when needed.
        4) Pay attention to the columns that are used for the GROUP BY statement.
        5) Pay attention to the columns that are used for the SELECT statement.
        6) Only change the GROUP BY clause when necessary (Avoid redundant columns in GROUP BY).
        7) Use GROUP BY on one column only.

        分析错误原因，结合所有信息，输出修正后的SQL，仅返回SQL语句，不包含其他内容。
        """

        # 调用模型
        system_prompt = "你是一个SQL调试专家，擅长根据错误信息,表结构和提示信息，定位问题并修正SQL语句，熟悉StarRocks语法"
        return self.model_client.call(system_prompt, user_prompt.strip())