#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
配置管理模块
"""

import os
import yaml
from dotenv import load_dotenv


class Config:
    """配置管理类"""
    
    def __init__(self, config_file="config/config.yaml"):
        """初始化配置
        
        Args:
            config_file: 配置文件路径
        """
        # 加载环境变量
        load_dotenv()
        
        # 读取配置文件
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), config_file)
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
        
        # 解析环境变量
        self._resolve_env_vars()
        
        # 初始化各模块配置
        self.news_sources = self._config.get('news_sources', [])
        self.scraper = self._config.get('scraper', {})
        self.ai_filter = self._config.get('ai_filter', {})
        self.push = self._config.get('push', {})
        self.schedule = self._config.get('schedule', {})
        self.logging = self._config.get('logging', {})
    
    def _resolve_env_vars(self):
        """解析配置中的环境变量"""
        def _resolve(value):
            if isinstance(value, str) and value.startswith('${') and value.endswith('}'):
                env_var = value[2:-1]
                return os.getenv(env_var, value)
            elif isinstance(value, dict):
                return {k: _resolve(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [_resolve(item) for item in value]
            else:
                return value
        
        self._config = _resolve(self._config)
    
    def get(self, key, default=None):
        """获取配置值
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
