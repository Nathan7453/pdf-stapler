import importlib.metadata
import os
import shutil
import subprocess
import sys

import paddlex.utils

"""
https://zhuanlan.zhihu.com/p/14262381962

pyinstaller --onefile main.py

pyinstaller --onefile --icon=assets/app.ico main.py

pyinstaller --onefile --add-data "source_path;destination_path" main.py
pyinstaller --onefile --add-data "configs/config.json;configs" --add-data "assets/app.ico;assets" --icon=assets/app.ico main.py
"""

def check_dependencies():
  """
  检查必要的依赖是否安装
  :return:
  """
  try:
    import PyInstaller
    return True
  except ImportError:
    return False


def install_dependencies():
  """
  安装打包依赖
  :return:
  """
  print("install pyinstaller...")
  subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])


def build_executable():
  """
  构建可执行文件
  :return:
  """
  print("开始构建可执行文件...")

  # 创建构建目录
  build_dir = "build"
  dist_dir = "dist"

  if os.path.exists(build_dir):
    shutil.rmtree(build_dir)
  if os.path.exists(dist_dir):
    shutil.rmtree(dist_dir)

  pyinstaller_cmd = [
    'pyinstaller',
    '--name=pdf_stapler',
    '--onefile',
    '--console',
    '--clean',
    '--icon=../assets/logo.ico',
    '--add-data=../conf/settings.yaml;conf',
    '--add-data=../models/*;models',
    '--collect-data=paddlex', # https://www.paddleocr.ai/main/version3.x/deployment/packaging.html#_2
    '--collect-binaries=paddle',
    '../command_main.py'
  ]
  # PyInstaller配置

  user_deps = [dist.metadata["Name"] for dist in importlib.metadata.distributions()]
  deps_all = list(paddlex.utils.deps.DEP_SPECS.keys())
  deps_need = [dep for dep in user_deps if dep in deps_all]

  for dep in deps_need:
    pyinstaller_cmd += ["--copy-metadata", dep]

  try:
    subprocess.check_call(pyinstaller_cmd)
    print("构建成功！")

    # 检查生成的文件
    exe_path = os.path.join(dist_dir, "pdf_stapler.exe")
    if os.path.exists(exe_path):
      print(f"可执行文件已生成: {exe_path}")
      print(f"文件大小: {os.path.getsize(exe_path) / 1024 / 1024:.2f} MB")
    else:
      print("错误：可执行文件未生成")

  except subprocess.CalledProcessError as e:
    print(f"构建失败: {e}")


if __name__ == '__main__':
  print('start check...')
  if not check_dependencies():
    print(">>> PyInstaller未安装 <<<")
    install_dependencies()

  print('start cleaning...')

  print('start building...')
  build_executable()


