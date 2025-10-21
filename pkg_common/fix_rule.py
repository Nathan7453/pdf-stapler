from collections import OrderedDict

import rule_engine
import numpy as np


# 规则
class FixRuleFilter:
  def __init__(self):
    pass


def fix_rule_filter(cmyk, fix_rules: list):
  """
  条件规则过滤处理
  :param cmyk: CMYK颜色
  :param fix_rules:
  :return:
  """
  cmyk = np.array(cmyk) / 255

  data = {
    'c': float(cmyk[0]),
    'm': float(cmyk[1]),
    'y': float(cmyk[2]),
    'k': float(cmyk[3])
  }

  for item in fix_rules:
    result = rule_engine.Rule(item).evaluate(data)
    if result:
      if type(result) == OrderedDict:
        print('OrderedDict: ', result)
        tmp = [
          float(result.c) if 'c' in result else 0,
          float(result.m) if 'm' in result else 0,
          float(result.y) if 'y' in result else 0,
          float(result.k) if 'k' in result else 0
        ]
        return np.array(tmp) * 255
      elif type(result) == tuple:
        print('tuple: ', result)
        tmp = [
          float(result[0]),
          float(result[1]),
          float(result[2]),
          float(result[3])
        ]
        return np.array(tmp) * 255

  return None


if __name__ == '__main__':
  # rule = rule_engine.Rule('k > 0.6 ? [40, 0, 0, 100] : null')
  # print(rule.evaluate({'k': 0.1}))
  # rule = rule_engine.Rule('k > 0.6 ? {c} : null')
  # print(rule.evaluate({'k': 0.1}))
  arr = np.array([0.1, 0.2, 0.3, 0.4])
  print(arr * 255)
