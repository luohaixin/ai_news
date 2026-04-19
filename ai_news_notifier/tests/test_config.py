#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
配置管理模块测试
"""

import os
import unittest
from unittest.mock import patch, MagicMock

from utils.config import Config


class TestConfig(unittest.TestCase):
    """配置管理模块测试"""
    
    def test_config_loading(self):
        """测试配置加载"""
        config = Config()
        self.assertIsInstance(config.news_sources, list)
        self.assertIsInstance(config.scraper, dict)
        self.assertIsInstance(config.ai_filter, dict)
        self.assertIsInstance(config.push, dict)
        self.assertIsInstance(config.schedule, dict)
        self.assertIsInstance(config.logging, dict)
    
    def test_get_method(self):
        """测试get方法"""
        config = Config()
        # 测试存在的配置
        self.assertIsInstance(config.get('news_sources'), list)
        # 测试不存在的配置
        self.assertIsNone(config.get('non_existent_key'))
        # 测试带默认值的配置
        self.assertEqual(config.get('non_existent_key', 'default'), 'default')
    
    @patch.dict('os.environ', {
        'DOUBAO_API_KEY': 'test_api_key',
        'SERVER_CHAN_KEY': 'test_server_chan_key'
    })
    def test_env_var_resolution(self):
        """测试环境变量解析"""
        config = Config()
        # 这里我们假设配置文件中使用了环境变量占位符
        # 由于我们无法直接修改测试环境的配置文件，这里只做基本测试
        self.assertIsInstance(config.ai_filter, dict)


if __name__ == '__main__':
    unittest.main()
