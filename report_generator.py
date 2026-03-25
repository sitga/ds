import os
from datetime import datetime

class ReportGenerator:
    def __init__(self, output_dir='reports'):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def generate_report(self, df, time_summary, product_summary, 
                       user_summary, transaction_summary,
                       time_analyzer, product_analyzer, 
                       user_analyzer, transaction_analyzer):
        report_lines = []
        
        report_lines.append('=' * 70)
        report_lines.append('电商销售数据分析报告')
        report_lines.append('=' * 70)
        report_lines.append(f'报告生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('一、数据概览')
        report_lines.append('=' * 70)
        report_lines.append(f'数据时间范围: {time_summary["时间范围"]}')
        report_lines.append(f'总订单数: {len(df):,}')
        report_lines.append(f'总销售额: ¥{df["支付金额"].sum():,.2f}')
        report_lines.append(f'总销量: {df["销量"].sum():,}')
        report_lines.append(f'独立用户数: {df["用户ID"].nunique():,}')
        report_lines.append(f'覆盖省份: {df["省份"].nunique()}个')
        report_lines.append(f'商品类别: {df["商品类别"].nunique()}种')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('二、核心指标')
        report_lines.append('=' * 70)
        report_lines.append('')
        report_lines.append('【销售指标】')
        report_lines.append(f'  日均订单数: {time_summary["日均订单数"]:.1f}')
        report_lines.append(f'  日均销售额: ¥{time_summary["日均销售额"]:,.2f}')
        report_lines.append(f'  整体客单价: ¥{user_summary["整体客单价"]:,.2f}')
        report_lines.append(f'  平均每单金额: ¥{user_summary["平均每单金额"]:,.2f}')
        report_lines.append('')
        report_lines.append('【用户指标】')
        report_lines.append(f'  复购率: {user_summary["复购率"]:.2f}%')
        report_lines.append(f'  平均购买次数: {user_summary["平均购买次数"]:.1f}次')
        report_lines.append(f'  人均订单数: {transaction_summary["人均订单数"]:.2f}')
        report_lines.append('')
        report_lines.append('【商品指标】')
        report_lines.append(f'  销售额最高类别: {product_summary["销售额最高类别"]}')
        report_lines.append(f'  销量最高类别: {product_summary["销量最高类别"]}')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('三、时间维度分析')
        report_lines.append('=' * 70)
        report_lines.append('')
        report_lines.append('【销售趋势】')
        report_lines.append(f'  分析天数: {time_summary["总天数"]}天')
        report_lines.append(f'  最高单日订单数: {time_summary["最高单日订单数"]}单')
        report_lines.append(f'  最高单日销售额: ¥{time_summary["最高单日销售额"]:,.2f}')
        report_lines.append('')
        report_lines.append('【高峰时段】')
        report_lines.append(f'  订单高峰时段: {time_summary["订单高峰时段"]}')
        report_lines.append(f'  销售高峰时段: {time_summary["销售高峰时段"]}')
        report_lines.append(f'  周末订单占比: {time_summary["周末订单占比"]:.2f}%')
        report_lines.append('')
        
        peak = time_analyzer.analyze_peak_hours()
        report_lines.append('【时段订单分布】')
        for _, row in peak['period_stats'].iterrows():
            report_lines.append(f'  {row["时段"]}: {row["订单数"]}单, ¥{row["销售额"]:,.2f}')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('四、商品维度分析')
        report_lines.append('=' * 70)
        report_lines.append('')
        
        category_stats = product_analyzer.analyze_category_sales()
        report_lines.append('【商品类别销售排行】')
        for i, row in category_stats.iterrows():
            report_lines.append(f'  {i+1}. {row["商品类别"]}: 销售额¥{row["销售额"]:,.2f} ({row["销售额占比"]}%), 销量{row["销量"]}件')
        report_lines.append('')
        
        hot = product_analyzer.identify_hot_products()
        report_lines.append('【热销商品】')
        for item in hot['热销商品(按销售额)']:
            report_lines.append(f'  - {item["商品类别"]}: ¥{item["销售额"]:,.2f} ({item["销售额占比"]}%)')
        report_lines.append('')
        
        slow = product_analyzer.identify_slow_products()
        report_lines.append('【滞销商品】')
        if slow['滞销商品(按销售额)']:
            for item in slow['滞销商品(按销售额)']:
                report_lines.append(f'  - {item["商品类别"]}: ¥{item["销售额"]:,.2f} ({item["销售额占比"]}%)')
        else:
            report_lines.append('  暂无明显滞销商品')
        report_lines.append('')
        
        performance = product_analyzer.get_category_performance()
        report_lines.append('【商品表现分类】')
        for perf_type in ['明星产品', '高价值产品', '走量产品', '普通产品', '待优化产品']:
            perf_products = performance[performance['表现类型'] == perf_type]
            if len(perf_products) > 0:
                products_str = ', '.join(perf_products['商品类别'].tolist())
                report_lines.append(f'  {perf_type}: {products_str}')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('五、用户维度分析')
        report_lines.append('=' * 70)
        report_lines.append('')
        
        province_stats = user_analyzer.analyze_province_distribution()
        report_lines.append('【省份销售TOP10】')
        for i, row in province_stats.head(10).iterrows():
            report_lines.append(f'  {i+1}. {row["省份"]}: ¥{row["销售额"]:,.2f} ({row["销售额占比"]}%), 用户{row["用户数"]}人')
        report_lines.append('')
        
        segments = user_analyzer.analyze_user_segments()
        report_lines.append('【用户价值分层】')
        for _, row in segments['分层统计'].iterrows():
            report_lines.append(f'  {row["用户分层"]}: {row["用户数"]}人 ({row["用户占比"]}%), 平均消费¥{row["平均消费"]:,.2f}')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('六、交易维度分析')
        report_lines.append('=' * 70)
        report_lines.append('')
        
        payment = transaction_analyzer.analyze_payment_methods()
        report_lines.append('【支付方式统计】')
        for _, row in payment.iterrows():
            report_lines.append(f'  {row["支付方式"]}: {row["订单数"]}单 ({row["订单占比"]}%), 平均¥{row["平均订单金额"]:,.2f}')
        report_lines.append('')
        
        conversion = transaction_analyzer.calculate_conversion_rate()
        report_lines.append('【转化分析】')
        report_lines.append(f'  首购用户: {conversion["首购用户数"]}人 ({conversion["首购用户占比"]}%)')
        report_lines.append(f'  复购用户: {conversion["复购用户数"]}人 ({conversion["复购用户占比"]}%)')
        report_lines.append('')
        
        repurchase = transaction_analyzer.calculate_repurchase_rate()
        report_lines.append('【复购分析】')
        report_lines.append(f'  整体复购率: {repurchase["整体复购率"]:.2f}%')
        report_lines.append(f'  平均购买周期: {repurchase["平均购买周期(天)"]}天')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('七、运营建议')
        report_lines.append('=' * 70)
        report_lines.append('')
        
        suggestions = self._generate_suggestions(
            time_summary, product_summary, user_summary, transaction_summary,
            product_analyzer, user_analyzer
        )
        
        for i, suggestion in enumerate(suggestions, 1):
            report_lines.append(f'{i}. {suggestion}')
        report_lines.append('')
        
        report_lines.append('=' * 70)
        report_lines.append('报告结束')
        report_lines.append('=' * 70)
        
        report_text = '\n'.join(report_lines)
        
        return report_text
    
    def _generate_suggestions(self, time_summary, product_summary, 
                             user_summary, transaction_summary,
                             product_analyzer, user_analyzer):
        suggestions = []
        
        peak_hour = time_summary['订单高峰时段']
        suggestions.append(f'时段营销建议: 订单高峰在{peak_hour}，建议在该时段加强促销活动推送和客服支持。')
        
        hot = product_analyzer.identify_hot_products()
        if hot['热销商品(按销售额)']:
            top_product = hot['热销商品(按销售额)'][0]['商品类别']
            suggestions.append(f'商品策略建议: {top_product}是销售冠军，建议增加库存备货，可考虑开发相关衍生产品。')
        
        slow = product_analyzer.identify_slow_products()
        if slow['滞销商品(按销售额)']:
            slow_product = slow['滞销商品(按销售额)'][0]['商品类别']
            suggestions.append(f'滞销处理建议: {slow_product}销售表现欠佳，建议通过捆绑销售、限时折扣等方式促进销售。')
        
        repurchase_rate = transaction_summary['整体复购率']
        if repurchase_rate < 30:
            suggestions.append('用户留存建议: 复购率较低，建议建立会员积分体系，发放优惠券刺激二次购买。')
        elif repurchase_rate > 50:
            suggestions.append('用户留存建议: 复购率良好，建议推出VIP会员专属权益，进一步提升用户忠诚度。')
        
        province_stats = user_analyzer.analyze_province_distribution()
        top_province = province_stats.iloc[0]['省份']
        suggestions.append(f'地域拓展建议: {top_province}是主力市场，建议深耕该区域；同时关注潜力市场拓展。')
        
        segments = user_analyzer.analyze_user_segments()
        high_value = segments['分层统计'][segments['分层统计']['用户分层'] == '高价值用户']
        if len(high_value) > 0:
            high_value_count = high_value['用户数'].values[0]
            suggestions.append(f'高价值用户建议: 有{high_value_count}位高价值用户，建议提供专属服务和定制化推荐。')
        
        payment = transaction_summary['主流支付方式']
        suggestions.append(f'支付优化建议: {payment}是主流支付方式，建议优化该支付渠道体验，同时关注其他支付方式的推广。')
        
        return suggestions
    
    def save_report(self, report_text, filename='sales_analysis_report.txt'):
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_text)
        print(f'分析报告已保存: {filepath}')
        return filepath
    
    def print_report(self, report_text):
        print('\n' + report_text)
