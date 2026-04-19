#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
内容格式化模块测试
"""

import unittest
from modules.formatter import ContentFormatter


class TestContentFormatter(unittest.TestCase):
    """内容格式化模块测试"""
    
    def setUp(self):
        """设置测试环境"""
        self.formatter = ContentFormatter()
    
    def test_format_news_empty(self):
        """测试空新闻列表的格式化"""
        result = self.formatter.format_news([])
        self.assertEqual(result, "今日暂无AI热点新闻")
    
    def test_format_news_with_content(self):
        """测试有内容的新闻列表格式化"""
        news_list = [
            {
                'title': '测试新闻1',
                'link': 'https://example.com/news1',
                'source': '测试来源',
                'published': '2024-01-01 12:00:00',
                'summary': '这是测试新闻1的摘要',
                'keywords': ['测试', '新闻']
            }
        ]
        result = self.formatter.format_news(news_list)
        self.assertIn('【AI热点新闻简报】', result)
        self.assertIn('1. **测试新闻1**', result)
        self.assertIn('来源：[测试来源](https://example.com/news1)', result)
        self.assertIn('时间：2024-01-01 12:00:00', result)
        self.assertIn('关键词：测试、新闻', result)
        self.assertIn('摘要：这是测试新闻1的摘要', result)
    
    def test_format_error_message(self):
        """测试错误消息格式化"""
        error = Exception('测试错误')
        result = self.formatter.format_error_message(error)
        self.assertIn('【AI热点新闻简报】', result)
        self.assertIn('❌ 今日新闻推送失败', result)
        self.assertIn('错误信息：测试错误', result)


if __name__ == '__main__':
    unittest.main()
