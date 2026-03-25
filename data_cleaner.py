import pandas as pd
import numpy as np

class DataCleaner:
    def __init__(self):
        self.clean_log = []
    
    def clean(self, df):
        self.clean_log = []
        df_cleaned = df.copy()
        
        df_cleaned = self._handle_duplicates(df_cleaned)
        df_cleaned = self._handle_missing_values(df_cleaned)
        df_cleaned = self._handle_outliers(df_cleaned)
        df_cleaned = self._convert_data_types(df_cleaned)
        df_cleaned = self._validate_data(df_cleaned)
        
        self._print_clean_log()
        
        return df_cleaned
    
    def _handle_duplicates(self, df):
        before_count = len(df)
        duplicates = df.duplicated().sum()
        
        if duplicates > 0:
            df = df.drop_duplicates(keep='first')
            after_count = len(df)
            self.clean_log.append(f'[重复值处理] 删除 {duplicates} 条重复记录 ({before_count} -> {after_count})')
        else:
            self.clean_log.append('[重复值处理] 未发现重复记录')
        
        return df
    
    def _handle_missing_values(self, df):
        missing_stats = df.isnull().sum()
        missing_cols = missing_stats[missing_stats > 0]
        
        if len(missing_cols) == 0:
            self.clean_log.append('[缺失值处理] 未发现缺失值')
            return df
        
        for col in missing_cols.index:
            missing_count = missing_cols[col]
            missing_ratio = missing_count / len(df) * 100
            
            if col == '支付金额':
                df = df.dropna(subset=[col])
                self.clean_log.append(f'[缺失值处理] 支付金额缺失 {missing_count} 条 ({missing_ratio:.2f}%)，已删除')
            
            elif col == '省份':
                mode_province = df['省份'].mode()[0] if not df['省份'].mode().empty else '未知'
                df['省份'] = df['省份'].fillna(mode_province)
                self.clean_log.append(f'[缺失值处理] 省份缺失 {missing_count} 条 ({missing_ratio:.2f}%)，已填充为众数: {mode_province}')
            
            elif col == '支付方式':
                mode_payment = df['支付方式'].mode()[0] if not df['支付方式'].mode().empty else '未知'
                df['支付方式'] = df['支付方式'].fillna(mode_payment)
                self.clean_log.append(f'[缺失值处理] 支付方式缺失 {missing_count} 条 ({missing_ratio:.2f}%)，已填充为众数: {mode_payment}')
            
            elif col == '销量':
                median_qty = df['销量'].median()
                df['销量'] = df['销量'].fillna(median_qty)
                self.clean_log.append(f'[缺失值处理] 销量缺失 {missing_count} 条 ({missing_ratio:.2f}%)，已填充为中位数: {median_qty}')
            
            else:
                df = df.dropna(subset=[col])
                self.clean_log.append(f'[缺失值处理] {col}缺失 {missing_count} 条 ({missing_ratio:.2f}%)，已删除')
        
        return df
    
    def _handle_outliers(self, df):
        if '支付金额' not in df.columns:
            self.clean_log.append('[异常值处理] 未找到支付金额字段')
            return df
        
        Q1 = df['支付金额'].quantile(0.25)
        Q3 = df['支付金额'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        lower_bound = max(0, lower_bound)
        
        outliers = df[(df['支付金额'] < lower_bound) | (df['支付金额'] > upper_bound)]
        outlier_count = len(outliers)
        
        if outlier_count > 0:
            before_mean = df['支付金额'].mean()
            
            df.loc[df['支付金额'] < lower_bound, '支付金额'] = lower_bound
            df.loc[df['支付金额'] > upper_bound, '支付金额'] = upper_bound
            
            after_mean = df['支付金额'].mean()
            self.clean_log.append(f'[异常值处理] 发现 {outlier_count} 条金额异常值')
            self.clean_log.append(f'  - 下界: {lower_bound:.2f}, 上界: {upper_bound:.2f}')
            self.clean_log.append(f'  - 处理方式: 截断至边界值')
            self.clean_log.append(f'  - 均值变化: {before_mean:.2f} -> {after_mean:.2f}')
        else:
            self.clean_log.append('[异常值处理] 未发现金额异常值')
        
        if '销量' in df.columns:
            qty_outliers = df[df['销量'] < 0]
            if len(qty_outliers) > 0:
                df.loc[df['销量'] < 0, '销量'] = 0
                self.clean_log.append(f'[异常值处理] 销量负值 {len(qty_outliers)} 条，已修正为0')
        
        return df
    
    def _convert_data_types(self, df):
        if '下单时间' in df.columns:
            try:
                df['下单时间'] = pd.to_datetime(df['下单时间'])
                self.clean_log.append('[数据类型] 下单时间已转换为datetime类型')
            except Exception as e:
                self.clean_log.append(f'[数据类型] 下单时间转换失败: {str(e)}')
        
        if '支付金额' in df.columns:
            df['支付金额'] = pd.to_numeric(df['支付金额'], errors='coerce')
            self.clean_log.append('[数据类型] 支付金额已转换为数值类型')
        
        if '销量' in df.columns:
            df['销量'] = pd.to_numeric(df['销量'], errors='coerce').astype(int)
            self.clean_log.append('[数据类型] 销量已转换为整数类型')
        
        return df
    
    def _validate_data(self, df):
        invalid_amounts = df[df['支付金额'] <= 0]
        if len(invalid_amounts) > 0:
            df = df[df['支付金额'] > 0]
            self.clean_log.append(f'[数据验证] 删除 {len(invalid_amounts)} 条金额<=0的无效记录')
        
        invalid_qty = df[df['销量'] <= 0]
        if len(invalid_qty) > 0:
            df = df[df['销量'] > 0]
            self.clean_log.append(f'[数据验证] 删除 {len(invalid_qty)} 条销量<=0的无效记录')
        
        self.clean_log.append(f'[数据验证] 最终有效记录数: {len(df)}')
        
        return df
    
    def _print_clean_log(self):
        print('\n' + '='*50)
        print('数据清洗日志')
        print('='*50)
        for log in self.clean_log:
            print(log)
        print('='*50 + '\n')
    
    def get_clean_summary(self):
        return self.clean_log
