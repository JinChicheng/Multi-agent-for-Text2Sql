# Multi-Agent SQL生成系统

这是一个基于多智能体架构的SQL自动生成系统，专门用于将自然语言问题转换为StarRocks SQL查询。系统采用分层设计，通过多个专业化Agent协作，实现从问题理解到SQL生成的完整流程。

## 🎯 项目特色

- **多智能体协作**：4个专业化Agent分工协作，提高SQL生成准确性
- **分层架构设计**：清晰的功能分层，易于扩展和维护
- **智能调试机制**：内置错误诊断和SQL调试功能
- **Few-Shot学习**：基于示例学习，提高生成质量
- **StarRocks优化**：专门针对StarRocks数据库语法优化

## 🏗️ 系统架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    用户输入 (自然语言问题)                      │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│              Multi-Agent SQL 生成系统                        │
├─────────────────────────────────────────────────────────────┤
│  1. SchemaLinker (模式链接器)                               │
│     ├── 实体/属性识别                                         │
│     ├── 表结构关联                                            │
│     └── 字段映射                                              │
└─────────────────────┬───────────────────────────────────────┘
                      │ Schema Link
┌─────────────────────▼───────────────────────────────────────┐
│  2. Planner (计划生成器)                                     │
│     ├── 问题分解                                              │
│     ├── 步骤规划                                              │
│     └── 执行策略                                              │
└─────────────────────┬───────────────────────────────────────┘
                      │ 执行计划
┌─────────────────────▼───────────────────────────────────────┐
│  3. SQLGenAgent (SQL生成器)                                 │
│     ├── SQL模板生成                                           │
│     ├── 语法优化                                              │
│     └── StarRocks适配                                        │
└─────────────────────┬───────────────────────────────────────┘
                      │ 初始SQL
┌─────────────────────▼───────────────────────────────────────┐
│  4. Debugger (调试器)                                       │
│     ├── 错误检测                                              │
│     ├── 问题诊断                                              │
│     └── SQL修正                                              │
└─────────────────────┬───────────────────────────────────────┘
                      │ 最终SQL
┌─────────────────────▼───────────────────────────────────────┐
│              StarRocks 数据库                                │
│     ├── SQL执行                                              │
│     ├── 结果返回                                              │
│     └── 错误反馈                                              │
└─────────────────────────────────────────────────────────────┘
```

### Agent详细介绍

#### 1. SchemaLinker (模式链接器)
- **职责**：将自然语言问题中的实体和属性与数据库表结构进行关联
- **输入**：问题描述、表结构信息
- **输出**：Schema Link映射关系
- **特点**：精准的实体识别和字段映射

#### 2. Planner (计划生成器)
- **职责**：将复杂问题分解为可执行的步骤计划
- **输入**：问题、Schema Link、表结构
- **输出**：分步执行计划
- **特点**：逻辑清晰，步骤明确

#### 3. SQLGenAgent (SQL生成器)
- **职责**：根据计划和Schema Link生成初始SQL
- **输入**：问题、Schema Link、计划、表结构
- **输出**：初始SQL查询
- **特点**：符合StarRocks语法，支持复杂查询

#### 4. Debugger (调试器)
- **职责**：检测和修正SQL错误
- **输入**：错误SQL、错误信息、问题上下文
- **输出**：修正后的SQL
- **特点**：智能错误诊断和自动修正

## 📁 项目结构

```
multi_agent_sql/
├── main.py                    # 主程序入口
├── agents/                    # Agent模块
│   ├── schema_linker.py       # 模式链接器
│   ├── planner.py            # 计划生成器
│   ├── sqlgen_agent.py       # SQL生成器
│   └── debugger.py           # 调试器
├── utils/                     # 工具模块
│   ├── model_client.py       # 模型客户端
│   ├── db_utils.py           # 数据库工具
│   └── file_utils.py         # 文件工具
├── configs/                   # 配置文件
│   └── config.json          # 主配置文件
└── README.md                 # 项目说明
```

## 🛠️ 准备工作

### 环境要求

- **Python版本**：3.8+
- **数据库**：StarRocks 2.0+
- **操作系统**：Windows/Linux/macOS

### 1. 依赖安装

```bash
# 安装Python依赖
pip install -r requirements.txt

# 主要依赖包：
# pymysql              # StarRocks连接
# volcenginesdkarkruntime  # 火山引擎API
# pandas               # 数据处理
# json5               # JSON配置
```

### 2. 配置文件设置

编辑 `configs/config.json` 文件，配置以下信息：

#### 模型API配置
```json
{
  "model_configs": {
    "schema_linker": {
      "model_name": "你的模型名称",
      "api_key": "你的API密钥",
      "base_url": "https://ark.cn-beijing.volces.com/api/v3"
    },
    "planner": {
      "model_name": "你的模型名称",
      "api_key": "你的API密钥",
      "base_url": "https://ark.cn-beijing.volces.com/api/v3"
    },
    "sqlgen_agent": {
      "model_name": "你的模型名称",
      "api_key": "你的API密钥",
      "base_url": "https://ark.cn-beijing.volces.com/api/v3"
    },
    "debugger": {
      "model_name": "你的模型名称",
      "api_key": "你的API密钥",
      "base_url": "https://ark.cn-beijing.volces.com/api/v3"
    }
  }
}
```

#### 数据库配置
```json
{
  "database_config": {
    "starrocks": {
      "host": "127.0.0.1",
      "port": 9030,
      "user": "root",
      "password": "你的密码",
      "database": "你的数据库名"
    }
  }
}
```

### 3. 数据准备

#### 必需文件
1. **schema.json**：数据库表结构定义
2. **final_dataset.json**：待处理的问题数据集
3. **few_shots/**：各Agent的示例文件
   - schema_linker_fewshots.json
   - planner_fewshots.json
   - sqlgen_fewshots.json
   - debugger_fewshots.json

#### 数据集格式
```json
[
  {
    "sql_id": "unique_id",
    "question": "你的自然语言问题",
    "table_list": ["table1", "table2"],
    "knowledge": "相关知识提示（可选）"
  }
]
```

### 4. StarRocks数据库准备

1. **启动StarRocks服务**
```bash
# Linux/macOS
./starrocks/bin/start_fe.sh --daemon
./starrocks/bin/start_be.sh --daemon

# Windows
starrocks\bin\start_fe.bat
starrocks\bin\start_be.bat
```

2. **创建数据库和表**
```sql
CREATE DATABASE tencent;
USE tencent;
-- 创建你的业务表
CREATE TABLE your_table (
    id INT,
    name VARCHAR(100),
    -- 其他字段
);
```

3. **导入测试数据**
```sql
LOAD DATA LOCAL INPATH 'your_data.csv' 
INTO TABLE your_table;
```

### 5. API密钥获取

#### 火山引擎API配置
1. 访问 [火山引擎控制台](https://console.volcengine.com/)
2. 创建应用并获取API Key
3. 确保账户有足够的额度

### 6. 运行测试

```bash
# 运行主程序
python main.py

# 程序会依次执行：
# 1. 初始化所有Agent
# 2. 连接StarRocks数据库
# 3. 加载问题数据集
# 4. 逐个处理问题并生成SQL
# 5. 执行SQL并返回结果
# 6. 保存结果到文件
```

## 📊 输出结果

程序运行后会生成以下文件：

- **sql_results_batch.json**：批量处理结果
- **results/generated_sql_results.json**：详细执行记录

结果包含：
- 问题ID和问题描述
- Schema Link映射
- 执行计划
- 生成的SQL
- 执行结果
- 调试历史
- 处理时间

## 🔧 高级配置

### 调试参数
```json
{
  "max_debug_attempts": 3,  // 最大调试次数
  "temperature": 0.3,       // 模型生成随机性
  "output_path": "results/" // 结果输出路径
}
```

### 性能优化
- 调整批处理大小
- 配置模型并发数
- 优化数据库连接池

## 📈 使用示例

```python
# 简单使用示例
python main.py

# 输出示例：
# 正在初始化各Agent和数据库客户端...
# 成功加载 100 条问题。
# 处理第 1/100 条问题
# Schema Link: [{"table": "users", "field": "name"}]
# Plan: 1. 查找用户表 2. 筛选条件 3. 返回结果
# Generated SQL: SELECT name FROM users WHERE ...
# 执行成功！
```

## 🤝 贡献指南

1. Fork本项目
2. 创建功能分支
3. 提交更改
4. 创建Pull Request

## 🆘 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查StarRocks服务状态
   - 验证连接参数
   - 确认防火墙设置

2. **API调用失败**
   - 检查API密钥有效性
   - 确认网络连接
   - 验证API配额

3. **SQL执行错误**
   - 检查表结构定义
   - 验证字段名拼写
   - 确认语法兼容性

### 日志查看
```bash
# 查看详细日志
python main.py > output.log 2>&1

# 实时监控
tail -f output.log
```

---

**注意**：请确保在生产环境使用前充分测试，并根据实际需求调整配置参数。