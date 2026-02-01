import os
import sys
from pathlib import Path
import json
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import winsound
import time

#getting locations
script_path = os.path.abspath(__file__)
main = os.path.dirname(script_path)
home = str(Path.home())
python_file = sys.executable
main_destination = r'AppData\Local\Roblox\Versions'
main_destination = os.path.join(home,main_destination)
main_source = os.path.join(main,r'ClientSettings')
source = os.path.join(main_source,r'ClientAppSettings.json')
batchfile = os.path.join(main,r'run in background.bat')
batchexitfile = os.path.join(main,r'stop in background.bat')
startup = r'AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup'
batch_destination = os.path.join(home, startup)
configfile = os.path.join(main,"Config.json")
logfile = os.path.join(main,"log.txt")

def secprint(text):
    if ispy:
        print(text)
def secinput(text):
    if ispy:
        value = input(text)
        return value
    else:
        return False

#this is settings set up
def userinput():
    if not ispy:
        return False
    def yesno(prom, default):
        if prom == "y" or prom == "yes" or prom == "1":
            value = True
        elif prom == "n" or prom == "no" or prom == "0":
            value = False
        else:
            return default
        return value

    trigger_prompt = input("do you want to change the settings? y/n or 1/:").lower()
    trigger = yesno(trigger_prompt,False)
    if not trigger:
        return False
    prompt_onstartup = input("do you want the tool to work on startup? y/n or 1/: ").lower()
    onstartup = yesno(prompt_onstartup,False)
    prompt_beep = input("do you want beep sound whenever a new change happens? y/n or 1/:")
    beep_enabled = yesno(prompt_beep,True)
    try:
        delay = float(input("how much delay do you want befor copying the folder? num: "))
    except ValueError as e:
        try:
            delay = float(input("pls put number ok? num: "))
        except ValueError as e:
            secprint(f"delay value input error: {e}")
            delay = 2.0
    data = {
        "onstartup" : onstartup,
        "beep_enabled": beep_enabled,
        "delay": delay
    }
    return data

#this saves or loads the data
def Config(userinput):
    if userinput == False:
        try:
            if not Path(configfile).exists():
                with open(configfile,"w") as config:
                    default = {
                        "onstartup": False,
                        "beep_enabled": True,
                        "delay": 2.0
                    }
                    json.dump(default,config,indent= 4)
            with open(configfile, "r") as configload:
                data = json.load(configload)
                secprint(f"data is loaded successfully! data: {data}")
                writelog(f"data is loaded successfully data! data: {data}", configfile)
                return data
        except Exception as e:
            secprint(f"failed to load error: {e}")
            writelog(f"failed to load error: {e}", configfile)
    else:
        try:
            with open(configfile, "w") as config:
                secprint(userinput)
                json.dump(userinput,config, indent=4)
                secprint(f"data is saved successfully! data: {userinput}")
                writelog(f"data is saved successfully! data:{userinput}", configfile)
                return userinput
        except Exception as e:
            secprint(f"saving failed error: {e}")
            writelog(f"saving failed error: {e}", configfile)

#manages the batch file
def batchmanager():
    pythonw_file = python_file.replace("python.exe","pythonw.exe")
    script_name = Path(script_path).name
    expected_content = f"""@echo off\nstart "" "{pythonw_file}" "{script_path}"\nexit"""
    exit_content = f"""@echo off\nwmic process where "CommandLine like '%%{script_name}%%'" delete\necho background scanning is disabled\npause"""
    def batchcreator(batch,wanted_content):
        batch = str(batch)
        wanted_content = str(wanted_content)
        try:
            if Path(batch).exists():
                with open(batch, "r") as bat:
                    if wanted_content.strip() == bat.read().strip():
                        return
        except Exception as e:
            secprint(f"failed to read the bat file error: {e}")
            writelog(f"failed to read the bat file error: {e}",batch)
        try:
            with open(batch, "w") as bat:
                bat.write(wanted_content)
                secprint(f"bat files contain is updated with the right data : {wanted_content}")
                writelog(f"bat files contain is updated with the right data : {wanted_content}",batch)
        except Exception as e:
            secprint(f"failed to update the batch file error: {e}")
            writelog(f"failed to update the batch file error: {e}",batch)
    batchcreator(batchfile,expected_content)
    batchcreator(batchexitfile,exit_content)


#saves info of the operation inside the log.text
def writelog(msg, path):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    for _ in range(5): 
        try:
            with open(logfile, "a") as f:
                f.write(f"date: {timestamp}__path: {path} __ {msg}\n")
            break # Success! Exit the loop
        except PermissionError:
            time.sleep(0.5)

#manages on start up setting
class onstartup:
    def __init__(self):
        pass
    def enabled(self):
        try:
            expected_result = Path(os.path.join(batch_destination,'run in background.bat'))
            if not expected_result.exists():
                shutil.copy2(batchfile,batch_destination)
                secprint("enabling on start up successeded!")
                writelog("enabling on start up successeded!", batchfile)
        except Exception as e:
            secprint(f"failed to enable on start up changes error: {e}")
            writelog(f"failed to enable on start up changes error: {e}",batchfile)
    def disabled(self):
        try:
            toremove = os.path.join(batch_destination,'run in background.bat')
            if Path(toremove).exists():
                os.remove(toremove)
                secprint("disabling on start up successeded!")
                writelog("disabling on start up successeded!", toremove)
        except Exception as e:
            secprint(f"failed to disable on start up changes error: {e}")
            writelog(f"failed to disable on start up changes error: {e}", toremove)
    def manager(self,data):
        if data["onstartup"] == True:
            self.enabled()
        else:
            self.disabled()

#task is the main task of the script copy the folder to the roblox file
def task(distination):
    if config_data["delay"] == None:
        time.sleep(2)
    else:
        time.sleep(config_data["delay"]) #<--- here is the delay setting applied
    final_dist = os.path.join(distination,"ClientSettings")
    os.makedirs(final_dist,exist_ok=True)
    try:
        shutil.copy2(source,final_dist)
        if config_data["beep_enabled"]:
            winsound.Beep(1000, 200) 
            winsound.Beep(1500, 400)
        msg = f"copying went seccussfuly"
        secprint(msg)
        return msg
    except Exception as e:
        msg =f"copying faild error: {e}"
        if config_data["beep_enabled"]:
            winsound.Beep(300, 1000)
        secprint(msg)
        return msg

#this is the handler that handles whenever a new version apears
class robloxhandler(FileSystemEventHandler):
    def on_created(self, event):
        secprint(f"new version is created in : {event.src_path}")
        msg = task(event.src_path)
        writelog(msg ,event.src_path)
        return super().on_created(event)


#this starts the observer and stops when you write stop on the terminal
def monitor():
    myhandler = robloxhandler()
    observer = Observer()
    observer.schedule(myhandler,main_destination,recursive=False)
    observer.start()

    #the cmd for some commands from the user
    if ispy:
        while True:
            cmd = input("> ")
            if cmd == "stop": 
                break
    else:
        try:
            while True:
                time.sleep(300)
        except (KeyboardInterrupt,SystemExit):
            pass
    observer.stop()
    observer.join()

# this calls the monitor function when the script is started
if __name__ == "__main__":
    ispy = bool(sys.stdin and sys.stdin.isatty())
    secprint("now scanning the roblox folder")
    batchmanager()
    userinput_data = userinput()
    config_data = Config(userinput_data)
    startupbot = onstartup()
    startupbot.manager(config_data)
    monitor()