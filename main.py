import json
import os
from utils.file_utils import load_json_file, save_json_file, get_table_schemas
from utils.db_utils import StarRocksClient
from agents.schema_linker import SchemaLinker
from agents.planner import Planner
from agents.sqlgen_agent import SQLGenAgent
from agents.debugger import Debugger


def main():
    # 1. 加载配置
    config = load_json_file("configs/config.json")
    if not config:
        print("配置文件加载失败，程序退出")
        return

    # 2. 初始化组件
    print("正在初始化各Agent和数据库客户端...")
    # 2.1 初始化agents
    schema_linker = SchemaLinker(
        model_config=config["model_configs"]["schema_linker"],
        few_shot_path=config["file_paths"]["few_shots"]["schema_linker"]
    )

    planner = Planner(
        model_config=config["model_configs"]["planner"],
        few_shot_path=config["file_paths"]["few_shots"]["planner"]
    )

    sqlgen_agent = SQLGenAgent(
        model_config=config["model_configs"]["sqlgen_agent"],
        few_shot_path=config["file_paths"]["few_shots"]["sqlgen"]
    )

    debugger = Debugger(
        model_config=config["model_configs"]["debugger"],
        few_shot_path=config["file_paths"]["few_shots"]["debugger"]
    )

    # 2.2 初始化数据库客户端
    db_config = config["database_config"]["starrocks"]
    db_client = StarRocksClient(
        host=db_config["host"],
        port=db_config["port"],
        user=db_config["user"],
        password=db_config["password"],
        database=db_config["database"]
    )

    # 3. 加载数据集
    dataset_path = "final_dataset.json"
    print(f"正在加载数据集: {dataset_path}")
    dataset = load_json_file(dataset_path)
    if not dataset or not isinstance(dataset, list):
        print(f"数据集文件 '{dataset_path}' 不存在或格式不正确，程序退出。")
        return
    print(f"成功加载 {len(dataset)} 条问题。")

    # 4. 准备存储所有结果
    all_results = []

    # 获取输出路径
    output_path = config["file_paths"].get("batch_output_path", "sql_results_batch.json")
    # 检查是否已有结果文件，如果有则加载已有的结果（避免覆盖）
    if os.path.exists(output_path):
        existing_results = load_json_file(output_path)
        if existing_results and isinstance(existing_results, list):
            all_results = existing_results
            print(f"已加载现有结果文件，当前已有 {len(all_results)} 条结果")

    # 5. 循环处理每条数据
    total_questions = len(dataset)
    for idx, item in enumerate(dataset):
        # 检查是否已经处理过这条数据（通过sql_id判断）
        sql_id = item.get("sql_id", f"unknown_id_{idx}")
        if any(result["sql_id"] == sql_id for result in all_results):
            print(f"\n{'=' * 50}")
            print(f"第 {idx + 1}/{total_questions} 条问题（sql_id: {sql_id}）已处理过，跳过")
            print(f"{'=' * 50}")
            continue

        print(f"\n{'=' * 50}")
        print(f"处理第 {idx + 1}/{total_questions} 条问题")
        print(f"{'=' * 50}")

        # 为每个问题创建一个结果字典，用于记录全过程
        current_result = {
            "sql_id": sql_id,
            "question": item.get("question", ""),
            "table_list": item.get("table_list", []),
            "status": "failed",  # 初始状态为失败
            "schema_link": None,
            "plan": None,
            "generated_sql": None,
            "final_sql": None,
            "execution_result": None,
            "error": None,
            "debug_history": [],  # 新增：记录调试历史
            "process_time": str(pd.Timestamp.now())  # 新增：记录处理时间
        }

        try:
            question = current_result["question"]
            table_list = current_result["table_list"]
            knowledge = item.get("knowledge", "")

            # 3.1 获取表结构
            table_schemas = get_table_schemas(
                schema_path=config["file_paths"]["schema_path"],
                table_names=table_list
            )
            if not table_schemas:
                current_result["error"] = "无法获取有效的表结构"
                print(current_result["error"])
                continue

            # 3.2 Schema Linking
            print("\n--- 步骤 1: Schema Linking ---")
            schema_link = schema_linker.generate_schema_link(question, table_schemas, knowledge)
            print(schema_link)
            current_result["schema_link"] = schema_link
            if not schema_link:
                current_result["error"] = "Schema Linking 失败"
                print(current_result["error"])
                continue
            print("Schema Link 结果:", json.dumps(schema_link, indent=2, ensure_ascii=False)[:200] + "...")  # 只打印前200字符

            # 3.3 生成解决计划
            print("\n--- 步骤 2: 生成解决计划 ---")
            plan = planner.generate_plan(question, schema_link, table_schemas, knowledge)
            current_result["plan"] = plan
            if not plan:
                current_result["error"] = "计划生成失败"
                print(current_result["error"])
                continue
            print("解决计划:", plan[:200] + "...")  # 只打印前200字符

            # 3.4 生成初始SQL
            print("\n--- 步骤 3: 生成初始SQL ---")
            generated_sql = sqlgen_agent.generate_sql(question, schema_link, plan, table_schemas)
            current_result["generated_sql"] = generated_sql
            current_result["final_sql"] = generated_sql  # 初始时最终SQL就是生成的SQL
            if not generated_sql:
                current_result["error"] = "初始SQL生成失败"
                print(current_result["error"])
                continue
            print("初始SQL:", generated_sql)

            # 3.5 执行SQL并调试（核心改进：错误反馈循环）
            print("\n--- 步骤 4: 执行SQL并调试 ---")
            current_sql = generated_sql
            final_db_result = None
            error_msg = None

            for attempt in range(config["max_debug_attempts"]):
                # 执行SQL
                result, error = db_client.execute_sql(current_sql)

                # 成功执行
                if not error:
                    final_db_result = result
                    current_result["status"] = "success"
                    print(f"SQL执行成功（尝试 {attempt + 1}/{config['max_debug_attempts']}）")
                    break

                # 执行失败：收集错误信息并调试
                error_msg = error
                debug_info = {
                    "attempt": attempt + 1,
                    "sql": current_sql,
                    "error": error_msg[:200] + "..."  # 截取部分错误信息
                }
                current_result["debug_history"].append(debug_info)

                print(f"SQL执行错误（尝试 {attempt + 1}/{config['max_debug_attempts']}）: {error_msg[:200]}...")

                # 最后一次尝试失败，不再调试
                if attempt >= config["max_debug_attempts"] - 1:
                    print("达到最大调试次数，停止尝试")
                    break

                # 调用Debugger修正SQL
                print("正在调用Debugger修正SQL...")
                fixed_sql = debugger.debug_sql(
                    question=question,
                    original_sql=current_sql,
                    error_msg=error_msg,
                    schema_link=schema_link,
                    table_schemas=table_schemas,
                    knowledge=knowledge
                )

                if not fixed_sql:
                    print("Debugger未能生成有效的修正SQL")
                    break

                # 更新当前SQL并记录调试结果
                current_sql = fixed_sql
                current_result["final_sql"] = current_sql
                print(f"Debugger修正后的SQL（尝试 {attempt + 2}）: {current_sql}")

            # 记录最终执行结果
            current_result["execution_result"] = final_db_result
            current_result["error"] = error_msg

            if final_db_result:
                print("SQL执行成功，结果预览:", str(final_db_result)[:200] + "...")
            else:
                print(f"SQL执行失败，最后错误: {error_msg[:200]}...")

        except Exception as e:
            # 捕获处理过程中发生的任何未预料的异常
            error_info = f"处理过程中发生严重错误: {str(e)}"
            current_result["error"] = error_info
            print(error_info)

        # 将当前问题的结果加入总结果列表
        all_results.append(current_result)

        # 每条处理完后立即保存所有结果
        save_success = save_json_file(all_results, output_path)
        if save_success:
            print(f"\n第 {idx + 1} 条问题处理完毕，已保存到: {output_path}")
            print(f"当前累计保存 {len(all_results)}/{total_questions} 条结果")
        else:
            print(f"\n第 {idx + 1} 条问题处理完毕，但保存结果失败！")

    # 6. 最终确认保存
    final_save_success = save_json_file(all_results, output_path)
    print("\n" + "=" * 50)
    if final_save_success:
        print(f"所有问题处理完毕！最终结果已保存到: {output_path}")
        print(f"共处理 {len(all_results)} 条问题（成功: {sum(1 for r in all_results if r['status'] == 'success')} 条）")
    else:
        print("所有问题处理完毕，但最终保存结果失败！")

    # 7. 关闭数据库连接
    db_client.close()
    print("数据库连接已关闭。")


# 导入pandas用于时间戳（如果没有安装，需要先执行 pip install pandas）
try:
    import pandas as pd
except ImportError:
    # 如果没有pandas，使用datetime替代
    import datetime


    class PandasTimestamp:
        @staticmethod
        def now():
            return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


    pd = type('pd', (), {'Timestamp': PandasTimestamp})()

if __name__ == "__main__":
    main()