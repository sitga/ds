import os
import sys
from data_reader import DataReader
from data_cleaner import DataCleaner
from time_analyzer import TimeAnalyzer
from product_analyzer import ProductAnalyzer
from user_analyzer import UserAnalyzer
from transaction_analyzer import TransactionAnalyzer
from visualizer import Visualizer
from report_generator import ReportGenerator

class SalesAnalysisApp:
    def __init__(self):
        self.reader = DataReader()
        self.cleaner = DataCleaner()
        self.visualizer = Visualizer()
        self.report_generator = ReportGenerator()
        
        self.df = None
        self.df_cleaned = None
        
        self.time_analyzer = None
        self.product_analyzer = None
        self.user_analyzer = None
        self.transaction_analyzer = None
    
    def load_data(self, file_path):
        print(f'\n正在读取数据文件: {file_path}')
        self.df = self.reader.read_file(file_path)
        
        info = self.reader.get_data_info(self.df)
        print(f'\n数据信息:')
        print(f'  总记录数: {info["总记录数"]}')
        print(f'  字段数量: {info["字段数量"]}')
        if '时间范围' in info:
            print(f'  时间范围: {info["时间范围"]}')
        
        return self.df
    
    def clean_data(self):
        if self.df is None:
            raise ValueError('请先加载数据')
        
        print('\n开始数据清洗...')
        self.df_cleaned = self.cleaner.clean(self.df)
        
        return self.df_cleaned
    
    def analyze(self):
        if self.df_cleaned is None:
            raise ValueError('请先清洗数据')
        
        print('\n开始数据分析...')
        
        print('  - 时间维度分析')
        self.time_analyzer = TimeAnalyzer(self.df_cleaned)
        
        print('  - 商品维度分析')
        self.product_analyzer = ProductAnalyzer(self.df_cleaned)
        
        print('  - 用户维度分析')
        self.user_analyzer = UserAnalyzer(self.df_cleaned)
        
        print('  - 交易维度分析')
        self.transaction_analyzer = TransactionAnalyzer(self.df_cleaned)
        
        print('数据分析完成!')
    
    def generate_charts(self):
        if not all([self.time_analyzer, self.product_analyzer, 
                   self.user_analyzer, self.transaction_analyzer]):
            raise ValueError('请先执行分析')
        
        print('\n开始生成可视化图表...')
        chart_files = self.visualizer.generate_all_charts(
            self.time_analyzer, self.product_analyzer,
            self.user_analyzer, self.transaction_analyzer
        )
        
        return chart_files
    
    def generate_report(self):
        if not all([self.time_analyzer, self.product_analyzer, 
                   self.user_analyzer, self.transaction_analyzer]):
            raise ValueError('请先执行分析')
        
        print('\n开始生成分析报告...')
        
        time_summary = self.time_analyzer.get_summary()
        product_summary = self.product_analyzer.get_summary()
        user_summary = self.user_analyzer.get_summary()
        transaction_summary = self.transaction_analyzer.get_summary()
        
        report_text = self.report_generator.generate_report(
            self.df_cleaned, time_summary, product_summary,
            user_summary, transaction_summary,
            self.time_analyzer, self.product_analyzer,
            self.user_analyzer, self.transaction_analyzer
        )
        
        self.report_generator.print_report(report_text)
        
        report_file = self.report_generator.save_report(report_text)
        
        return report_text, report_file
    
    def run(self, file_path=None):
        print('='*60)
        print('电商销售数据分析系统')
        print('='*60)
        
        if file_path is None:
            default_path = os.path.join('data', 'sales_data.csv')
            if os.path.exists(default_path):
                file_path = default_path
            else:
                print('\n未找到默认数据文件，请先生成示例数据:')
                print('  python generate_data.py')
                return
        
        try:
            self.load_data(file_path)
            self.clean_data()
            self.analyze()
            self.generate_charts()
            self.generate_report()
            
            print('\n' + '='*60)
            print('分析完成!')
            print('='*60)
            print(f'\n输出文件:')
            print(f'  - 图表目录: charts/')
            print(f'  - 报告目录: reports/')
            
        except Exception as e:
            print(f'\n错误: {str(e)}')
            import traceback
            traceback.print_exc()


def main():
    app = SalesAnalysisApp()
    
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        app.run(file_path)
    else:
        app.run()


if __name__ == '__main__':
    main()
