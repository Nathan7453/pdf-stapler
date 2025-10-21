"""
重写PyMuPDF中已经存在的实现方法
"""
import pymupdf
from PIL import Image

from utils.image_utils import convert_2_bytes
from utils.log_utils import log


def replace_image(page: pymupdf.Page, xref: int, img: Image):
  """Replace the image referred to by xref.

  Args:
      xref: the xref of the image to replace.
      img: exactly one of these must be provided. The
          meaning being the same as in Page.insert_image.
  """
  doc = page.parent  # the owning document
  if not doc.xref_is_image(xref):
    raise ValueError("xref not an image")  # insert new image anywhere in page
  if bool(img) != 1:
    raise ValueError("Exactly img must be given")

  # 插入图片
  new_xref = page.insert_image(page.rect, stream=convert_2_bytes(img))

  # 保留ColorSpace颜色空间
  old_cs = doc.xref_get_key(xref, "ColorSpace")
  new_cs = doc.xref_get_key(new_xref, "ColorSpace")
  log.info(f'删除ICC颜色配置: {str(old_cs)} / {str(new_cs)}')
  doc.xref_set_key(new_xref, "ColorSpace", old_cs[1] if old_cs and len(old_cs) > 1 else 'null')

  # # TODO: 删除已经插入的颜色空间内容
  # if new_cs and len(new_cs) > 1 and new_cs[0] == 'xref':
  #   cs_obj = doc.xref_object(int(new_cs[1].split(" ")[0]))
  #   doc._deleteObject(int(new_cs[1].split(" ")[0]) - 1)
  #   doc._deleteObject(int(new_cs[1].split(" ")[0]))

  doc.xref_copy(new_xref, xref)  # copy over new to old
  last_contents_xref = page.get_contents()[-1]
  # new image insertion has created a new /Contents source,
  # which we will set to spaces now
  doc.update_stream(last_contents_xref, b" ")
  page._image_info = None  # clear cache of extracted image information

