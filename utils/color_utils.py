"""
字体颜色相关操作
"""
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans

def rgb_to_cmyk(r, g, b):
  """
  参考MuPDF中的实现
  :param r:
  :param g:
  :param b:
  :return:
  """
  c = 1 - r
  m = 1 - g
  y = 1 - b
  k = min(c, min(m, y))
  c = c - k
  m = m - k
  y = y - k
  k = k
  return c, m, y, k

def cmyk_to_rgb(c, m, y, k):
  """
  CMYK转RGB
  参考MuPDF中的实现
  :param c:
  :param m:
  :param y:
  :param k:
  :return:
  """
  r = 1 - min(1, c + k)
  g = 1 - min(1, m + k)
  b = 1 - min(1, y + k)
  return r, g, b


def cmyk_2_rgb_hex(c, m, y, k) -> str:
  """
  将CMYK颜色值转换为RGB颜色值(十六进制字符串)

  参数:
  c, m, y, k: CMYK颜色分量，范围0-100

  :return:
  """
  r, g, b = cmyk_2_rgb(c, m, y, k)
  return rgb_2_hex(r, g, b)


def cmyk_2_rgb(c, m, y, k) -> tuple[int, int, int]:
  """
  将CMYK颜色值转换为RGB颜色值

  参数:
  c, m, y, k: CMYK颜色分量，范围0-100

  返回:
  r, g, b: RGB颜色分量，范围0-255
  """
  # 将CMYK从0-100范围转换为0-1范围
  c = c / 100.0
  m = m / 100.0
  y = y / 100.0
  k = k / 100.0

  # 计算RGB
  r = 255 * (1 - c) * (1 - k)
  g = 255 * (1 - m) * (1 - k)
  b = 255 * (1 - y) * (1 - k)

  return int(r), int(g), int(b)


def rgb_2_hex(r: int, g: int, b: int):
  """
  将RGB颜色值转换为十六进制格式
  :param r:
  :param g:
  :param b:
  :return:
  """
  return f"#{r:02x}{g:02x}{b:02x}"


def cluster_polygon_region(roi_data, n_clusters=2):
  """
  对多边形区域进行聚类分析
  """
  pixels = roi_data['pixels']

  # 使用K-means聚类
  kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
  labels = kmeans.fit_predict(pixels)
  centers = kmeans.cluster_centers_.astype(int)

  # 将标签映射回原始坐标
  x_coords, y_coords = roi_data['coord']
  label_map = np.full(roi_data['mask'].shape, -1, dtype=int)  # -1表示不在ROI内
  label_map[y_coords, x_coords] = labels

  return label_map, centers, kmeans

def color_clustering(image: Image, n_clusters=5):
  """
  CMYK图片色素归类
  :param image:
  :param n_clusters:
  :return:
  """
  if not image:
    return None

  cmyk_array = np.array(image)

  # 分离CMYK通道并转换为0-1范围
  c = cmyk_array[:, :, 0].astype(np.float32) / 255.0
  m = cmyk_array[:, :, 1].astype(np.float32) / 255.0
  y = cmyk_array[:, :, 2].astype(np.float32) / 255.0
  k = cmyk_array[:, :, 3].astype(np.float32) / 255.0
  cmyk_image = np.stack([c, m, y, k], axis=-1)

  # 将CMYK图像重塑为2D数组
  cmyk_pixels = cmyk_image.reshape(-1, 4)

  # 使用K-means进行聚类
  kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
  labels = kmeans.fit_predict(cmyk_pixels)

  # 获取聚类中心
  return np.round(kmeans.cluster_centers_, 3), labels

