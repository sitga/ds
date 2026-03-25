"""
报告生成模块 - 输出文字版销售分析总结 + 核心指标 + 运营建议
"""
import os
from datetime import datetime


class ReportGenerator:
    """销售分析报告生成器"""

    def __init__(self, output_dir='output'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.report_lines = []

    def add_section(self, title, level=1):
        """添加章节标题"""
        if level == 1:
            self.report_lines.append(f"\n{'=' * 60}")
            self.report_lines.append(f"  {title}")
            self.report_lines.append(f"{'=' * 60}\n")
        elif level == 2:
            self.report_lines.append(f"\n{'-' * 50}")
            self.report_lines.append(f"  {title}")
            self.report_lines.append(f"{'-' * 50}\n")
        else:
            self.report_lines.append(f"\n【{title}】")

    def add_line(self, content=""):
        """添加一行内容"""
        self.report_lines.append(content)

    def add_key_value(self, key, value):
        """添加键值对"""
        self.report_lines.append(f"  {key}: {value}")

    def generate_report(self, data_summary, time_summary, product_summary, 
                       user_summary, transaction_summary, cleaning_report):
        """生成完整报告"""
        self.report_lines = []
        
        # 报告标题
        self.add_section("电商销售数据分析报告", 1)
        self.add_line(f"报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.add_line()
        
        # 数据概览
        self.add_section("一、数据概览", 1)
        self.add_section("1.1 数据清洗情况", 2)
        for log in cleaning_report.get('清洗日志', []):
            self.add_line(f"  • {log}")
        
        self.add_section("1.2 核心指标总览", 2)
        self.add_key_value("总销售额", f"¥{data_summary.get('总销售额', 0):,.2f}")
        self.add_key_value("总订单数", f"{data_summary.get('总订单数', 0):,}")
        self.add_key_value("总用户数", f"{data_summary.get('总用户数', 0):,}")
        self.add_key_value("商品类别数", f"{data_summary.get('商品类别数', 0)}")
        self.add_key_value("平均客单价", f"¥{data_summary.get('平均客单价', 0):,.2f}")
        self.add_key_value("平均订单金额", f"¥{data_summary.get('平均订单金额', 0):,.2f}")
        self.add_key_value("总销量", f"{data_summary.get('总销量', 0):,}")
        
        # 时间维度分析
        self.add_section("二、时间维度分析", 1)
        self.add_section("2.1 分析期间", 2)
        self.add_line(f"  {time_summary.get('分析期间', 'N/A')}")
        
        self.add_section("2.2 关键发现", 2)
        self.add_key_value("分析天数", f"{time_summary.get('总天数', 0)}天")
        self.add_key_value("分析月数", f"{time_summary.get('总月份数', 0)}个月")
        self.add_key_value("日均销售额", f"¥{time_summary.get('日均销售额', 0):,.2f}")
        self.add_key_value("日均订单数", f"{time_summary.get('日均订单数', 0):.0f}单")
        self.add_key_value("销售高峰时段", time_summary.get('销售高峰时段', 'N/A'))
        self.add_key_value("最佳销售日", time_summary.get('最佳销售日', 'N/A'))
        self.add_key_value("最差销售日", time_summary.get('最差销售日', 'N/A'))
        
        # 商品维度分析
        self.add_section("三、商品维度分析", 1)
        self.add_section("3.1 商品类别概况", 2)
        self.add_key_value("商品类别总数", f"{product_summary.get('商品类别总数', 0)}")
        self.add_key_value("最热销类别", product_summary.get('最热销类别', 'N/A'))
        self.add_key_value("销售额最高类别", product_summary.get('销售额最高类别', 'N/A'))
        
        self.add_section("3.2 销售集中度", 2)
        self.add_key_value("TOP3类别销售额占比", f"{product_summary.get('TOP3类别销售额占比', 0):.1f}%")
        self.add_key_value("TOP5类别销售额占比", f"{product_summary.get('TOP5类别销售额占比', 0):.1f}%")
        
        # 用户维度分析
        self.add_section("四、用户维度分析", 1)
        self.add_section("4.1 用户概况", 2)
        self.add_key_value("总用户数", f"{user_summary.get('总用户数', 0):,}")
        self.add_key_value("整体客单价", f"¥{user_summary.get('整体客单价', 0):,.2f}")
        self.add_key_value("平均订单金额", f"¥{user_summary.get('平均订单金额', 0):,.2f}")
        
        self.add_section("4.2 用户分层", 2)
        self.add_key_value("新用户数", f"{user_summary.get('新用户数', 0):,}")
        self.add_key_value("回头客数", f"{user_summary.get('回头客数', 0):,}")
        self.add_key_value("回头客占比", f"{user_summary.get('回头客占比', 0):.1f}%")
        self.add_key_value("消费最高省份", user_summary.get('消费最高省份', 'N/A'))
        self.add_key_value("客单价最高省份", user_summary.get('客单价最高省份', 'N/A'))
        
        # 交易维度分析
        self.add_section("五、交易维度分析", 1)
        self.add_section("5.1 交易概况", 2)
        self.add_key_value("支付方式数量", f"{transaction_summary.get('支付方式数量', 0)}")
        self.add_key_value("最常用支付方式", transaction_summary.get('最常用支付方式', 'N/A'))
        self.add_key_value("主力消费区间", transaction_summary.get('主力消费区间', 'N/A'))
        
        self.add_section("5.2 复购情况", 2)
        self.add_key_value("复购率", f"{transaction_summary.get('复购率', 0):.1f}%")
        self.add_key_value("复购用户数", f"{transaction_summary.get('复购用户数', 0):,}")
        
        # 运营建议
        self.add_section("六、运营建议", 1)
        self._generate_suggestions(data_summary, time_summary, product_summary, 
                                   user_summary, transaction_summary)
        
        # 页脚
        self.add_line()
        self.add_line("=" * 60)
        self.add_line("报告生成完毕")
        self.add_line("=" * 60)
        
        return "\n".join(self.report_lines)

    def _generate_suggestions(self, data_summary, time_summary, product_summary, 
                              user_summary, transaction_summary):
        """生成运营建议"""
        suggestions = []
        
        # 基于时间维度的建议
        peak_hour = time_summary.get('销售高峰时段', '')
        if peak_hour:
            suggestions.append(f"• 时间运营: 销售高峰时段为{peak_hour}，建议在该时段加大营销投放和客服支持。")
        
        best_day = time_summary.get('最佳销售日', '')
        worst_day = time_summary.get('最差销售日', '')
        if best_day and worst_day:
            suggestions.append(f"• 星期运营: {best_day}销售最佳，{worst_day}销售较弱，可在弱销售日推出促销活动。")
        
        # 基于商品维度的建议
        top_category = product_summary.get('最热销类别', '')
        if top_category:
            suggestions.append(f"• 商品策略: {top_category}是最热销类别，建议增加库存和SKU丰富度。")
        
        top3_ratio = product_summary.get('TOP3类别销售额占比', 0)
        if top3_ratio > 70:
            suggestions.append(f"• 品类优化: TOP3类别占比高达{top3_ratio:.1f}%，销售过于集中，建议拓展其他品类。")
        elif top3_ratio < 40:
            suggestions.append(f"• 品类优化: TOP3类别占比仅{top3_ratio:.1f}%，品类分散，建议聚焦核心品类打造爆款。")
        
        # 基于用户维度的建议
        repurchase_rate = user_summary.get('回头客占比', 0)
        if repurchase_rate < 20:
            suggestions.append(f"• 用户留存: 回头客占比仅{repurchase_rate:.1f}%，建议加强用户留存策略，如会员体系、积分奖励等。")
        elif repurchase_rate > 50:
            suggestions.append(f"• 用户运营: 回头客占比达{repurchase_rate:.1f}%，用户粘性良好，可推出老客专属活动。")
        
        # 基于交易维度的建议
        main_payment = transaction_summary.get('最常用支付方式', '')
        if main_payment:
            suggestions.append(f"• 支付优化: {main_payment}是主流支付方式，确保支付流程顺畅，同时引导用户使用其他支付方式。")
        
        main_price_range = transaction_summary.get('主力消费区间', '')
        if main_price_range:
            suggestions.append(f"• 价格策略: 主力消费区间为{main_price_range}，可在此区间推出更多引流款和利润款组合。")
        
        # 通用建议
        suggestions.append("• 数据监控: 建议建立日常数据监控机制，重点关注转化率、客单价、复购率等核心指标。")
        suggestions.append("• 竞品分析: 定期进行竞品分析，了解市场动态，及时调整商品结构和定价策略。")
        
        for suggestion in suggestions:
            self.add_line(suggestion)
            self.add_line()

    def save_report(self, report_content, filename='sales_analysis_report.txt'):
        """保存报告到文件"""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"报告已保存: {filepath}")
        return filepath

    def generate_executive_summary(self, data_summary, time_summary, product_summary, 
                                   user_summary, transaction_summary):
        """生成执行摘要（精简版）"""
        lines = []
        lines.append("=" * 60)
        lines.append("           电商销售数据执行摘要")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"【报告日期】{datetime.now().strftime('%Y-%m-%d')}")
        lines.append("")
        lines.append("【核心指标】")
        lines.append(f"  • 总销售额: ¥{data_summary.get('总销售额', 0):,.2f}")
        lines.append(f"  • 总订单数: {data_summary.get('总订单数', 0):,}")
        lines.append(f"  • 总用户数: {data_summary.get('总用户数', 0):,}")
        lines.append(f"  • 平均客单价: ¥{data_summary.get('平均客单价', 0):,.2f}")
        lines.append(f"  • 复购率: {transaction_summary.get('复购率', 0):.1f}%")
        lines.append("")
        lines.append("【关键发现】")
        lines.append(f"  • 销售高峰: {time_summary.get('销售高峰时段', 'N/A')}")
        lines.append(f"  • 热销类别: {product_summary.get('最热销类别', 'N/A')}")
        lines.append(f"  • 主力消费区间: {transaction_summary.get('主力消费区间', 'N/A')}")
        lines.append(f"  • 消费最高省份: {user_summary.get('消费最高省份', 'N/A')}")
        lines.append("")
        lines.append("=" * 60)
        
        return "\n".join(lines)
