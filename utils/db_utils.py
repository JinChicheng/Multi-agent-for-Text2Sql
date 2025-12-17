import pymysql


class StarRocksClient:
    def __init__(self, host, port, user, password, database):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.connection = None

    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4'
            )
            return True
        except Exception as e:
            print(f"StarRocks连接失败: {str(e)}")
            return False

    def execute_sql(self, sql):
        """执行SQL并返回结果或错误信息"""
        if not self.connection:
            if not self.connect():
                return None, "数据库连接失败"

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql)
                result = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                return {"columns": columns, "data": result}, None
        except Exception as e:
            return None, str(e)
        finally:
            # 保持连接以便后续调试使用
            # self.connection.close()
            pass

    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()