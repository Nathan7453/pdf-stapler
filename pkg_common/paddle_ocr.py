from PIL import Image
from paddleocr import PaddleOCR

from utils.log_utils import log

"""
官方文档：
https://www.paddleocr.ai/main/version3.x/pipeline_usage/OCR.html
"""

class PaddleOcrLocal(object):
  def __init__(self):
    self.ocr = PaddleOCR(
        text_det_limit_side_len=2160,
        text_det_limit_type='max',
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,

        text_detection_model_name="PP-OCRv5_server_det",
        text_recognition_model_name="PP-OCRv5_server_rec", # 简体中文、繁体中文、英文、日文
        text_detection_model_dir='../models/server_det', # 检测模型路径
        text_recognition_model_dir='../models/server_rec', # 识别模型路径
        # textline_orientation_model_dir='./models' # 分类器模型路径（可选）
    )

  def image_ocr(self, img: Image):
    """
    图片识别
    :param img:
    :return:
    """
    try:
      resp = self.ocr.predict(img)
      return self.ocr_result_format([item.json['res'] for item in resp])
    except Exception as e:
      log.exception(f'图片识别异常: {e}')
    return None

  def ocr_result_format(self, ocr_result: list):
    if not ocr_result:
      return []

    result = []
    for line in ocr_result:
      for idx, text in enumerate(line['rec_texts']):
        result.append({
          'text': text,
          'box': line['rec_boxes'][idx],
          'ploy': line['rec_polys'][idx],
          'roi_coords': line['rec_boxes'][idx],
          'position': line['rec_polys'][idx]
        })
    return result

def demo():
  ocr = PaddleOCR(
      text_det_limit_side_len=1024,
      use_doc_orientation_classify=False, # 通过 use_doc_orientation_classify 参数指定不使用文档方向分类模型
      use_doc_unwarping=False, # 通过 use_doc_unwarping 参数指定不使用文本图像矫正模型
      use_textline_orientation=False, # 通过 use_textline_orientation 参数指定不使用文本行方向分类模型
  )
  # ocr = PaddleOCR(lang="en") # 通过 lang 参数来使用英文模型
  # ocr = PaddleOCR(ocr_version="PP-OCRv4") # 通过 ocr_version 参数来使用 PP-OCR 其他版本
  # ocr = PaddleOCR(device="gpu") # 通过 device 参数使得在模型推理时使用 GPU

if __name__ == '__main__':
  ocr = PaddleOcrLocal()
  # img = Image.open('../imgs/ttest.tif').convert("RGB")
  img = Image.open('../imgs/ttest.tif')
  # img = Image.open('../imgs/rgb_test.jpg')
  result = ocr.image_ocr(img)
  for res in result:
    res.print()
    res.save_to_img("output")
    res.save_to_json("output")




