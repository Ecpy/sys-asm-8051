import os
import shutil
from pathlib import Path

# Designer = M.liya.guangsong 2026.0805
# pip freeze > requirements.txt
# pip install -r requirements.txt
# Copyright (c) 2027 guangsong.M.liya All rights reserved.
# MIT

def exec_cmd(cmd):
    print(cmd)
    os.system(cmd)



def creat_env(version="1132"):
    env = Path(f"env{version}")
    if env.exists():
        shutil.rmtree(env, ignore_errors=True)
    exec_cmd(f"C:/APP/PY{version}/python.exe -m venv {env}")
    exec_cmd(f"{env}\\Scripts\\activate")
    exec_cmd(f"{env}\\Scripts\\python.exe -m pip install --upgrade pip")
    exec_cmd(f"{env}\\Scripts\\python.exe -m pip install -r requirements{version}.txt")
    exec_cmd(f"{env}\\Scripts\\python.exe -m pip list")

if __name__ == "__main__":
    creat_env("1164")
