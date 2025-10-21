# """
# 颜色快选择
# """
# import tkinter as tk
# from tkinter import ttk
#
# from utils.log_utils import log
# from utils.color_utils import cmyk_2_rgb_hex
#
# TOPLEVEL_TITLE = '选择字体颜色渲染'
#
#
# class TextColorToplevel(tk.Toplevel):
#   def __init__(self, parent, master):
#     tk.Toplevel.__init__(self, master)
#
#     self.parent = parent
#
#     # 窗口绘制
#     self.win_w = None
#     self.win_h = None
#     self._init_root()
#
#     self._draw_cluster_options()
#
#   def _init_root(self):
#     self.title(TOPLEVEL_TITLE)
#
#     # 将窗口放置在屏幕正中央
#     screen_w = self.winfo_screenwidth()
#     screen_h = self.winfo_screenheight()
#
#     self.win_w = int(screen_w / 2)  # 300 为控制面板
#     self.win_h = int(screen_h / 2)
#     self.geometry(f"{self.win_w}x{self.win_h}")
#
#     x = (screen_w - self.win_w) // 2
#     y = (screen_h - self.win_h) // 2
#     self.geometry('+{}+{}'.format(x, y))
#
#     # 创建主框架
#     sb = tk.Scrollbar(self, orient=tk.VERTICAL)
#     sb.pack(side=tk.RIGHT, fill=tk.Y)
#
#     # 创建列表框控件,并添加两个滚动条（分别在垂直和水平方向），使用 set() 进行设置
#     canvas = tk.Canvas(self, yscrollcommand=sb.set)
#     sb.config(command=canvas.yview) # 使用 command 关联控件的 yview、xview方法
#     canvas.pack(fill=tk.BOTH, expand=True)
#
#     # self.main_frame = tk.Listbox(self, yscrollcommand=sb.set)
#     # self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
#
#     # Add Frame Inside Canvas
#     self.main_frame = ttk.Frame(canvas)
#     canvas.create_window((0, 0), window=self.main_frame, anchor="nw")
#
#     # Bind Scroll Events
#     def on_frame_configure(event):
#       canvas.configure(scrollregion=canvas.bbox("all"))
#
#     self.main_frame.bind("<Configure>", on_frame_configure)
#
#
#   def _draw_cluster_options(self):
#     """
#     绘制OCR聚类选择项
#     :return:
#     """
#
#     def change_color(selected):
#       log.info('>>>> ' + selected.get())
#       pass
#
#     if self.parent.ocr_results:
#       for idx, item in enumerate(self.parent.ocr_results):
#         item_frame = ttk.LabelFrame(
#             self.main_frame, text=item['text'], height=30)
#         item_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=(0, 10))
#
#         # 聚类颜色
#         centers = item['centers']
#
#         # CMYK转换为RGB
#         c, m, y, k = centers[0]
#         cmyk_format = '%.2f,%.2f,%.2f,%.2f' % (c, m, y, k)
#
#         # 颜色显示区域
#         c1_display = tk.Label(item_frame, width=2, height=2, relief="sunken")
#         c1_display.pack(side=tk.LEFT, padx=(0, 5))
#         c1_display.config(bg=cmyk_2_rgb_hex(c * 100, m * 100, y * 100, k * 100))
#
#         var = tk.StringVar()  # 存储选择项
#         r1 = tk.Radiobutton(
#             item_frame, text=cmyk_format, variable=var, value=f'{idx}_1',
#             command=lambda: change_color(var))
#         r1.pack(side=tk.LEFT, padx=(0, 5))
#
#         # 转换为RGB
#         c, m, y, k = centers[1]
#         cmyk_format = '%.2f,%.2f,%.2f,%.2f' % (c, m, y, k)
#
#         # 颜色显示区域
#         c2_display = tk.Label(item_frame, width=2, height=2, relief="sunken")
#         c2_display.pack(side=tk.LEFT, padx=(0, 5))
#         c1_display.config(bg=cmyk_2_rgb_hex(c * 100, m * 100, y * 100, k * 100))
#
#         r2 = tk.Radiobutton(
#             item_frame, text=cmyk_format, variable=var, value=f'{idx}_2',
#             command=lambda: change_color(var))
#         r2.pack(side=tk.LEFT, padx=(0, 5))
#
#         r3 = tk.Radiobutton(
#             item_frame, text='不做修改', variable=var, value=f'{idx}_3',
#             command=lambda: change_color(var))
#         r3.pack(side=tk.LEFT, padx=(0, 5))
