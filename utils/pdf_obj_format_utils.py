"""
PDF中对象相关格式化操作
"""


def simple_obj(val_type: str, value: str) -> str:
  """
  数据对象简化
  <<?>> -> ?
  [?] -> ?
  :param type:
  :param value:
  :return:
  """
  match val_type:
    case 'dict':
      return value[2:-2]
    case 'array':
      return value[1:-1]
  return value
