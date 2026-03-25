"""
电商销售数据分析可视化系统 - 主程序入口

功能：
1. 读取本地 Excel/CSV 销售数据
2. 自动数据清洗（缺失值、异常值、重复值）
3. 四大维度分析：时间、商品、用户、交易
4. 生成可视化图表（折线图、柱状图、饼图、地域分布图）
5. 输出文字版分析报告

使用方法：
    python main.py --input data/sales_data.xlsx
    python main.py --input data/sales_data.csv
    python main.py --input data/sales_data.xlsx --output ./my_output
"""
import argparse
import os
import sys
import pandas as pd
from datetime import datetime

from data_loader import DataLoader
from data_cleaner import DataCleaner
from time_analysis import TimeAnalyzer
from product_analysis import ProductAnalyzer
from user_analysis import UserAnalyzer
from transaction_analysis import TransactionAnalyzer
from visualization import Visualizer
from report_generator import ReportGenerator


def create_sample_data(output_path='data/sample_sales_data.xlsx'):
    """创建示例销售数据"""
    import numpy as np
    
    np.random.seed(42)
    
    # 设置数据规模
    n_records = 5000
    
    # 定义数据选项
    categories = ['手机数码', '服装鞋包', '家居日用', '美妆护肤', '食品饮料', 
                  '母婴用品', '运动户外', '图书文具', '家电办公', '珠宝配饰']
    provinces = ['广东', '北京', '上海', '浙江', '江苏', '山东', '河南', '四川', 
                 '湖北', '湖南', '福建', '安徽', '河北', '陕西', '辽宁']
    payment_methods = ['微信支付', '支付宝', '银行卡支付']
    
    # 生成日期范围（最近6个月）
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 6, 30)
    date_range = pd.date_range(start=start_date, end=end_date, freq='h')
    
    # 生成订单时间（集中在某些时段）
    order_times_list = []
    for _ in range(n_records):
        dt = pd.Timestamp(np.random.choice(date_range))
        hour = dt.hour
        # 10-12点和20-22点是高峰，30%概率调整到高峰时段
        if not ((10 <= hour <= 12) or (20 <= hour <= 22)):
            if np.random.random() < 0.3:
                if np.random.random() < 0.5:
                    dt = dt.replace(hour=np.random.randint(10, 13))
                else:
                    dt = dt.replace(hour=np.random.randint(20, 23))
        order_times_list.append(dt)
    order_times = pd.DatetimeIndex(order_times_list)
    
    # 生成数据
    data = {
        '订单号': [f'ORD{2024}{i:08d}' for i in range(n_records)],
        '用户ID': [f'USER{np.random.randint(1, 2000):06d}' for _ in range(n_records)],
        '商品类别': np.random.choice(categories, n_records, p=[0.20, 0.15, 0.12, 0.10, 0.10, 
                                                              0.08, 0.08, 0.07, 0.06, 0.04]),
        '下单时间': order_times,
        '支付金额': np.random.lognormal(4, 1, n_records),  # 对数正态分布模拟金额
        '销量': np.random.choice([1, 1, 1, 2, 2, 3, 5], n_records, p=[0.5, 0.2, 0.1, 0.08, 0.06, 0.04, 0.02]),
        '省份': np.random.choice(provinces, n_records, p=[0.15, 0.12, 0.11, 0.10, 0.09, 0.08, 0.07, 0.06, 
                                                          0.05, 0.05, 0.04, 0.03, 0.02, 0.02, 0.01]),
        '支付方式': np.random.choice(payment_methods, n_records, p=[0.45, 0.40, 0.15])
    }
    
    df = pd.DataFrame(data)
    
    # 添加一些缺失值和异常值（用于测试清洗功能）
    # 随机设置1%的支付金额为缺失
    missing_indices = np.random.choice(df.index, size=int(n_records * 0.01), replace=False)
    df.loc[missing_indices[:len(missing_indices)//2], '支付金额'] = np.nan
    
    # 随机设置一些省份为缺失
    df.loc[missing_indices[len(missing_indices)//2:], '省份'] = np.nan
    
    # 添加一些重复订单
    duplicate_rows = df.head(10).copy()
    df = pd.concat([df, duplicate_rows], ignore_index=True)
    
    # 添加一些异常值
    outlier_indices = np.random.choice(df.index, size=5, replace=False)
    df.loc[outlier_indices, '支付金额'] = df['支付金额'].max() * 10
    
    # 确保目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 保存数据
    df.to_excel(output_path, index=False)
    print(f"示例数据已创建: {output_path}")
    print(f"数据行数: {len(df)}")
    
    return output_path


def run_analysis(input_file, output_dir='output'):
    """运行完整的数据分析流程"""
    
    print("=" * 60)
    print("  电商销售数据分析可视化系统")
    print("=" * 60)
    print()
    
    # 步骤1: 加载数据
    print("【步骤1】加载数据...")
    loader = DataLoader()
    try:
        raw_data = loader.load(input_file)
        print(f"数据加载成功，共 {len(raw_data)} 行")
    except Exception as e:
        print(f"数据加载失败: {e}")
        return False
    
    # 步骤2: 数据清洗
    print("\n【步骤2】数据清洗...")
    cleaner = DataCleaner(raw_data)
    try:
        clean_data = cleaner.clean()
        cleaning_report = cleaner.get_cleaning_report()
        print(f"数据清洗完成，清洗后共 {len(clean_data)} 行")
    except Exception as e:
        print(f"数据清洗失败: {e}")
        return False
    
    # 步骤3: 数据分析
    print("\n【步骤3】数据分析...")
    
    # 时间维度分析
    print("  - 时间维度分析...")
    time_analyzer = TimeAnalyzer(clean_data)
    time_summary = time_analyzer.get_summary()
    
    # 商品维度分析
    print("  - 商品维度分析...")
    product_analyzer = ProductAnalyzer(clean_data)
    product_summary = product_analyzer.get_summary()
    
    # 用户维度分析
    print("  - 用户维度分析...")
    user_analyzer = UserAnalyzer(clean_data)
    user_summary = user_analyzer.get_summary()
    
    # 交易维度分析
    print("  - 交易维度分析...")
    transaction_analyzer = TransactionAnalyzer(clean_data)
    transaction_summary = transaction_analyzer.get_summary()
    
    # 汇总数据
    data_summary = {
        '总销售额': clean_data['支付金额'].sum(),
        '总订单数': len(clean_data),
        '总用户数': clean_data['用户ID'].nunique(),
        '商品类别数': clean_data['商品类别'].nunique(),
        '平均客单价': clean_data['支付金额'].sum() / clean_data['用户ID'].nunique(),
        '平均订单金额': clean_data['支付金额'].mean(),
        '总销量': clean_data['销量'].sum()
    }
    
    print("  数据分析完成")
    
    # 步骤4: 生成可视化图表
    print("\n【步骤4】生成可视化图表...")
    visualizer = Visualizer(output_dir=os.path.join(output_dir, 'charts'))
    
    # 时间维度图表
    print("  - 生成时间维度图表...")
    visualizer.plot_daily_trend(time_analyzer.daily_trend())
    visualizer.plot_monthly_trend(time_analyzer.monthly_trend())
    visualizer.plot_peak_hours(time_analyzer.peak_hours())
    visualizer.plot_weekday_analysis(time_analyzer.weekday_analysis())
    
    # 商品维度图表
    print("  - 生成商品维度图表...")
    visualizer.plot_category_sales(product_analyzer.category_sales_amount(), 
                                   '商品类别销售额排行', 'category_sales_amount.png')
    visualizer.plot_category_sales(product_analyzer.category_sales_volume(), 
                                   '商品类别销量排行', 'category_sales_volume.png')
    visualizer.plot_category_pie(product_analyzer.category_proportion())
    
    # 用户维度图表
    print("  - 生成用户维度图表...")
    visualizer.plot_province_map(user_analyzer.province_distribution())
    visualizer.plot_user_value_distribution(user_analyzer.user_value_distribution())
    
    # 交易维度图表
    print("  - 生成交易维度图表...")
    visualizer.plot_payment_pie(transaction_analyzer.payment_method_distribution())
    visualizer.plot_order_value_distribution(transaction_analyzer.order_value_distribution())
    visualizer.plot_repurchase_analysis(transaction_analyzer.repurchase_analysis())
    
    # KPI仪表板
    print("  - 生成KPI仪表板...")
    kpi_data = {**data_summary, **transaction_summary}
    visualizer.plot_kpi_dashboard(kpi_data)
    
    print("  图表生成完成")
    
    # 步骤5: 生成报告
    print("\n【步骤5】生成分析报告...")
    report_generator = ReportGenerator(output_dir=output_dir)
    
    # 生成完整报告
    report = report_generator.generate_report(
        data_summary, time_summary, product_summary,
        user_summary, transaction_summary, cleaning_report
    )
    report_path = report_generator.save_report(report, 'sales_analysis_report.txt')
    
    # 生成执行摘要
    summary = report_generator.generate_executive_summary(
        data_summary, time_summary, product_summary,
        user_summary, transaction_summary
    )
    summary_path = report_generator.save_report(summary, 'executive_summary.txt')
    
    print("  报告生成完成")
    
    # 步骤6: 输出结果汇总
    print("\n" + "=" * 60)
    print("  分析完成！")
    print("=" * 60)
    print(f"\n输出目录: {os.path.abspath(output_dir)}")
    print(f"\n生成的文件:")
    print(f"  - 详细报告: {report_path}")
    print(f"  - 执行摘要: {summary_path}")
    print(f"  - 图表目录: {os.path.join(output_dir, 'charts')}")
    print(f"\n核心指标:")
    print(f"  - 总销售额: ¥{data_summary['总销售额']:,.2f}")
    print(f"  - 总订单数: {data_summary['总订单数']:,}")
    print(f"  - 总用户数: {data_summary['总用户数']:,}")
    print(f"  - 平均客单价: ¥{data_summary['平均客单价']:,.2f}")
    print(f"  - 复购率: {transaction_summary['复购率']:.1f}%")
    print()
    
    return True


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='电商销售数据分析可视化系统')
    parser.add_argument('--input', '-i', type=str, help='输入数据文件路径（Excel或CSV）')
    parser.add_argument('--output', '-o', type=str, default='output', help='输出目录')
    parser.add_argument('--sample', '-s', action='store_true', help='创建示例数据并分析')
    
    args = parser.parse_args()
    
    # 如果指定了创建示例数据
    if args.sample:
        sample_file = create_sample_data()
        return run_analysis(sample_file, args.output)
    
    # 检查输入文件
    if not args.input:
        print("错误: 请指定输入文件路径，或使用 --sample 创建示例数据")
        print("\n使用示例:")
        print("  python main.py --input data/sales.xlsx")
        print("  python main.py --input data/sales.csv")
        print("  python main.py --sample")
        return False
    
    if not os.path.exists(args.input):
        print(f"错误: 文件不存在: {args.input}")
        return False
    
    # 运行分析
    return run_analysis(args.input, args.output)


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
