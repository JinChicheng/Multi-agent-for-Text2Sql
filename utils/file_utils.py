import json
import os


def load_json_file(file_path):
    """加载JSON文件"""
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"JSON解析错误: {file_path}")
        return None
    except Exception as e:
        print(f"文件读取错误 {file_path}: {str(e)}")
        return None


def save_json_file(data, file_path):
    """保存数据到JSON文件"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"文件保存错误 {file_path}: {str(e)}")
        return False


def get_table_schemas(schema_path, table_names):
    """获取指定表的结构信息"""
    all_schemas = load_json_file(schema_path)
    if not all_schemas:
        return {}

    table_schema_map = {
        table.get("table_name"): table
        for table in all_schemas
        if table.get("table_name")
    }

    result = {}
    for table_name in table_names:
        if table_name in table_schema_map:
            result[table_name] = table_schema_map[table_name]
        else:
            print(f"警告: 未找到表 {table_name} 的结构信息")
    return result