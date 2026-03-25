"""
数据清洗模块 - 处理缺失值、异常值、重复值
"""
import pandas as pd
import numpy as np


class DataCleaner:
    """销售数据清洗器"""

    def __init__(self, data):
        self.original_data = data.copy()
        self.cleaned_data = None
        self.cleaning_log = []

    def clean(self):
        """执行完整的数据清洗流程"""
        print("=" * 50)
        print("开始数据清洗...")
        print("=" * 50)
        
        self.cleaned_data = self.original_data.copy()
        
        # 记录原始数据状态
        original_count = len(self.cleaned_data)
        self.cleaning_log.append(f"原始数据行数: {original_count}")
        
        # 步骤1: 处理重复值
        self._remove_duplicates()
        
        # 步骤2: 处理缺失值
        self._handle_missing_values()
        
        # 步骤3: 处理异常值
        self._handle_outliers()
        
        # 步骤4: 数据类型转换
        self._convert_data_types()
        
        # 步骤5: 数据标准化
        self._standardize_data()
        
        # 记录清洗结果
        final_count = len(self.cleaned_data)
        removed_count = original_count - final_count
        self.cleaning_log.append(f"清洗后数据行数: {final_count}")
        self.cleaning_log.append(f"删除数据行数: {removed_count}")
        
        print("=" * 50)
        print("数据清洗完成")
        print("=" * 50)
        
        return self.cleaned_data

    def _remove_duplicates(self):
        """删除重复订单"""
        before_count = len(self.cleaned_data)
        
        # 基于订单号去重
        self.cleaned_data = self.cleaned_data.drop_duplicates(subset=['订单号'], keep='first')
        
        after_count = len(self.cleaned_data)
        removed = before_count - after_count
        
        if removed > 0:
            self.cleaning_log.append(f"删除重复订单: {removed} 条")
            print(f"删除重复订单: {removed} 条")

    def _handle_missing_values(self):
        """处理缺失值"""
        missing_before = self.cleaned_data.isnull().sum().sum()
        
        # 各字段缺失值处理策略
        # 订单号: 不能缺失，删除
        self.cleaned_data = self.cleaned_data.dropna(subset=['订单号'])
        
        # 用户ID: 填充为'未知用户'
        self.cleaned_data['用户ID'] = self.cleaned_data['用户ID'].fillna('未知用户')
        
        # 商品类别: 填充为'未分类'
        self.cleaned_data['商品类别'] = self.cleaned_data['商品类别'].fillna('未分类')
        
        # 下单时间: 删除缺失行（时间很重要）
        self.cleaned_data = self.cleaned_data.dropna(subset=['下单时间'])
        
        # 支付金额: 填充为0或删除（根据业务决定）
        self.cleaned_data = self.cleaned_data.dropna(subset=['支付金额'])
        
        # 销量: 填充为1（默认购买1件）
        self.cleaned_data['销量'] = self.cleaned_data['销量'].fillna(1)
        
        # 省份: 填充为'未知省份'
        self.cleaned_data['省份'] = self.cleaned_data['省份'].fillna('未知省份')
        
        # 支付方式: 填充为'未知方式'
        self.cleaned_data['支付方式'] = self.cleaned_data['支付方式'].fillna('未知方式')
        
        missing_after = self.cleaned_data.isnull().sum().sum()
        self.cleaning_log.append(f"处理缺失值: 从 {missing_before} 减少到 {missing_after}")
        print(f"处理缺失值完成")

    def _handle_outliers(self):
        """处理异常值"""
        outlier_count = 0
        
        # 支付金额异常值处理（负值或过大值）
        # 删除负值
        negative_amount = self.cleaned_data[self.cleaned_data['支付金额'] < 0]
        if len(negative_amount) > 0:
            outlier_count += len(negative_amount)
            self.cleaned_data = self.cleaned_data[self.cleaned_data['支付金额'] >= 0]
            print(f"删除负支付金额: {len(negative_amount)} 条")
        
        # 使用IQR方法检测异常高值
        Q1 = self.cleaned_data['支付金额'].quantile(0.25)
        Q3 = self.cleaned_data['支付金额'].quantile(0.75)
        IQR = Q3 - Q1
        upper_bound = Q3 + 3 * IQR  # 使用3倍IQR，保留更多数据
        
        extreme_outliers = self.cleaned_data[self.cleaned_data['支付金额'] > upper_bound]
        if len(extreme_outliers) > 0:
            # 对于极端异常值，可以选择删除或保留（这里保留但记录）
            print(f"检测到极端高支付金额: {len(extreme_outliers)} 条（已保留）")
        
        # 销量异常值处理
        # 删除负销量
        negative_quantity = self.cleaned_data[self.cleaned_data['销量'] < 0]
        if len(negative_quantity) > 0:
            outlier_count += len(negative_quantity)
            self.cleaned_data = self.cleaned_data[self.cleaned_data['销量'] >= 0]
            print(f"删除负销量: {len(negative_quantity)} 条")
        
        # 销量上限（单订单超过1000件视为异常）
        extreme_quantity = self.cleaned_data[self.cleaned_data['销量'] > 1000]
        if len(extreme_quantity) > 0:
            print(f"检测到超大销量订单: {len(extreme_quantity)} 条（已保留）")
        
        if outlier_count > 0:
            self.cleaning_log.append(f"处理异常值: 删除 {outlier_count} 条")

    def _convert_data_types(self):
        """转换数据类型"""
        try:
            # 下单时间转换为datetime
            self.cleaned_data['下单时间'] = pd.to_datetime(self.cleaned_data['下单时间'])
            
            # 支付金额转换为数值型
            self.cleaned_data['支付金额'] = pd.to_numeric(self.cleaned_data['支付金额'], errors='coerce')
            
            # 销量转换为整数
            self.cleaned_data['销量'] = pd.to_numeric(self.cleaned_data['销量'], errors='coerce').fillna(1).astype(int)
            
            # 字符串字段清理
            str_columns = ['订单号', '用户ID', '商品类别', '省份', '支付方式']
            for col in str_columns:
                self.cleaned_data[col] = self.cleaned_data[col].astype(str).str.strip()
            
            print("数据类型转换完成")
            self.cleaning_log.append("数据类型转换完成")
        except Exception as e:
            print(f"数据类型转换出错: {e}")

    def _standardize_data(self):
        """标准化数据"""
        # 省份名称标准化
        province_mapping = {
            '北京市': '北京', '天津市': '天津', '上海市': '上海', '重庆市': '重庆',
            '新疆维吾尔自治区': '新疆', '西藏自治区': '西藏', '内蒙古自治区': '内蒙古',
            '宁夏回族自治区': '宁夏', '广西壮族自治区': '广西',
            '省': '', '市': ''
        }
        
        for old, new in province_mapping.items():
            self.cleaned_data['省份'] = self.cleaned_data['省份'].str.replace(old, new, regex=False)
        
        # 支付方式标准化
        payment_mapping = {
            'wechat': '微信支付', 'alipay': '支付宝', 'weixin': '微信支付',
            '微信': '微信支付', '支付宝': '支付宝', '银行卡': '银行卡支付',
            '信用卡': '银行卡支付', '借记卡': '银行卡支付'
        }
        
        for old, new in payment_mapping.items():
            self.cleaned_data['支付方式'] = self.cleaned_data['支付方式'].str.replace(old, new, regex=False)
        
        print("数据标准化完成")
        self.cleaning_log.append("数据标准化完成")

    def get_cleaning_report(self):
        """获取清洗报告"""
        return {
            '清洗日志': self.cleaning_log,
            '原始数据量': len(self.original_data),
            '清洗后数据量': len(self.cleaned_data),
            '删除数据量': len(self.original_data) - len(self.cleaned_data)
        }
