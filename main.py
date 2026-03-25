#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
电商销售数据分析可视化项目主入口
"""
import os
import sys
from sales_analyzer import SalesAnalyzer

def main():
    print("="*60)
    print("            电商销售数据分析可视化工具")
    print("="*60)
    
    # 检查命令行参数
    if len(sys.argv) < 2:
        print("\n使用方法: python main.py <数据文件路径>")
        print("\n支持的文件格式: .xlsx, .xls, .csv")
        print("\n数据文件需包含以下字段:")
        print("  订单号、用户ID、商品类别、下单时间、支付金额、销量、省份、支付方式")
        print("\n示例: python main.py sample_data/sales_data.xlsx")
        return
    
    file_path = sys.argv[1]
    
    if not os.path.exists(file_path):
        print(f"错误: 文件不存在 - {file_path}")
        return
    
    try:
        # 初始化分析器
        analyzer = SalesAnalyzer()
        
        # 1. 加载数据
        print("\n[1/6] 加载数据...")
        if not analyzer.load_data(file_path):
            print("数据加载失败!")
            return
        
        # 2. 数据清洗
        print("\n[2/6] 数据清洗...")
        analyzer.clean_data()
        
        # 3. 时间维度分析
        print("\n[3/6] 时间维度分析...")
        time_results = analyzer.analyze_by_time()
        
        # 4. 商品维度分析
        print("\n[4/6] 商品维度分析...")
        product_results = analyzer.analyze_by_product()
        
        # 5. 用户维度分析
        print("\n[5/6] 用户维度分析...")
        user_results = analyzer.analyze_by_user()
        
        # 6. 交易维度分析
        print("\n[6/6] 交易维度分析...")
        trans_results = analyzer.analyze_by_transaction()
        
        # 生成可视化图表
        print("\n生成可视化图表...")
        analyzer.create_charts(time_results, product_results, user_results, trans_results)
        
        # 生成分析报告
        print("\n生成分析报告...")
        analyzer.generate_report(time_results, product_results, user_results, trans_results)
        
        print("\n" + "="*60)
        print("分析完成! 结果已保存到 output 目录")
        print("="*60)
        
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()