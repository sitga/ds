"""
数据读取模块 - 支持Excel和CSV格式
"""
import pandas as pd
import os


class DataLoader:
    """销售数据加载器"""

    REQUIRED_COLUMNS = ['订单号', '用户ID', '商品类别', '下单时间', '支付金额', '销量', '省份', '支付方式']

    def __init__(self):
        self.data = None

    def load_excel(self, file_path):
        """加载Excel文件"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            self.data = pd.read_excel(file_path)
            print(f"成功加载Excel文件: {file_path}")
            print(f"数据行数: {len(self.data)}")
            self._validate_columns()
            return self.data
        except Exception as e:
            print(f"加载Excel文件失败: {e}")
            raise

    def load_csv(self, file_path, encoding='utf-8'):
        """加载CSV文件"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            # 尝试不同编码
            try:
                self.data = pd.read_csv(file_path, encoding=encoding)
            except UnicodeDecodeError:
                self.data = pd.read_csv(file_path, encoding='gbk')
            
            print(f"成功加载CSV文件: {file_path}")
            print(f"数据行数: {len(self.data)}")
            self._validate_columns()
            return self.data
        except Exception as e:
            print(f"加载CSV文件失败: {e}")
            raise

    def load(self, file_path):
        """自动识别文件类型并加载"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in ['.xlsx', '.xls']:
            return self.load_excel(file_path)
        elif ext == '.csv':
            return self.load_csv(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {ext}")

    def _validate_columns(self):
        """验证必需列是否存在"""
        missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in self.data.columns]
        if missing_cols:
            raise ValueError(f"缺少必需列: {missing_cols}")
        print(f"列验证通过，共 {len(self.data.columns)} 列")

    def get_data_info(self):
        """获取数据基本信息"""
        if self.data is None:
            return "数据未加载"
        
        info = {
            '总行数': len(self.data),
            '总列数': len(self.data.columns),
            '列名': list(self.data.columns),
            '数据类型': self.data.dtypes.to_dict(),
            '缺失值统计': self.data.isnull().sum().to_dict()
        }
        return info

    def preview(self, n=5):
        """预览数据"""
        if self.data is None:
            return None
        return self.data.head(n)
