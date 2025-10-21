import os
import queue
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image, ImageDraw

from pkg_common.config_loader import config
from pkg_common.fix_rule import fix_rule_filter
from pkg_common.ocr_factory import OcrFactory, OcrType, OCRBase
from pkg_common.pdf_doc import PDFDoc
from utils.color_utils import cluster_polygon_region

import numpy as np

from utils.image_utils import extract_polygon_roi, modify_selected_clusters
from utils.log_utils import log
from utils.mupdf_utils import replace_image


def image_update(img_src: Image, img_info):
  # 将图像转换为numpy数组
  cmyk_array = np.array(img_src)

  ocr_result = img_info['ocr_result']
  for ocr_item in ocr_result:
    # 裁剪区域数据信息
    roi_data = extract_polygon_roi(cmyk_array, ocr_item['ploy'])

    # 聚类分析
    label_map, centers, kmeans = cluster_polygon_region(roi_data, 2)
    ocr_item['centers'] = np.round(centers, 4)

    # 将目标区域颜色修改
    cluster_idx = 1
    new_color = None
    for idx, item in enumerate(ocr_item['centers']):
      cond = fix_rule_filter(item, config.fix_rule['image'])
      if cond is not None:
        new_color = cond
        cluster_idx = idx
        break
    if new_color is None:
      log.info(f'>>> {img_info['pno']} / [{img_info['xref']}]没有处理: {str(ocr_item)}')
      continue

    c, m, y, k = ocr_item['centers'][cluster_idx]
    cmyk_format = '%.2f,%.2f,%.2f,%.2f' % (c, m, y, k)
    log.info(f'{img_info['pno']} / [{img_info['xref']}]选中颜色: {ocr_item['text']} / {cmyk_format}')

    # 4. 将其中一个分类的颜色修改成指定颜色
    cmyk_array = modify_selected_clusters(
        cmyk_array, roi_data, label_map, cluster_idx, new_color)

    # 定位
    draw = ImageDraw.Draw(img_src)
    draw.polygon(ocr_item['ploy'], outline='red', width=1)

  result_img = Image.fromarray(cmyk_array, 'CMYK')
  name_pre = f'{img_info['pno']}_{img_info['xref']}'
  result_img.save(os.path.join('out', f'{name_pre}_update_out.jpg'))
  img_src.save(os.path.join('out', f'{name_pre}_polygon_out.jpg'))
  return result_img


class PDFHandler:
  """
  PDF处理
  """
  def __init__(self, file_path, ocr: OCRBase, pool: ThreadPoolExecutor):
    self._file_name = os.path.basename(file_path)
    self._file_path = file_path
    self._doc = PDFDoc(file_path)
    self._ocr = ocr

    # 多线程处理
    self._pool = pool

  def handle(self):
    """
    具体处理逻辑
    :return:
    """
    # extract image
    task_list = []
    img_xref = []
    for pno in range(self._doc.page_count()):
      img_list = self._doc.get_page_images(pno)
      for img in img_list:
        if img[0] not in img_xref:
          img_xref.append(img[0])
          img_info = {
            'file_path': self._file_path,
            'pno': pno,
            'xref': img[0]
          }
          img = self._doc.pil_image(img_info['xref'])
          img_info['ocr_result'] = self._ocr.image_ocr(img)

          # 线程池处理图片替换
          task = self._pool.submit(self._replace_image, img_info)
          task_list.append(task)

    # 等待任务处理完成
    for future in as_completed(task_list):
      data = future.result()

    # 保存文档
    new_file = os.path.join('out', f'new_{self._file_name}')
    self._doc.save_2_new(new_file)

  def _replace_image(self, img_info):
    """
    识别后结果处理
    :param img_info:
    :return:
    """
    # 一张图片
    xref = img_info['xref']
    img = self._doc.pil_image(xref)

    # 替换OCR结果内容
    new_img = image_update(img, img_info)

    # 替换文档中的图片
    replace_image(self._doc.get_page(img_info['pno']), xref, new_img)
