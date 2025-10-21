# """
# 图片查看窗口
# """
#
# import tkinter as tk
# from tkinter import ttk
#
# from PIL import ImageDraw, Image, ImageTk
# import numpy as np
#
# from pkg_ui.text_color_toplevel import TextColorToplevel
# from utils.image_utils import crop_by_polygon, change_cmyk_color
# from utils.log_utils import log
#
# from pkg_common.pdf_doc import PDFDoc
#
# # from text_color_toplevel import TextColorToplevel
# from utils.color_utils import cmyk_2_rgb_hex
# from utils.mupdf_utils import replace_image
#
# TOPLEVEL_TITLE = '查看图片数据'
# CONTROL_FRAME_W = 420
#
#
# class ImageToplevel(tk.Toplevel):
#   def __init__(self, parent, doc, pxref, xref, ocr_results, master=None):
#     self.parent = parent
#     self.master = master
#     tk.Toplevel.__init__(self, master)
#
#     self.last_selected = None
#
#     self.doc: PDFDoc = doc
#     self.pxref = pxref  # 页面pno
#     self.xref = xref  # 图片的xref
#     self.ocr_results = ocr_results
#
#     # 窗口绘制
#     self.win_w = None
#     self.win_h = None
#     self._init_root()
#
#     self.img_w = None
#     self.img_h = None
#     self.img = None
#     self.img_src: Image = self.doc.pil_image(self.xref)  # 源图片
#     self.zoom = (self.win_h - 50) / self.img_src.height  # 计算图片缩放比例
#     self.zoom_img()
#
#     self._frame_left()
#     self._frame_right()
#
#   def zoom_img(self):
#     self.img_w = int(self.img_src.width * self.zoom)
#     self.img_h = int(self.img_src.height * self.zoom)
#     self.img = ImageTk.PhotoImage(self.img_src.resize((self.img_w, self.img_h)))
#     log.debug('image size: %d, %d' % (self.img_w, self.img_h))
#
#   def _frame_left(self):
#     """
#     左侧控制面板
#     :return:
#     """
#     control_frame = ttk.LabelFrame(
#         self.main_frame, text="控制面板", width=CONTROL_FRAME_W)
#     control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
#
#     # 文件操作按钮
#     btn_frame = ttk.Frame(control_frame)
#     btn_frame.pack(fill=tk.X, pady=(0, 10))
#
#     ttk.Button(btn_frame, text="标注字体颜色",
#                command=self.font_color_mark).pack(
#         side=tk.LEFT, fill=tk.X, padx=(0, 5))
#     ttk.Button(btn_frame, text="保存图片", command=self.save_image).pack(
#         side=tk.LEFT, fill=tk.X, padx=(0, 5))
#     ttk.Button(btn_frame, text="保存到文档",
#                command=self.save_image_2_doc).pack(
#         side=tk.LEFT, fill=tk.X, padx=(0, 5))
#
#     # 缩放控制
#     zoom_frame = ttk.Frame(control_frame)
#     zoom_frame.pack(fill=tk.X, pady=(5, 5))
#
#     ttk.Label(zoom_frame, text="缩放:").pack(side=tk.LEFT)
#     ttk.Button(zoom_frame, text="+", width=3,
#                command=lambda: self.change_zoom(1.25)
#                ).pack(side=tk.LEFT, padx=(5, 2))
#     ttk.Button(zoom_frame, text="-", width=3,
#                command=lambda: self.change_zoom(0.8)
#                ).pack(side=tk.LEFT, padx=(2, 0))
#     ttk.Button(zoom_frame, text="重置", width=6,
#                command=lambda: self.change_zoom(1.0)
#                ).pack(side=tk.LEFT, padx=(10, 0))
#
#     ocr_frame = ttk.LabelFrame(control_frame, text="OCR结果",
#                                width=CONTROL_FRAME_W - 20)
#     ocr_frame.pack(fill=tk.BOTH, expand=True)
#     columns = ['文字', '位置']
#     self.ocr_table = ttk.Treeview(
#         ocr_frame,  # 父容器
#         height=10,  # 表格显示的行数,height行
#         columns=columns,  # 显示的列
#         show='headings',  # 隐藏首列
#     )
#     self.ocr_table.heading('文字', text='文字')
#     self.ocr_table.heading('位置', text='位置')
#     self.ocr_table.column('文字', width=100, minwidth=100, anchor=tk.S)
#     self.ocr_table.column('位置', width=300, minwidth=300, anchor=tk.S)
#     self.ocr_table.pack(fill=tk.BOTH, expand=True)
#
#     self.ocr_table.bind('<<TreeviewSelect>>', self.on_click_ocr_item)
#
#     ## OCR 识别结果展示
#     if self.ocr_results:
#       for (idx, item) in enumerate(self.ocr_results):
#         log.debug(f'item: {item}')
#         self.ocr_table.insert(
#             '', tk.END, iid=idx, text=item['text'],
#             values=[item['text'], item['position'], item['centers']])
#
#     ####
#     # 右键选择
#     self.img_popup_menu = tk.Menu(self.ocr_table, tearoff=0)
#     self.img_popup_menu.add_command(
#         label='选1', command=lambda: self.change_color('1'))
#     self.img_popup_menu.add_command(
#         label='选2', command=lambda: self.change_color('2'))
#     self.ocr_table.bind('<Button-3>', self._show_pop_menu)
#
#   def _show_pop_menu(self, event):
#     try:
#       # self.img_popup_menu.selection = self.ocr_table.set(
#       #     self.ocr_table.identify_row(event.y))
#       self.img_popup_menu.selection = self.ocr_table.focus()
#       self.img_popup_menu.post(event.x_root, event.y_root)
#     finally:
#       self.img_popup_menu.grab_release()
#
#   def change_color(self, point_index: str):
#     if self.img_popup_menu and self.img_popup_menu.selection:
#       idx = int(self.img_popup_menu.selection)
#       log.info(f'{idx} - {point_index}')
#
#       # 将目标区域颜色修改
#       ocr_item = self.ocr_results[idx]
#       c, m, y, k = ocr_item['centers'][int(point_index) - 1]
#       cmyk_format = '%.2f,%.2f,%.2f,%.2f' % (c, m, y, k)
#       log.info(f'选中颜色: {cmyk_format}')
#
#       # 将图像转换为numpy数组
#       cmyk_array = np.array(self.img_src)
#
#       # 2. 截取感兴趣区域(ROI)
#       x, y, w, h = ocr_item['roi_coords']
#       roi = crop_by_polygon(cmyk_array, ocr_item['position'])
#
#       labels = ocr_item['labels']
#
#       # 4. 将其中一个分类的颜色修改成指定颜色
#       # 选择要修改的聚类（这里选择第一个聚类）
#       cluster_to_change = int(point_index) - 1
#       modified_roi = change_cmyk_color(roi, labels, cluster_to_change)
#
#       # 将修改后的ROI放回原图
#       result_img = self.img_src.copy()
#       result_img.paste(modified_roi, (x, y))
#       # result_img.save('imgs/kkkk_out.tif')
#
#       # 保存背景的ICC配置文件
#       bg_icc = self.img_src.info.get('icc_profile') if 'icc_profile' in self.img_src.info else None
#       if bg_icc: # 恢复ICC配置文件
#         result_img.info['icc_profile'] = bg_icc
#
#       self.img_src = result_img
#
#       self.zoom_img()  # 缩放
#       self.refresh_image()  # 刷新显示
#
#   def _frame_right(self):
#     """
#     图片显示区域
#     :return:
#     """
#     display_frame = ttk.Frame(
#         self.main_frame, width=self.win_w - CONTROL_FRAME_W)
#     display_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
#
#     # 创建一个垂直滚动条
#     sby = tk.Scrollbar(display_frame, orient=tk.VERTICAL)
#     sby.pack(side=tk.RIGHT, fill=tk.Y)
#
#     # 创建一个垂直滚动条
#     sbx = tk.Scrollbar(display_frame, orient=tk.HORIZONTAL)
#     sbx.pack(side=tk.BOTTOM, fill=tk.X)
#
#     # PDF显示画布
#     self.canvas = tk.Canvas(display_frame, bg="#f0f0f0", cursor="cross")
#     self.canvas.pack(fill=tk.BOTH, expand=True)
#
#     # 在画布上显示图像
#     self.canvas.config(scrollregion=self.canvas.bbox('all'))
#     self.canvas.create_image(0, 0, anchor=tk.NW, image=self.img)
#
#     self.canvas.configure(yscrollcommand=sby.set, xscrollcommand=sbx.set)
#     sby.config(command=self.canvas.yview)
#     sbx.config(command=self.canvas.xview)
#
#     def __canvas_roll(event):
#       self.canvas.configure(scrollregion=self.canvas.bbox('all'))
#
#     display_frame.bind("<Configure>", __canvas_roll)
#
#   def _init_root(self):
#     self.title(TOPLEVEL_TITLE)
#
#     # 将窗口放置在屏幕正中央
#     screen_w = self.winfo_screenwidth()
#     screen_h = self.winfo_screenheight()
#
#     self.win_w = int(screen_w / 2) + CONTROL_FRAME_W  # 300 为控制面板
#     self.win_h = int(screen_h / 2)
#     self.geometry(f"{self.win_w}x{self.win_h}")
#
#     x = (screen_w - self.win_w) // 2
#     y = (screen_h - self.win_h) // 2
#     self.geometry('+{}+{}'.format(x, y))
#
#     # 创建主框架
#     self.main_frame = ttk.Frame(self)
#     self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
#
#   def on_click_ocr_item(self, event):
#     iid = self.ocr_table.focus()
#     log.info(f'选择OCR选项: {iid}')
#     ocr_item = self.ocr_results[int(iid)]
#
#     # 清空已经存在数据
#     # if self.last_selected:
#     #   self.img_src: Image = self.doc.pil_image(self.xref)  # 源图片
#
#     # Canvas内容更新
#     # self.draw_rect(ocr_item)
#
#     self.last_selected = iid
#
#   def draw_rect(self, ocr_item):
#     draw = ImageDraw.Draw(self.img_src)
#     draw.polygon(ocr_item['position'], outline='red', width=1)
#
#     self.zoom_img()  # 缩放
#     self.refresh_image()  # 刷新显示
#
#   def refresh_image(self):
#     self.canvas.delete("all")
#
#     # 在画布上显示图像
#     self.canvas.config(width=self.img_w, height=self.img_h,
#                        scrollregion=self.canvas.bbox('all'))
#     self.canvas.create_image(0, 0, anchor=tk.NW, image=self.img)
#
#   def change_zoom(self, factor):
#     self.zoom *= factor
#     self.zoom_img()  # 缩放
#     self.refresh_image()  # 刷新显示
#
#   def font_color_mark(self):
#     """
#     图片字体颜色标注
#     :return:
#     """
#     topLevel = TextColorToplevel(self, self.master)
#     pass
#
#   def save_image(self):
#     self.img_src.save('imgs/out_1111.tif', format='TIFF')
#     pass
#
#   def save_image_2_doc(self):
#     # 文档图片数据更新
#     replace_image(self.doc.get_page_by_xref(self.pxref), self.xref, self.img_src)
#     self.parent.show_page()  # 刷新页面
#     log.info('>>>> 保存到文档 <<<<')
#
#   # ======================================# ======================================# ======================================
#   def _draw_cluster_options(self, master_frame):
#     """
#     绘制OCR聚类选择项
#     :return:
#     """
#     if self.ocr_results:
#       for item in self.ocr_results:
#         item_frame = ttk.LabelFrame(
#             master_frame, text=item['text'], width=400)
#         item_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=(0, 10))
#
#         # 聚类颜色
#         centers = item['centers']
#
#         # 转换为RGB
#         c, m, y, k = centers[0]
#         hex_color = cmyk_2_rgb_hex(c, m, y, k)  # 转换为十六进制
#
#         # 颜色显示区域
#         c1_display = tk.Label(item_frame, width=30, height=5, relief="sunken")
#         c1_display.pack(side=tk.LEFT, padx=(0, 5))
#         c1_display.config(bg=hex_color)
#
#         var = tk.StringVar()
#         r1 = tk.Radiobutton(item_frame, text="选项A", variable=var, value='A')
#         r1.pack(side=tk.LEFT, padx=(0, 5))
#
#         # 转换为RGB
#         c, m, y, k = centers[1]
#         hex_color = cmyk_2_rgb_hex(c, m, y, k)  # 转换为十六进制
#
#         # 颜色显示区域
#         c2_display = tk.Label(item_frame, width=30, height=5, relief="sunken")
#         c2_display.pack(side=tk.LEFT, padx=(0, 5))
#         c1_display.config(bg=hex_color)
#
#         r2 = tk.Radiobutton(item_frame, text="选项B", variable=var, value='B')
#         r2.pack(side=tk.LEFT, padx=(0, 5))
