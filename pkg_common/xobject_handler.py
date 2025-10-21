"""
递归分析对象引用
"""
from threading import Thread

from pkg_common.pdf_doc import PDFDoc
from utils.image_utils import cmyk_polygon
from utils.log_utils import log
from pkg_common.tencent_ocr import TencentOcr
from utils.color_utils import color_clustering


class XObjectHandlerThread(Thread):
  """
  递归分析对象引用
  """

  def __init__(self, doc: PDFDoc, pno, xref):
    Thread.__init__(self, name=f'Page{pno + 1}_XObject_Handler')
    self.doc = doc
    self.pno = pno
    self.xref = xref
    self.ocr = TencentOcr()
    # self.ocr = PaddleOcrLocal()
    # self.ocr = OcrFactory.create_ocr(OcrType.PADDLE_OCR_LOCAL)

  def run(self):
    self._extract_text_handler()
    self._img_ocr_handler()

  @staticmethod
  def color_line(instr: str):
    for c in ["RG", "rg", "G", "g", "K", "k"]:
      if c in instr:
        return True
    return False

  def _ocr_region_color_handler(self):

    # 图片识别颜色甄别
    self._ocr_region_color_handler()

  def _img_ocr_handler(self):
    xrefs = self.doc.get_page_images(self.pno)
    for xref in xrefs:
      if self.doc.get_image_ocr(xref[0]):
        continue

      # OCR 识别
      image = self.doc.pil_image(xref[0])
      log.debug(
          "ocr image info: %s , size = %s" % (image.mode, str(image.size)))
      # texts = self.ocr.image_ocr(image)
      # results = self.ocr.image_ocr(image) if self.pno == 0 else []  # 测试使用
      # results = self.ocr.ocr_result_format(texts)
      results = self.ocr.image_ocr(image)

      # 主要颜色归类
      for item in results:
        # 图片截取，并进行颜色聚类处理
        centers, labels = color_clustering(
            cmyk_polygon(image, item['position']), 2)
        item['centers'] = centers
        item['labels'] = labels
        log.debug('img data: %s - (%s)' % (item['text'], str(centers)))

      self.doc.append_image_ocr_result(xref[0], results)

  def _extract_text_handler(self):
    """
    处理页面内容对象
    :return:
    """

    def init_text_block():
      return {
        'xref': self.xref,
        'cxref': 0,
        'color': '',
        'font': '',
        'text': '',
        'blocks': [],
        'start': 0,
        'end': 0
      }

    start_text = False
    start_stream = False
    text_blocks = []
    text_block = init_text_block()
    xrefs = self.doc.get_page_contents(self.pno)
    for xref in xrefs:
      text_block['cxref'] = xref

      cnt = self.doc.xref_stream(xref)
      # cnt = page.read_contents()
      cntList = cnt.decode().split('\n')
      for idx, line in enumerate(cntList):
        if 'BT' in line:
          start_text = True
          text_block = init_text_block()
          text_block['start'] = idx
          text_block['blocks'].append(line)
          continue
        elif 'ET' in line:
          start_text = False
          text_block['end'] = idx
          text_block['blocks'].append(line)
          text_blocks.append(text_block)
          continue

        if start_text:
          text_block['blocks'].append(line)
          if 'Tf' in line:
            text_block['font'] = line
          elif 'k' in line:
            text_block['color'] = line
          elif 'Tj' in line or 'TJ' in line:
            text_block['text'] = line[line.index('(') + 1:line.index(')')]

    log.info('>>>>>>>>>>>>>>>>>>>')
    log.info(str(text_blocks))
    log.info('<<<<<<<<<<<<<<<<<<<')
