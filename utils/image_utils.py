"""
图片相关操作
"""
import base64
import io

import numpy as np
from PIL import Image, ImageDraw
from matplotlib.path import Path


def create_polygon_mask(image_shape, polygon_points):
  """
  创建多边形掩码
  """
  height, width = image_shape[:2]

  # 创建坐标网格
  x, y = np.meshgrid(np.arange(width), np.arange(height))
  x, y = x.flatten(), y.flatten()
  points = np.vstack((x, y)).T

  # 创建路径并检查点是否在多边形内
  poly_path = Path(polygon_points)
  mask = poly_path.contains_points(points)
  mask = mask.reshape(height, width)

  return mask

def extract_polygon_roi(cmyk_array, polygon_points) -> Image:
  """
  使用多边形掩码提取ROI区域
  """
  mask = create_polygon_mask(cmyk_array.shape, polygon_points)

  # 提取掩码区域内的像素
  roi_pixels = cmyk_array[mask]

  # 获取掩码的边界框
  y_coords, x_coords = np.where(mask)
  if len(x_coords) == 0 or len(y_coords) == 0:
    raise ValueError("多边形区域内没有像素点")

  x_min, x_max = np.min(x_coords), np.max(x_coords)
  y_min, y_max = np.min(y_coords), np.max(y_coords)

  # 创建带掩码的ROI数组
  roi_with_mask = {
    'pixels': roi_pixels,
    'mask': mask,
    'bbox': (x_min, y_min, x_max - x_min + 1, y_max - y_min + 1),
    'coord': (x_coords, y_coords)
  }

  return roi_with_mask


def modify_selected_clusters(
    cmyk_array, roi_data, label_map, cluster_idx, new_color):
  """
  修改符合条件的聚类颜色
  """
  modified_array = cmyk_array.copy()
  x_coords, y_coords = roi_data['coord']

  # 获取ROI区域内的标签
  roi_labels = label_map[y_coords, x_coords]

  # 找到该聚类的像素
  cluster_pixel_indices = np.where(roi_labels == cluster_idx)[0]

  if len(cluster_pixel_indices) > 0:
    # 应用颜色修改
    # new_color = [40 * 2.55, 0, 0, 100 * 2.55]

    # 更新这些像素的颜色
    for idx in cluster_pixel_indices:
      y, x = y_coords[idx], x_coords[idx]
      modified_array[y, x] = new_color

  return modified_array


def image_to_base64(image: Image):
  """
  图片转base64
  :param image: 图片
  :return:
  """
  fmt = 'png'
  if 'CMYK' == image.mode:
    fmt = 'jpeg'

  buffer = io.BytesIO()
  image.save(buffer, format=fmt)
  return base64.b64encode(buffer.getvalue()).decode('utf-8')


def cmyk_polygon(cmyk_image: Image, polygon_points) -> Image:
  """
  处理CMYK图像并进行多边形裁剪

  参数:
  cmyk_image: 图像
  polygon_points: 多边形顶点列表

  返回:
  cropped_image: 裁剪后的图像数组
  """
  # 1. 转换为numpy数组
  cmyk_array = np.array(cmyk_image)
  return crop_by_polygon(cmyk_array, polygon_points)



def crop_by_polygon(img_array, polygon_points) -> Image:
  """
  使用多边形裁剪图像

  参数:
  img_array: numpy数组形式的图像 (H, W, C)
  polygon_points: 多边形顶点列表 [(x1, y1), (x2, y2), ...]

  返回:
  cropped_image: 裁剪后的图像数组
  mask: 使用的掩码
  """
  # 获取图像尺寸
  height, width, alpha = img_array.shape[:3]

  # 创建掩膜图像（单通道，黑色背景）
  mask = Image.new('L', (width, height), 0)

  # 在多边形区域内绘制白色（255）
  draw = ImageDraw.Draw(mask)
  draw.polygon(polygon_points, fill=255)
  mask_array = np.array(mask)

  # 应用掩膜：将多边形外的区域设为透明
  img_array[mask_array == 0] = [0, 0, 0, 0]  # 设置为完全透明

  # 转换回PIL图像
  result = Image.fromarray(img_array, 'CMYK')

  # 裁剪到边界
  coords = np.array(polygon_points)
  min_x, min_y = coords.min(axis=0)
  max_x, max_y = coords.max(axis=0)

  return result.crop((min_x, min_y, max_x, max_y))


def change_cluster_color(roi, labels, cluster_idx, target_color):
  """修改指定聚类的颜色"""
  # 重塑标签以匹配ROI形状
  label_mask = labels.reshape(roi.shape[0], roi.shape[1])

  # 创建ROI的副本
  modified_roi = roi.copy()

  # 将指定聚类的像素颜色改为目标颜色
  modified_roi[label_mask == cluster_idx] = target_color

  # (c, m, y, k) -> (0, 0, 0, k)

  return modified_roi


def change_cmyk_color(roi: Image, labels, cluster_idx):
  """修改指定聚类的颜色"""
  # 分离通道
  c, m, y, k = roi.split()
  c_array = np.array(c)
  m_array = np.array(m)
  y_array = np.array(y)
  k_array = np.array(k)

  # 重塑标签以匹配ROI形状
  height, width = roi.size[1], roi.size[0]
  label_mask = labels.reshape(height, width)

  # (c, m, y, k) -> (0, 0, 0, k)
  # modified_roi[label_mask == cluster_idx, :3] = 0
  c_array[label_mask == cluster_idx] = 40 * 2.55
  m_array[label_mask == cluster_idx] = 0
  y_array[label_mask == cluster_idx] = 0
  k_array[label_mask == cluster_idx] = 100 * 2.55
  # modified_roi[label_mask == cluster_idx] = (0, 100, 100, 10)

  # 重新创建图像
  c_modified = Image.fromarray(c_array.astype(np.uint8))
  m_modified = Image.fromarray(m_array.astype(np.uint8))
  y_modified = Image.fromarray(y_array.astype(np.uint8))
  k_modified = Image.fromarray(k_array.astype(np.uint8))

  return Image.merge('CMYK', (c_modified, m_modified, y_modified, k_modified))


def change_cmyk_color22(roi, labels, cluster_idx):
  """修改指定聚类的颜色"""
  # 重塑标签以匹配ROI形状
  label_mask = labels.reshape(roi.shape[0], roi.shape[1])

  # 创建ROI的副本
  modified_roi = roi.copy()

  # (c, m, y, k) -> (0, 0, 0, k)
  # modified_roi[label_mask == cluster_idx, :3] = 0
  modified_roi[label_mask == cluster_idx, 0] = 40 * 2.55
  modified_roi[label_mask == cluster_idx, 1] = 0
  modified_roi[label_mask == cluster_idx, 2] = 0
  modified_roi[label_mask == cluster_idx, 3] = 100 * 2.55
  # modified_roi[label_mask == cluster_idx] = (0, 100, 100, 10)

  return modified_roi
  # return Image.fromarray(modified_roi, 'CMYK')

def convert_2_bytes(image, format='TIFF', preserve_metadata=True, **save_kwargs):
  """
  保持CMYK模式转换为bytes（用于印刷流程）

  注意：只有TIFF、JPEG等少数格式支持CMYK
  """
  if image.mode != 'CMYK':
    raise ValueError("输入图像必须是CMYK模式")

  if format not in ['TIFF', 'JPEG', 'PNG']:
    raise ValueError(f"格式 {format} 不支持CMYK模式")

  # 保存元数据
  save_args = save_kwargs.copy()

  if preserve_metadata and hasattr(image, 'info'):
    # 保留重要的元数据
    for key in ['exif', 'icc_profile', 'dpi']:
      if key in image.info:
        save_args[key] = image.info[key]

  img_byte_arr = io.BytesIO()
  image.save(img_byte_arr, format=format, **save_args)
  img_byte_arr.seek(0)
  return img_byte_arr.getvalue()
