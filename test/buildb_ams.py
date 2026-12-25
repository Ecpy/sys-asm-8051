from pathlib import Path
import subprocess


def buffer(cmd:str, cwd:str=None):
    print(cmd)
    popen = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, cwd=cwd)
    return iter(popen.stdout.readline, b"")

port = Path("setting")
port.mkdir(exist_ok=True, parents=True)
port = ([x.stem for x in port.glob("COM*")] or ["COM20"])[0]

if __name__ == "__main__":
    COM_BURN = port
    for line in buffer(f"python main.py test\\main.asm -o test\\main.hex"):
        print(line)
    hexfile = Path(".\\test\\main.hex").absolute() # input('bin:').strip() or 
    for line in buffer(f"stcgal -p {COM_BURN} -P stc89 -b 38400 {hexfile}"):
        print(line)