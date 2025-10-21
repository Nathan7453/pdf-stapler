import os
import sys

import yaml
import json
from pathlib import Path


def resource_path(relative_path):
  """
  获取打包后资源文件的绝对路径
  :param relative_path:
  :return:
  """

  """
    print('--- exe1 ---', os.path.dirname(os.path.abspath(__file__)))
    print('--- exe2 ---', os.path.abspath(__file__))
    print('--- exe3 ---', os.path.dirname(os.path.abspath(".")))
    print('--- exe4 ---', os.path.abspath("."))
  """
  # print(relative_path)
  if hasattr(sys, '_MEIPASS'):
    # 如果是打包后的环境
    base_path = sys._MEIPASS
  else:
    # 开发环境，直接使用当前路径
    base_path = os.path.abspath(".")
  return os.path.join(base_path, relative_path)


class ConfigLoader:
  def __init__(self, config_path):
    self.config_path = config_path or "config.yaml"
    self._config = {}
    self.load_config()

  def load_config(self):
    """加载配置文件"""
    path = Path(self.config_path)

    if path.exists():
      if path.suffix in ['.yaml', '.yml']:
        with open(path, 'r', encoding='utf-8') as f:
          self._config = yaml.safe_load(f) or {}
      elif path.suffix == '.json':
        with open(path, 'r', encoding='utf-8') as f:
          self._config = json.load(f)

    # 环境变量覆盖
    self._override_with_env_vars()

  def _override_with_env_vars(self):
    """使用环境变量覆盖配置"""
    for key, value in self._config.items():
      env_value = os.getenv(key.upper())
      if env_value is not None:
        # 简单的类型转换
        if isinstance(value, bool):
          self._config[key] = env_value.lower() in ('true', '1', 'yes')
        elif isinstance(value, int):
          self._config[key] = int(env_value)
        else:
          self._config[key] = env_value

  def get(self, key: str, default=None):
    """获取配置值"""
    return self._config.get(key, default)

  def __getattr__(self, name: str):
    """支持点号访问"""
    if name in self._config:
      return self._config[name]
    raise AttributeError(f"Config '{name}' not found")

  def get_ocr_params(self, param_names):
    """
    获取OCR配置参数
    :param param_names:
    :return:
    """
    if 'params' not in self.ocr:
      return None

    result = []
    for param in param_names:
      if self.ocr['params'][param]:
        result.append(self.ocr['params'][param])
    return result


# 工作目录是否存在配置文件
conf_path = os.path.join(os.getcwd(), "conf", "settings.yaml")
if not os.path.exists(conf_path):
  conf_path = resource_path(os.path.join("conf", "settings.yaml"))
print(f'配置文件: {conf_path}')
config = ConfigLoader(conf_path)

# # 检查默认附带数据
# det_model_dir = resource_path(os.path.join('models', 'server_det'))
# rec_model_dir = resource_path(os.path.join('models', 'server_rec'))
# print(f'det_model_dir: {det_model_dir}')
# print(f'rec_model_dir: {rec_model_dir}')
# [print(f'det: {f}') for f in os.listdir(str(det_model_dir)) if f]
# [print(f'rec: {f}') for f in os.listdir(str(rec_model_dir)) if f]
# [print(f'paddlex: {f}') for f in os.listdir(str(resource_path('.'))) if f]


if __name__ == '__main__':
  # config = ConfigLoader('../conf/settings.yaml')
  print(config.app)
  print(config.auth)
  print(config.ocr)
  print(config.ocr['type'])

  # print(config.fix_rule)
  # print(config.fix_rule['image'])
  #
  # for item in config.fix_rule['image']:
  #   print(item)
  #   result = rule_engine.Rule(item).evaluate({'c': 0, 'k': 1})
  #   if result:
  #     print(type(result))
  #     if type(result) == OrderedDict:
  #       print('OrderedDict: ', result)
  #       print('OrderedDict: ', 'k' in result)
  #       print('OrderedDict: ', 'c' in result)
  #     elif type(result) == tuple:
  #       print('tuple: ', result)
  #     elif type(result) == str:
  #       print('str: ', result)
  #     else:
  #       print('other: ', type(result), result)
  # print(config.fix_rule['text'])
  # print(config.fix_rule['stream'])
  # print(config.logging)

