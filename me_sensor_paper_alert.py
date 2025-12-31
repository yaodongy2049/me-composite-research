#!/usr/bin/env python3
"""
磁电复合材料传感器论文预警系统
Magnetoelectric Composite Sensor Paper Alert System

功能：
1. 从arXiv检索相关预印本
2. 从Crossref检索特定期刊的最新论文
3. 生成HTML报告和Markdown报告
4. 支持邮件通知（可选）

作者：Manus AI
日期：2025-12-30
"""

import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import html


class PaperAlertSystem:
    """论文预警系统主类"""
    
    def __init__(self, days_back: int = 7):
        """
        初始化预警系统
        
        Args:
            days_back: 检索过去多少天的论文，默认7天
        """
        self.days_back = days_back
        self.papers = []
        
        # arXiv API配置
        self.arxiv_base_url = "http://export.arxiv.org/api/query"
        
        # Crossref API配置
        self.crossref_base_url = "https://api.crossref.org"
        self.mailto = "your-email@example.com"  # 使用礼貌池，提高性能
        
        # 目标期刊ISSN列表
        self.target_journals = {
            "0924-4247": "Sensors and Actuators A: Physical",
            "0925-4005": "Sensors and Actuators B: Chemical",
            "0964-1726": "Smart Materials and Structures",
            "1530-437X": "IEEE Sensors Journal",
            "0018-9464": "IEEE Transactions on Magnetics"
        }
        
        # 关键词列表
        self.keywords = [
            "magnetoelectric sensor",
            "magnetoelectric composite",
            "multiferroic sensor",
            "magnetostrictive piezoelectric",
            "ME composite magnetic field"
        ]
    
    def search_arxiv(self, max_results: int = 50) -> List[Dict]:
        """
        从arXiv检索论文
        
        Args:
            max_results: 每个关键词最大检索结果数
            
        Returns:
            论文列表
        """
        papers = []
        cutoff_date = datetime.now() - timedelta(days=self.days_back)
        
        print(f"\n{'='*60}")
        print("正在从arXiv检索论文...")
        print(f"{'='*60}")
        
        for keyword in self.keywords:
            print(f"\n检索关键词: {keyword}")
            
            # 构造搜索查询
            search_query = f'all:{keyword.replace(" ", "+")}'
            
            params = {
                'search_query': search_query,
                'start': 0,
                'max_results': max_results,
                'sortBy': 'submittedDate',
                'sortOrder': 'descending'
            }
            
            url = f"{self.arxiv_base_url}?{urllib.parse.urlencode(params)}"
            
            try:
                with urllib.request.urlopen(url) as response:
                    xml_data = response.read().decode('utf-8')
                
                # 解析XML
                root = ET.fromstring(xml_data)
                ns = {'atom': 'http://www.w3.org/2005/Atom'}
                
                entries = root.findall('atom:entry', ns)
                print(f"找到 {len(entries)} 篇论文")
                
                for entry in entries:
                    # 提取发表日期
                    published_str = entry.find('atom:published', ns).text
                    published_date = datetime.strptime(published_str, '%Y-%m-%dT%H:%M:%SZ')
                    
                    # 只保留最近的论文
                    if published_date < cutoff_date:
                        continue
                    
                    # 提取论文信息
                    title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
                    summary = entry.find('atom:summary', ns).text.strip().replace('\n', ' ')
                    
                    # 提取作者
                    authors = []
                    for author in entry.findall('atom:author', ns):
                        name = author.find('atom:name', ns).text
                        authors.append(name)
                    
                    # 提取链接
                    link = entry.find('atom:id', ns).text
                    
                    # 提取分类
                    categories = []
                    for category in entry.findall('atom:category', ns):
                        categories.append(category.get('term'))
                    
                    paper = {
                        'title': title,
                        'authors': authors,
                        'summary': summary,
                        'link': link,
                        'published': published_date.strftime('%Y-%m-%d'),
                        'source': 'arXiv',
                        'journal': 'arXiv',
                        'categories': categories,
                        'keyword': keyword
                    }
                    
                    # 避免重复
                    if not any(p['link'] == paper['link'] for p in papers):
                        papers.append(paper)
                
                # 避免请求过快
                time.sleep(3)
                
            except Exception as e:
                print(f"检索出错: {e}")
                continue
        
        print(f"\narXiv共检索到 {len(papers)} 篇相关论文")
        return papers
    
    def search_crossref(self, max_results: int = 20) -> List[Dict]:
        """
        从Crossref检索特定期刊的最新论文
        
        Args:
            max_results: 每个期刊最大检索结果数
            
        Returns:
            论文列表
        """
        papers = []
        cutoff_date = datetime.now() - timedelta(days=self.days_back)
        
        print(f"\n{'='*60}")
        print("正在从Crossref检索期刊论文...")
        print(f"{'='*60}")
        
        for issn, journal_name in self.target_journals.items():
            print(f"\n检索期刊: {journal_name} (ISSN: {issn})")
            
            # 构造API URL
            url = f"{self.crossref_base_url}/journals/{issn}/works"
            params = {
                'rows': max_results,
                'sort': 'published',
                'order': 'desc',
                'mailto': self.mailto
            }
            
            full_url = f"{url}?{urllib.parse.urlencode(params)}"
            
            try:
                req = urllib.request.Request(full_url)
                req.add_header('User-Agent', 'PaperAlertBot/1.0 (mailto:' + self.mailto + ')')
                
                with urllib.request.urlopen(req) as response:
                    data = json.loads(response.read().decode('utf-8'))
                
                items = data.get('message', {}).get('items', [])
                print(f"找到 {len(items)} 篇论文")
                
                for item in items:
                    # 改进的关键词匹配逻辑
                    title = item.get('title', [''])[0]
                    abstract = item.get('abstract', '')
                    
                    # 检查标题和摘要中的关键词
                    text_to_check = (title + ' ' + abstract).lower()
                    
                    # 核心关键词组合（至少匹配一个）
                    core_keywords = [
                        'magnetoelectric',
                        'multiferroic',
                        'magnetostrictive',
                        'me composite'
                    ]
                    
                    # 应用关键词（增强相关性）
                    application_keywords = [
                        'sensor',
                        'magnetic field',
                        'detection',
                        'sensing'
                    ]
                    
                    # 检查是否包含核心关键词
                    has_core = any(kw in text_to_check for kw in core_keywords)
                    
                    if not has_core:
                        continue
                    
                    # 记录匹配的关键词
                    matched_keywords = [kw for kw in core_keywords if kw in text_to_check]
                    if any(kw in text_to_check for kw in application_keywords):
                        matched_keywords.extend([kw for kw in application_keywords if kw in text_to_check])e
                    
                    # 提取发表日期
                    published_date = None
                    if 'published' in item:
                        date_parts = item['published'].get('date-parts', [[]])[0]
                        if len(date_parts) >= 3:
                            published_date = datetime(date_parts[0], date_parts[1], date_parts[2])
                        elif len(date_parts) >= 2:
                            published_date = datetime(date_parts[0], date_parts[1], 1)
                        elif len(date_parts) >= 1:
                            published_date = datetime(date_parts[0], 1, 1)
                    
                    # 检查日期
                    if published_date and published_date < cutoff_date:
                        continue
                    
                    # 提取作者
                    authors = []
                    for author in item.get('author', []):
                        given = author.get('given', '')
                        family = author.get('family', '')
                        authors.append(f"{given} {family}".strip())
                    
                    # 构造DOI链接
                    doi = item.get('DOI', '')
                    link = f"https://doi.org/{doi}" if doi else ''
                    
                    paper = {
                        'title': title,
                        'authors': authors[:5],  # 限制作者数量
                        'summary': abstract[:300] if abstract else '无摘要',
                        'link': link,
                        'published': published_date.strftime('%Y-%m-%d') if published_date else 'Unknown',
                        'source': 'Crossref',
                        'journal': journal_name,
                        'doi': doi,
                        'keyword': ', '.join(matched_keywords)
                    }
                    
                    papers.append(paper)
                
                # 避免请求过快
                time.sleep(2)
                
            except Exception as e:
                print(f"检索出错: {e}")
                continue
        
        print(f"\nCrossref共检索到 {len(papers)} 篇相关论文")
        return papers
    
    def generate_report(self, papers: List[Dict], output_format: str = 'both') -> None:
        """
        生成报告
        
        Args:
            papers: 论文列表
            output_format: 输出格式 ('html', 'markdown', 'both')
        """
        if not papers:
            print("\n未找到符合条件的论文")
            return
        
        # 按日期排序
        papers.sort(key=lambda x: x['published'], reverse=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if output_format in ['markdown', 'both']:
            self._generate_markdown_report(papers, timestamp)
        
        if output_format in ['html', 'both']:
            self._generate_html_report(papers, timestamp)
    
    def _generate_markdown_report(self, papers: List[Dict], timestamp: str) -> None:
        """生成Markdown格式报告"""
        filename = f"paper_alert_{timestamp}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("# 磁电复合材料传感器领域论文预警报告\n\n")
            f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**检索时间范围**: 过去 {self.days_back} 天\n\n")
            f.write(f"**论文总数**: {len(papers)}\n\n")
            f.write("---\n\n")
            
            # 按来源分组
            arxiv_papers = [p for p in papers if p['source'] == 'arXiv']
            crossref_papers = [p for p in papers if p['source'] == 'Crossref']
            
            if arxiv_papers:
                f.write(f"## arXiv预印本 ({len(arxiv_papers)}篇)\n\n")
                for i, paper in enumerate(arxiv_papers, 1):
                    f.write(f"### {i}. {paper['title']}\n\n")
                    f.write(f"**作者**: {', '.join(paper['authors'][:5])}\n\n")
                    f.write(f"**发表日期**: {paper['published']}\n\n")
                    f.write(f"**分类**: {', '.join(paper.get('categories', []))}\n\n")
                    f.write(f"**链接**: [{paper['link']}]({paper['link']})\n\n")
                    f.write(f"**摘要**: {paper['summary'][:300]}...\n\n")
                    f.write(f"**匹配关键词**: {paper['keyword']}\n\n")
                    f.write("---\n\n")
            
            if crossref_papers:
                f.write(f"## 期刊论文 ({len(crossref_papers)}篇)\n\n")
                for i, paper in enumerate(crossref_papers, 1):
                    f.write(f"### {i}. {paper['title']}\n\n")
                    f.write(f"**作者**: {', '.join(paper['authors'])}\n\n")
                    f.write(f"**期刊**: {paper['journal']}\n\n")
                    f.write(f"**发表日期**: {paper['published']}\n\n")
                    f.write(f"**DOI**: {paper.get('doi', 'N/A')}\n\n")
                    f.write(f"**链接**: [{paper['link']}]({paper['link']})\n\n")
                    if paper['summary'] and paper['summary'] != '无摘要':
                        f.write(f"**摘要**: {paper['summary']}\n\n")
                    f.write(f"**匹配关键词**: {paper['keyword']}\n\n")
                    f.write("---\n\n")
        
        print(f"\n✓ Markdown报告已生成: {filename}")
    
    def _generate_html_report(self, papers: List[Dict], timestamp: str) -> None:
        """生成HTML格式报告"""
        filename = f"paper_alert_{timestamp}.html"
        
        # 按来源分组
        arxiv_papers = [p for p in papers if p['source'] == 'arXiv']
        crossref_papers = [p for p in papers if p['source'] == 'Crossref']
        
        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>磁电复合材料传感器论文预警报告</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{
            margin: 0 0 10px 0;
            font-size: 2em;
        }}
        .header .meta {{
            opacity: 0.9;
            font-size: 0.95em;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .stat-card .number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }}
        .stat-card .label {{
            color: #666;
            font-size: 0.9em;
        }}
        .section {{
            background: white;
            padding: 25px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .section h2 {{
            color: #333;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        .paper {{
            border-left: 4px solid #667eea;
            padding: 20px;
            margin: 20px 0;
            background: #f9f9f9;
            border-radius: 4px;
        }}
        .paper h3 {{
            margin-top: 0;
            color: #333;
            font-size: 1.2em;
        }}
        .paper .meta-info {{
            color: #666;
            font-size: 0.9em;
            margin: 8px 0;
        }}
        .paper .meta-info strong {{
            color: #333;
        }}
        .paper .abstract {{
            background: white;
            padding: 15px;
            border-radius: 4px;
            margin: 10px 0;
            font-size: 0.95em;
            line-height: 1.6;
        }}
        .paper .link {{
            display: inline-block;
            margin-top: 10px;
            padding: 8px 16px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 4px;
            transition: background 0.3s;
        }}
        .paper .link:hover {{
            background: #5568d3;
        }}
        .keyword-tag {{
            display: inline-block;
            background: #e3f2fd;
            color: #1976d2;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            margin: 5px 5px 5px 0;
        }}
        .authors {{
            color: #555;
            font-style: italic;
        }}
        .footer {{
            text-align: center;
            color: #666;
            margin-top: 40px;
            padding: 20px;
            border-top: 1px solid #ddd;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔬 磁电复合材料传感器领域论文预警报告</h1>
        <div class="meta">
            <p><strong>生成时间:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>检索时间范围:</strong> 过去 {self.days_back} 天</p>
        </div>
    </div>
    
    <div class="stats">
        <div class="stat-card">
            <div class="label">论文总数</div>
            <div class="number">{len(papers)}</div>
        </div>
        <div class="stat-card">
            <div class="label">arXiv预印本</div>
            <div class="number">{len(arxiv_papers)}</div>
        </div>
        <div class="stat-card">
            <div class="label">期刊论文</div>
            <div class="number">{len(crossref_papers)}</div>
        </div>
    </div>
"""
        
        # arXiv部分
        if arxiv_papers:
            html_content += f"""
    <div class="section">
        <h2>📄 arXiv预印本 ({len(arxiv_papers)}篇)</h2>
"""
            for i, paper in enumerate(arxiv_papers, 1):
                authors_str = html.escape(', '.join(paper['authors'][:5]))
                if len(paper['authors']) > 5:
                    authors_str += ' et al.'
                
                html_content += f"""
        <div class="paper">
            <h3>{i}. {html.escape(paper['title'])}</h3>
            <div class="meta-info"><strong>作者:</strong> <span class="authors">{authors_str}</span></div>
            <div class="meta-info"><strong>发表日期:</strong> {paper['published']}</div>
            <div class="meta-info"><strong>分类:</strong> {', '.join(paper.get('categories', []))}</div>
            <div class="abstract">{html.escape(paper['summary'][:400])}...</div>
            <div class="meta-info">
                <strong>匹配关键词:</strong> 
                <span class="keyword-tag">{html.escape(paper['keyword'])}</span>
            </div>
            <a href="{paper['link']}" class="link" target="_blank">查看论文 →</a>
        </div>
"""
        
        html_content += "    </div>\n"
        
        # Crossref期刊论文部分
        if crossref_papers:
            html_content += f"""
    <div class="section">
        <h2>📚 期刊论文 ({len(crossref_papers)}篇)</h2>
"""
            for i, paper in enumerate(crossref_papers, 1):
                authors_str = html.escape(', '.join(paper['authors']))
                
                html_content += f"""
        <div class="paper">
            <h3>{i}. {html.escape(paper['title'])}</h3>
            <div class="meta-info"><strong>作者:</strong> <span class="authors">{authors_str}</span></div>
            <div class="meta-info"><strong>期刊:</strong> {html.escape(paper['journal'])}</div>
            <div class="meta-info"><strong>发表日期:</strong> {paper['published']}</div>
            <div class="meta-info"><strong>DOI:</strong> {paper.get('doi', 'N/A')}</div>
"""
                if paper['summary'] and paper['summary'] != '无摘要':
                    html_content += f"""
            <div class="abstract">{html.escape(paper['summary'])}</div>
"""
                html_content += f"""
            <div class="meta-info">
                <strong>匹配关键词:</strong> 
                <span class="keyword-tag">{html.escape(paper['keyword'])}</span>
            </div>
            <a href="{paper['link']}" class="link" target="_blank">查看论文 →</a>
        </div>
"""
        
        html_content += """    </div>
    
    <div class="footer">
        <p>本报告由磁电复合材料传感器论文预警系统自动生成</p>
        <p>数据来源: arXiv API & Crossref API</p>
    </div>
</body>
</html>
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✓ HTML报告已生成: {filename}")
    
    def run(self) -> None:
        """运行完整的预警流程"""
        print("\n" + "="*60)
        print("磁电复合材料传感器论文预警系统")
        print("="*60)
        print(f"检索时间范围: 过去 {self.days_back} 天")
        print(f"目标期刊数量: {len(self.target_journals)}")
        print(f"关键词数量: {len(self.keywords)}")
        
        # 从arXiv检索
        arxiv_papers = self.search_arxiv()
        
        # 从Crossref检索
        crossref_papers = self.search_crossref()
        
        # 合并结果
        all_papers = arxiv_papers + crossref_papers
        
        # 生成报告
        if all_papers:
            print(f"\n{'='*60}")
            print(f"共找到 {len(all_papers)} 篇相关论文")
            print(f"{'='*60}")
            self.generate_report(all_papers, output_format='both')
        else:
            print("\n未找到符合条件的论文")
        
        print("\n✓ 预警任务完成!")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='磁电复合材料传感器论文预警系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python me_sensor_paper_alert.py                    # 检索过去7天的论文
  python me_sensor_paper_alert.py --days 14          # 检索过去14天的论文
  python me_sensor_paper_alert.py --days 30 --format html  # 只生成HTML报告
        """
    )
    
    parser.add_argument(
        '--days',
        type=int,
        default=7,
        help='检索过去多少天的论文 (默认: 7)'
    )
    
    parser.add_argument(
        '--format',
        choices=['html', 'markdown', 'both'],
        default='both',
        help='报告输出格式 (默认: both)'
    )
    
    args = parser.parse_args()
    
    # 创建并运行预警系统
    system = PaperAlertSystem(days_back=args.days)
    system.run()


if __name__ == "__main__":
    main()
