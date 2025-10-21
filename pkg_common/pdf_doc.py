from PIL import Image
from pymupdf import pymupdf, Document, Page, TOOLS

from utils.log_utils import log

class PDFDoc:
  """
  PDF文档处理类
  """

  def __init__(self, file_path: str):
    self.doc: Document = pymupdf.open(file_path)
    self.page_xobject_name_map = {}
    """
    {
      "xref": {
        "name": cxref
      }
    }
    """
    self._init_page_xobject_name_map()

    self.img_ocr_map = {}
    """
    {
      "xref": [
        {
          "text": "识别结果",
          "colors": [], # 主要颜色识别
          "position": [] # 图片坐标信息
        },
        {}
      ]
    }
    """

    # 索引记录
    self.page_xref_pno_map = {}
    for pno in range(self.doc.page_count):
      xref = self.doc[pno].xref
      self.page_xref_pno_map[xref] = pno

  def _init_page_xobject_name_map(self):
    """
    建立页面xobject名称与对应xref的关系图
    :return:
    """
    for pno in range(self.doc.page_count):
      xref = self.doc[pno].xref
      if xref not in self.page_xobject_name_map:
        self.page_xobject_name_map[xref] = {}

      # 图片名称应用关系图
      xrefs = self.doc.get_page_images(pno, True)
      log.debug(f'图片信息: {str(xrefs)}')
      for cxref in xrefs:
        if cxref[7] not in self.page_xobject_name_map[xref]:
          self.page_xobject_name_map[xref][cxref[7]] = cxref[0]

    log.info(f'文档中所有图片信息: {str(self.page_xobject_name_map)}')

  def get_page_contents(self, pno) -> list:
    """
      xrefs = page.get_contents()
      print(f'{pno} - {page.xref} - {str(xrefs)}')

      cnt = page.read_contents()
      page_content(f'{pno + 1}_{xref}', cnt.decode())
    :param pno:
    :return:
    """
    return self.doc[pno].get_contents()

  def read_page_contents(self, pno):
    """
      xrefs = page.get_contents()
      print(f'{pno} - {page.xref} - {str(xrefs)}')

      cnt = page.read_contents()
      page_content(f'{pno + 1}_{xref}', cnt.decode())
    :param pno:
    :return:
    """
    return self.doc[pno].read_contents()

  def get_page_images(self, pno, full: bool = False) -> list:
    return self.doc.get_page_images(pno, full)

  def get_page_fonts(self, pno, full: bool = False) -> list:
    return self.doc.get_page_fonts(pno, full)

  def get_page(self, pno) -> Page:
    return self.doc[pno]

  def get_page_by_xref(self, xref) -> Page:
    pno = self.page_xref_pno_map[xref]
    return self.doc[pno]

  def page_count(self) -> int:
    return self.doc.page_count if self.doc else 0

  def load_page(self, pno: int):
    return self.doc.load_page(pno)

  def xref_is_stream(self, xref: int) -> bool:
    return self.doc.xref_is_stream(xref)

  def xref_stream(self, xref: int):
    return self.doc.xref_stream(xref)

  def xref_object(self, xref: int, compressed=False):
    return self.doc.xref_object(xref, compressed)

  def xref_get_keys(self, xref: int):
    return self.doc.xref_get_keys(xref)

  def xref_get_key(self, xref: int, key: str):
    return self.doc.xref_get_key(xref, key)

  def xref_length(self):
    return self.doc.xref_length()

  def get_image_ocr(self, xref: int):
    """
    获取图片OCR结果
    :param xref:
    :return:
    """
    if xref in self.img_ocr_map and self.img_ocr_map[xref]:
      return self.img_ocr_map[xref]
    else:
      return None

  def append_image_ocr_result(self, xref: int, results):
    """
    记录页面图片OCR结果
    :param xref: 图片xref
    :param results: OCR结果
    :return:
    """
    if results and xref not in self.img_ocr_map:
      self.img_ocr_map[xref] = results
      log.debug(f'{xref} >>> {str(results)}')

  def pil_image(self, xref: int) -> Image:
    pix = pymupdf.Pixmap(self.doc, xref)  # create a Pixmap
    return pix.pil_image()

  # def pil_tk_image(self, xref: int, win_h):
  #   pix = pymupdf.Pixmap(self.doc, xref)  # create a Pixmap
  #
  #   # 支持调整大小
  #   zoom = 1
  #   if win_h:
  #     zoom = win_h / pix.height
  #
  #   w, h = int(pix.width * zoom), int(pix.height * zoom)
  #   tkimg = ImageTk.PhotoImage(pix.pil_image().resize((w, h)))
  #
  #   return w, h, tkimg

  # def page_2_pil_image(self, pno, zoom=1):
  #   """
  #   PDF页面转PIL图像
  #   :param pno: 页面索引
  #   :param zoom: 缩放
  #   :return: 宽，高，图片对象
  #   """
  #   page = self.doc.load_page(pno)
  #   rect = page.rect  # 获取页面尺寸
  #
  #   # Pixmap
  #   pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
  #   img_data = pix.samples
  #
  #   # 转换为PIL图像
  #   return rect.width * zoom, rect.height * zoom, ImageTk.PhotoImage(
  #       image=Image.frombytes("RGB", (pix.width, pix.height), img_data))

  def save_2_new(self, file_path):
    """
    设置 garbage=4 (彻底清理无用对象) 和 deflate=True (启用压缩) 来优化输出PDF大小
    :param file_path:
    :return:
    """
    self.doc.save(file_path, garbage=4, deflate=True)

  def close(self):
    if self.doc:
      self.doc.close()
