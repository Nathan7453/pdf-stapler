import os
import time
from abc import ABC, abstractmethod
from enum import Enum

from PIL import Image
from paddleocr import PaddleOCR

from pkg_common.config_loader import config, resource_path
from utils.log_utils import log


class OcrType(Enum):
  EASY_OCR_LOCAL = "easy_ocr_local"
  PADDLE_OCR_LOCAL = "paddle_ocr_local"
  TENCENT_OCR_BASIC = "tencent_ocr_basic"
  TENCENT_OCR_ACCURATE = "tencent_ocr_accurate"


class OCRBase(ABC):
  @abstractmethod
  def image_ocr(self, img: Image) -> list:
    pass


class OcrFactory:
  @classmethod
  def create_ocr(cls, ocr_type: OcrType) -> OCRBase:
    if ocr_type == OcrType.PADDLE_OCR_LOCAL:
      return PaddleOcrLocal()
    else:
      raise ValueError(f"Unknown ocr type: {ocr_type}")


# 具体车辆类
class PaddleOcrLocal(OCRBase):
  def __init__(self):
    params = config.get_ocr_params(
        ['det_model_name', 'rec_model_name', 'det_model_dir', 'rec_model_dir']
    )

    if params:
      det_model_name, rec_model_name, det_model_dir, rec_model_dir = params
    else:
      det_model_name = 'PP-OCRv5_server_det'
      rec_model_name = 'PP-OCRv5_server_rec'
      det_model_dir = resource_path(os.path.join('models', 'server_det'))
      rec_model_dir = resource_path(os.path.join('models', 'server_rec'))
    log.info(f'OCR配置参数: {det_model_name}, {rec_model_name}, {det_model_dir}, {rec_model_dir}')

    self.ocr = PaddleOCR(
        text_det_limit_side_len=2160,
        text_det_limit_type='max',
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,

        text_detection_model_name=det_model_name,
        text_recognition_model_name=rec_model_name, # 简体中文、繁体中文、英文、日文
        text_detection_model_dir=det_model_dir, # 检测模型路径
        text_recognition_model_dir=rec_model_dir, # 识别模型路径
        # textline_orientation_model_dir='./models' # 分类器模型路径（可选）
    )

  def image_ocr(self, img: Image) -> list:
    """
    图片OCR获取字体的位置
    :param img:
    :return:
    """
    tmp_path = os.path.join(os.getcwd(), 'out', f'tmp_{int(round(time.time() * 10000000))}.jpg')
    img.save(tmp_path)

    start_time = time.perf_counter()
    result = []
    resp = self.ocr.predict(tmp_path)
    for line in [item.json['res'] for item in resp]:
      for idx, text in enumerate(line['rec_texts']):
        result.append({
          'text': text,
          'box': line['rec_boxes'][idx],
          'ploy': line['rec_polys'][idx],
        })
    end_time = time.perf_counter()
    log.info(f'ocr predict: {end_time - start_time}秒')

    if os.path.exists(tmp_path):
      os.remove(tmp_path)

    return result


if __name__ == '__main__':
  ocr = OcrFactory.create_ocr(OcrType.PADDLE_OCR_LOCAL)
  img = Image.open('../imgs/ttest.tif')
  print(ocr.image_ocr(img))


