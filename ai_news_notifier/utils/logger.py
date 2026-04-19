#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
日志管理模块
"""

import os
import logging
from logging.handlers import RotatingFileHandler


def setup_logger(logging_config):
    """设置日志配置
    
    Args:
        logging_config: 日志配置字典
    """
    # 创建日志目录
    log_file = logging_config.get('file', 'logs/app.log')
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    # 配置根日志器
    root_logger = logging.getLogger()
    root_logger.setLevel(logging_config.get('level', 'INFO'))
    
    # 清除已有的处理器
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging_config.get('level', 'INFO'))
    
    # 创建文件处理器
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=logging_config.get('max_bytes', 10485760),  # 10MB
        backupCount=logging_config.get('backup_count', 5)
    )
    file_handler.setLevel(logging_config.get('level', 'INFO'))
    
    # 定义日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 应用格式
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # 添加处理器
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
