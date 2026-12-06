# -*- coding: utf-8 -*-
import subprocess

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
path = r"D:\555\household-spend\_probe\th\rJ_20230503181620_80205.rar"
out = r"D:\555\household-spend\_probe\th\rJ"
subprocess.run([exe, "x", "-y", "-o" + out, path], check=True)
