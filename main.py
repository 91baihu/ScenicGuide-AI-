# -*- coding: utf-8 -*-
'''
@File    :   main.py
@Author  :   一力辉
'''

import shutil
from digitalHuman.utils import logger, config
from digitalHuman.bin import runServer

def showEnv():
    logger.info(f"[System] Welcome to 景小游 ScenicGuide AI — Digital Human Tour Guide System")
    logger.info(f"[System] Runing config:\n{config}")
    if not shutil.which('ffmpeg'):
        logger.warning("[System] ⚠ 未检测到 ffmpeg，EdgeTTS 语音合成可能无法正常生成音频。请安装 ffmpeg 并添加到系统 PATH 环境变量。")


if __name__ == '__main__':
    showEnv()
    runServer()
