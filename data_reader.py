import pandas as pd
import os

class DataReader:
    def __init__(self):
        self.required_columns = ['订单号', '用户ID', '商品类别', '下单时间', '支付金额', '销量', '省份', '支付方式']
        self.column_mapping = {
            'order_id': '订单号',
            'user_id': '用户ID',
            'category': '商品类别',
            'order_time': '下单时间',
            'amount': '支付金额',
            'quantity': '销量',
            'province': '省份',
            'payment_method': '支付方式'
        }
    
    def read_file(self, file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f'文件不存在: {file_path}')
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.csv':
            df = self._read_csv(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            df = self._read_excel(file_path)
        else:
            raise ValueError(f'不支持的文件格式: {file_ext}')
        
        df = self._standardize_columns(df)
        self._validate_columns(df)
        
        return df
    
    def _read_csv(self, file_path):
        encodings = ['utf-8-sig', 'utf-8', 'gbk', 'gb2312', 'gb18030']
        
        for encoding in encodings:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                print(f'成功读取CSV文件，编码: {encoding}')
                return df
            except UnicodeDecodeError:
                continue
            except Exception as e:
                raise Exception(f'读取CSV文件失败: {str(e)}')
        
        raise Exception('无法识别CSV文件编码，请检查文件格式')
    
    def _read_excel(self, file_path):
        try:
            df = pd.read_excel(file_path)
            print(f'成功读取Excel文件')
            return df
        except Exception as e:
            raise Exception(f'读取Excel文件失败: {str(e)}')
    
    def _standardize_columns(self, df):
        df.columns = df.columns.str.strip()
        
        rename_dict = {}
        for col in df.columns:
            col_lower = col.lower().replace(' ', '_').replace('-', '_')
            if col_lower in self.column_mapping:
                rename_dict[col] = self.column_mapping[col_lower]
        
        df = df.rename(columns=rename_dict)
        
        return df
    
    def _validate_columns(self, df):
        missing_columns = [col for col in self.required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f'缺少必要字段: {missing_columns}\n必需字段: {self.required_columns}')
        
        print('字段验证通过')
    
    def get_data_info(self, df):
        info = {
            '总记录数': len(df),
            '字段数量': len(df.columns),
            '字段列表': list(df.columns),
            '数据类型': df.dtypes.to_dict(),
            '缺失值统计': df.isnull().sum().to_dict(),
            '重复记录数': df.duplicated().sum()
        }
        
        if '下单时间' in df.columns:
            try:
                df['下单时间'] = pd.to_datetime(df['下单时间'])
                info['时间范围'] = f"{df['下单时间'].min()} 至 {df['下单时间'].max()}"
            except:
                pass
        
        return info
