# import os
# import tkinter as tk
# from tkinter import ttk, filedialog, messagebox
#
# from pkg_common.pdf_doc import PDFDoc
# from pkg_common.xobject_handler import XObjectHandlerThread
# from pkg_ui.image_toplevel import ImageToplevel
# # from pdf_doc import PDFDoc
# from utils.log_utils import log
# from utils.pdf_obj_format_utils import simple_obj
# # from xobject_handler import XObjectHandlerThread
# # from image_toplevel import ImageToplevel
#
# APP_VERSION = '1.0.0'
# TOOL_TITLE = 'PDF 编辑辅助助手'
#
#
# class PDFEditorApp:
#   def __init__(self, root: tk.Tk):
#     # 窗口属性
#     self.root = None
#     self.main_frame = None
#     self.save_button = None
#     self.page_var = None
#     self.page_combo = None
#     self.file_menu = None
#     self.tk_img = None
#     self.show_about = None
#     self.status_var = None
#     self.notebook = None
#     self.page_box_table = None
#     self.page_res_table = None
#     self.page_font_table = None
#     self.page_image_table = None
#     self.tmp_image = None
#
#     # 初始化变量
#     self.doc: PDFDoc | None = None
#     self.current_page: int = 0
#     self.page_count: int = 0
#     self.zoom = 1.0
#     self.selected_item = None
#     self.page_xref_pno_map = {}
#
#     # 创建主界面布局
#     self._windows_root(root)
#     self.create_widgets()
#     self.setup_menu()
#
#   def _windows_root(self, root: tk.Tk):
#     """
#     窗口及主要面板
#     :param root:
#     :return:
#     """
#     self.root = root
#     self.root.title(TOOL_TITLE)
#     self.root.geometry("1200x800")
#     self.root.minsize(1000, 700)
#     self.root.iconbitmap("./logo.ico")
#
#   def _frame_left(self):
#     # 左侧控制面板
#     control_frame = ttk.LabelFrame(self.main_frame, text="控制面板", width=400)
#     control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
#
#     # 文件操作按钮
#     file_frame = ttk.Frame(control_frame)
#     file_frame.pack(fill=tk.X, pady=(0, 10))
#
#     ttk.Button(file_frame, text="打开PDF", command=self.open_pdf).pack(
#         side=tk.LEFT, fill=tk.X, padx=(0, 5))
#     ttk.Button(file_frame, text="保存PDF", command=self.save_pdf,
#                state=tk.DISABLED).pack(side=tk.LEFT, fill=tk.X)
#     self.save_button = ttk.Button(
#         file_frame, text="另存为", command=self.save_as_pdf, state=tk.DISABLED)
#     self.save_button.pack(side=tk.LEFT, fill=tk.X, padx=(5, 0))
#
#     # 页面导航
#     nav_frame = ttk.Frame(control_frame)
#     nav_frame.pack(fill=tk.X, pady=(10, 0))
#
#     ttk.Label(nav_frame, text="页面导航:").pack(side=tk.LEFT)
#     self.page_var = tk.StringVar()
#     self.page_combo = ttk.Combobox(nav_frame, textvariable=self.page_var,
#                                    state="readonly", width=8)
#     self.page_combo.pack(side=tk.LEFT, padx=(5, 0))
#     self.page_combo.bind("<<ComboboxSelected>>", self.change_page)
#
#     ttk.Button(nav_frame, text="◀", width=3, command=self.prev_page).pack(
#         side=tk.LEFT, padx=(10, 2))
#     ttk.Button(nav_frame, text="▶", width=3, command=self.next_page).pack(
#         side=tk.LEFT, padx=(2, 0))
#
#     # 缩放控制
#     zoom_frame = ttk.Frame(control_frame)
#     zoom_frame.pack(fill=tk.X, pady=(5, 5))
#
#     ttk.Label(zoom_frame, text="页面缩放:").pack(side=tk.LEFT)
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
#     # 文档页面树形框
#     xobject_frame = ttk.Frame(control_frame)
#     xobject_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
#     self.xobject_tree = ttk.Treeview(xobject_frame)
#     self.xobject_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
#     self.xobject_tree.heading('#0', text='文档页面对象树结构', anchor=tk.W)
#
#     self.xobject_tree.bind("<<TreeviewSelect>>", self.xobject_click)
#
#     # 页面资源概览
#     self.notebook = ttk.Notebook(control_frame)
#     self.notebook.pack(fill=tk.BOTH, expand=True)
#     self._page_data_abstract()
#
#   def __notebook_item(self, title: str, columns: list):
#     """
#     构建notebook子项
#     :param columns:
#     :return:
#     """
#     frame = ttk.Frame(self.notebook)
#     labels = [lb['label'] for lb in columns]
#     tv = ttk.Treeview(
#         frame,  # 父容器
#         height=10,  # 表格显示的行数,height行
#         columns=labels,  # 显示的列
#         show='headings',  # 隐藏首列
#     )
#     for lb in labels:
#       tv.heading(lb, text=lb)
#
#     for col in columns:
#       w = col['width']
#       tv.column(col['label'], width=w, minwidth=w, anchor=tk.S)
#
#     tv.pack(fill=tk.BOTH, expand=True)
#     frame.pack(fill=tk.BOTH, expand=True)
#     self.notebook.add(frame, text=title)
#
#     return tv
#
#   def _page_data_abstract(self):
#     """
#     页面数据概览（源数据）
#     :return:
#     """
#     #############################################################
#     self.page_box_table = self.__notebook_item('页面框区域', columns=[
#       {'label': '区域', 'width': 100},
#       {'label': '数据', 'width': 200},
#     ])
#
#     self.page_res_table = self.__notebook_item('页面资源', columns=[
#       {'label': '资源', 'width': 100},
#       {'label': '数据', 'width': 200},
#     ])
#
#     self.page_font_table = self.__notebook_item('页面字体', columns=[
#       {'label': '引用名', 'width': 50},
#       {'label': '字体', 'width': 100},
#       {'label': '编码', 'width': 100},
#       {'label': 'xref', 'width': 50},
#     ])
#
#     self.page_image_table = self.__notebook_item('页面图片', columns=[
#       {'label': '引用名', 'width': 50},
#       {'label': '解压', 'width': 100},
#       {'label': '色彩', 'width': 100},
#       {'label': '宽x高', 'width': 100},
#       {'label': 'xref', 'width': 50},
#     ])
#
#     # 右键
#     self.img_popup_menu = tk.Menu(self.page_image_table, tearoff=0)
#     self.img_popup_menu.add_command(label='查看数据', command=self.view_image)
#     self.page_image_table.bind('<Button-3>', self._show_pop_menu)
#     #############################################################
#
#   def _show_pop_menu(self, event):
#     try:
#       self.img_popup_menu.selection = self.page_image_table.set(
#           self.page_image_table.identify_row(event.y))
#       self.img_popup_menu.post(event.x_root, event.y_root)
#     finally:
#       self.img_popup_menu.grab_release()
#
#   def _frame_right(self):
#     # 右侧显示区域
#     display_frame = ttk.Frame(self.main_frame)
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
#     self.canvas.configure(yscrollcommand=sby.set, xscrollcommand=sbx.set)
#     sby.config(command=self.canvas.yview)
#     sbx.config(command=self.canvas.xview)
#
#     display_frame.bind("<Configure>", self._canvas_roll)
#
#   def _canvas_roll(self, event):
#     self.canvas.configure(scrollregion=self.canvas.bbox('all'))
#
#   def _frame_bottom(self):
#     # 状态栏
#     self.status_var = tk.StringVar()
#     self.status_var.set("就绪")
#     status_bar = ttk.Label(self.root, textvariable=self.status_var,
#                            relief=tk.SUNKEN, anchor=tk.W)
#     status_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=(0, 10))
#
#   def create_widgets(self):
#     # 创建主框架
#     self.main_frame = ttk.Frame(self.root)
#     self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
#
#     # 各个面板信息
#     self._frame_left()
#     self._frame_right()
#     self._frame_bottom()
#
#   def setup_menu(self):
#     menu_bar = tk.Menu(self.root)
#
#     # 文件菜单
#     file_menu = tk.Menu(menu_bar, tearoff=0)
#     file_menu.add_command(label="打开", command=self.open_pdf)
#     file_menu.add_command(label="保存", command=self.save_pdf,
#                           state=tk.DISABLED)
#     file_menu.add_command(label="另存为", command=self.save_as_pdf,
#                           state=tk.DISABLED)
#     file_menu.add_separator()
#     file_menu.add_command(label="退出", command=self.root.quit)
#     menu_bar.add_cascade(label="文件", menu=file_menu)
#
#     # 编辑菜单
#     edit_menu = tk.Menu(menu_bar, tearoff=0)
#     edit_menu.add_command(label="撤销", state=tk.DISABLED)
#     edit_menu.add_command(label="重做", state=tk.DISABLED)
#     menu_bar.add_cascade(label="编辑", menu=edit_menu)
#
#     # 视图菜单
#     view_menu = tk.Menu(menu_bar, tearoff=0)
#     view_menu.add_command(label="放大", command=lambda: self.change_zoom(1.25))
#     view_menu.add_command(label="缩小", command=lambda: self.change_zoom(0.8))
#     view_menu.add_command(label="重置缩放",
#                           command=lambda: self.change_zoom(1.0))
#     menu_bar.add_cascade(label="视图", menu=view_menu)
#
#     # 帮助菜单
#     help_menu = tk.Menu(menu_bar, tearoff=0)
#     help_menu.add_command(label="关于", command=self.show_about)
#     menu_bar.add_cascade(label="帮助", menu=help_menu)
#
#     self.root.config(menu=menu_bar)
#
#     # 保存菜单引用
#     self.file_menu = file_menu
#
#   def open_pdf(self):
#     file_path = filedialog.askopenfilename(
#         filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
#     )
#     if not file_path:
#       return
#
#     try:
#       if self.doc:
#         self._clear_treeview(self.xobject_tree)  # 对象树清空
#         self.doc.close()
#
#       self.doc = PDFDoc(file_path)
#       self.page_count = self.doc.page_count()
#
#       self.current_page = 0
#       self.selected_item = None
#
#       # 更新UI状态
#       self.save_button.config(state=tk.NORMAL)
#       self.file_menu.entryconfig("保存", state=tk.NORMAL)
#       self.file_menu.entryconfig("另存为", state=tk.NORMAL)
#
#       # 页面对象
#       self._init_page_treeview()
#
#       # 页面显示
#       self.show_page()
#       self.status_var.set(f"已打开: {os.path.basename(file_path)}")
#
#     except Exception as e:
#       log.exception(e)
#       messagebox.showerror("错误", f"无法打开PDF文件:\n{str(e)}")
#
#   def _init_page_treeview(self):
#     """
#     对象树初始化
#     :return:
#     """
#     self.page_xref_pno_map = {}
#     for pno in range(self.page_count):
#       xref = self.doc.get_page(pno).xref
#       self.page_xref_pno_map[xref] = pno
#       self.xobject_tree.insert(
#           '', tk.END, tags='Page', text=f'[P]第{pno + 1}页({xref})',
#           values=xref, iid=xref, open=False)
#
#       # 页面内容对象处理
#       xrefs = self.doc.get_page_contents(pno)
#       for xr in xrefs:
#         self.xobject_tree.insert(
#             xref, tk.END, tags='Content', text=f'[C]页面内容({xr})',
#             values=[xref, xr], iid=xr, open=False)
#
#       # 数据提取
#       XObjectHandlerThread(self.doc, pno, xref).start()
#
#   def _page_image_data(self, xref):
#     """
#     页面图像资源列表
#     【
#     entry = (
#               xref,
#               gen,
#               mupdf.pdf_to_int(width),
#               mupdf.pdf_to_int(height),
#               mupdf.pdf_to_int(bpc),
#               JM_EscapeStrFromStr(mupdf.pdf_to_name(cs)),
#               JM_EscapeStrFromStr(mupdf.pdf_to_name(altcs)),
#               JM_EscapeStrFromStr(mupdf.pdf_to_name(refname)),
#               JM_EscapeStrFromStr(mupdf.pdf_to_name(filter_)),
#               stream_xref,
#               )
#     】
#     :param xref:
#     :return:
#     """
#     self._clear_treeview(self.page_image_table)
#     images = self.doc.get_page_images(self.page_xref_pno_map[xref], True)
#     for img in images:
#       self.page_image_table.insert(
#           '', tk.END,
#           values=[img[7], img[8], img[5], f'{img[2]}x{img[3]}',
#                   f'{xref}|{img[0]}'])
#     log.info(f"页面[{xref}]图像信息提取完成: {len(images)}")
#
#   def _page_font_data(self, xref):
#     """
#     页面字体资源列表
#     【
#     entry = (
#                 xref,
#                 ext,
#                 mupdf.pdf_to_name(subtype),
#                 JM_EscapeStrFromStr(mupdf.pdf_to_name(name)),
#                 mupdf.pdf_to_name(refname),
#                 mupdf.pdf_to_name(encoding),
#                 stream_xref,
#                 )
#     】
#     :param xref:
#     :return:
#     """
#     self._clear_treeview(self.page_font_table)
#     fonts = self.doc.get_page_fonts(self.page_xref_pno_map[xref], True)
#     for font in fonts:
#       self.page_font_table.insert(
#           '', tk.END, values=[font[4], font[3], font[5], font[0]])
#     log.info(f"页面[{xref}]字体信息提取完成: {len(fonts)}")
#
#   def _page_resource_data(self, xref):
#     """
#     页面资源数据
#     :param xref:
#     :return:
#     """
#     self._clear_treeview(self.page_res_table)
#     for key in ['ColorSpace', 'ExtGState', 'ProcSet', 'Properties', 'Shading']:
#       data = self.doc.xref_get_key(xref, f'Resources/{key}')
#       if 'null' != data[1]:
#         self.page_res_table.insert(
#             '', tk.END, values=[key, simple_obj(data[0], data[1])])
#     log.info(f"页面[{xref}]资源信息提取完成")
#
#   def _page_box_data(self, xref):
#     """
#     页面边框信息
#     /MediaBox 媒体框
#     /CropBox 裁剪框
#     /BleedBox 出血框
#     /TrimBox 成品框
#     /ArtBox 艺术框
#     :param xref:
#     :return:
#     """
#     self._clear_treeview(self.page_box_table)
#     for key in ['MediaBox', 'CropBox', 'BleedBox', 'TrimBox', 'ArtBox']:
#       data = self.doc.xref_get_key(xref, key)
#       if 'null' != data[1]:
#         self.page_box_table.insert(
#             '', tk.END, values=[key, simple_obj(data[0], data[1])])
#     log.info(f"页面[{xref}]边框信息提取完成")
#
#   @staticmethod
#   def _clear_treeview(tree):
#     """
#     页面对象树清空
#     """
#     if tree:
#       for item in tree.get_children():
#         tree.delete(item)
#
#   def xobject_click(self, event):
#     iid = self.xobject_tree.focus()
#     log.info(f'选择XObject: {iid}')
#     item_data = self.xobject_tree.item(self.xobject_tree.focus())
#     text = item_data['text']
#     tag = item_data['tags'][-1]
#     xref = item_data['values'][0]
#
#     if 'Page' == tag:
#       log.info(f"页面[{xref}]概要资源提取: {self.doc.xref_object(xref)}")
#       self._page_box_data(xref)
#       self._page_resource_data(xref)
#       self._page_font_data(xref)
#       self._page_image_data(xref)
#
#       self.current_page = self.page_xref_pno_map[xref]
#       self.show_page()
#     if 'Content' == tag:
#       pass
#
#     self.status_var.set(f"选中: {text}")
#
#   def view_image(self):
#     if self.img_popup_menu and self.img_popup_menu.selection:
#       item = self.img_popup_menu.selection
#       if item['xref']:
#         xrefs = item['xref'].split('|')
#         ocr_results = self.doc.get_image_ocr(int(xrefs[-1]))
#         ImageToplevel(self, self.doc, int(xrefs[0]), int(xrefs[-1]),
#                       ocr_results, self.root)
#
#   def save_pdf(self):
#     if not self.doc:
#       return
#
#     try:
#       # self.doc.save(self.doc.name, incremental=True,
#       #               encryption=pymupdf.PDF_ENCRYPT_KEEP)
#       # self.status_var.set(f"已保存: {os.path.basename(self.doc.name)}")
#       pass
#     except Exception as e:
#       log.exception(e)
#       messagebox.showerror("错误", f"保存PDF失败:\n{str(e)}")
#
#   def save_as_pdf(self):
#     if not self.doc:
#       return
#
#     file_path = filedialog.asksaveasfilename(
#         defaultextension=".pdf",
#         filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
#     )
#     if not file_path:
#       return
#
#     try:
#       self.doc.save_2_new(file_path)
#       self.status_var.set(f"已另存为: {os.path.basename(file_path)}")
#     except Exception as e:
#       log.exception(e)
#       messagebox.showerror("错误", f"保存PDF失败:\n{str(e)}")
#
#   def change_page(self, event=None):
#     if not self.doc:
#       return
#
#     self.current_page = self.page_combo.current()
#     self.show_page()
#
#   def prev_page(self):
#     if self.current_page > 0:
#       self.current_page -= 1
#       self.page_combo.current(self.current_page)
#       self.show_page()
#
#   def next_page(self):
#     if self.current_page < self.page_count - 1:
#       self.current_page += 1
#       self.page_combo.current(self.current_page)
#       self.show_page()
#
#   def change_zoom(self, factor):
#     self.zoom *= factor
#     self.show_page()
#
#   def show_page(self):
#     """
#     画布中显示PDF内容
#     :return:
#     """
#     if not self.doc:
#       return
#
#     self.canvas.delete("all")
#     w, h, img = self.doc.page_2_pil_image(self.current_page, self.zoom)
#     self.tk_img = img
#
#     # 在画布上显示图像
#     self.canvas.config(width=w, height=h, scrollregion=self.canvas.bbox('all'))
#     self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_img)
#
#   @staticmethod
#   def show_about():
#     about_text = (
#       f"{TOOL_TITLE}\n\n"
#       f"版本: {APP_VERSION}\n"
#       "作者: Nathan\n\n"
#       "PDF编辑辅助工具。"
#     )
#     messagebox.showinfo("关于", about_text)
#
#   def run(self):
#     log.info(">>> APP启动 <<<")
#     self.root.mainloop()
#
#
# if __name__ == "__main__":
#   app = PDFEditorApp(tk.Tk())
#   app.run()
