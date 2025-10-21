import os
import shutil
from concurrent.futures import ThreadPoolExecutor

from pkg_command.pdf_handler import PDFHandler
from pkg_common.config_loader import config
from pkg_common.ocr_factory import OcrFactory, OcrType
from utils.log_utils import log
import paddlex


def init_path():
  paths = ['out']
  parent_path = os.getcwd() # 当前工作目录
  for path in paths:
    target_path = os.path.join(parent_path, path)
    if not os.path.exists(target_path):
      os.mkdir(target_path)
    # elif path == 'out':
    #   shutil.rmtree(target_path)
    #   os.mkdir(target_path)


def list_pdf_files():
  work_dir = os.getcwd() # 当前工作目录
  return [os.path.join(work_dir, f) for f in os.listdir(work_dir) if f.endswith(('.pdf'))]


if __name__ == '__main__':
  log.info('>>>>>>>>>>>>>>>>>>> 处理开始 <<<<<<<<<<<<<<<<<<<<<<')
  init_path()

  log.debug(f'paddlex.version: {paddlex.version}')

  # 自动处理
  file_list = list_pdf_files()
  if len(file_list) == 0:
    log.info('-- 当前目录没有下没有PDF文件 --')

  # 线程池处理
  with ThreadPoolExecutor(max_workers=5) as pool:
    ocr = OcrFactory.create_ocr(OcrType(config.ocr['type']))
    for file in file_list:
      PDFHandler(file, ocr, pool).handle()
  log.info('>>>>>>>>>>>>>>>>>>> 处理完成 <<<<<<<<<<<<<<<<<<<<<<')




