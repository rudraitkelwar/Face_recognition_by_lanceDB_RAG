from flask import Flask, render_template, Response
import subprocess
import sys
import os
app = Flask(__name__)
# app._static_folder = "templates/css"

@app.route('/')
def index():
    return render_template("layout.html")


@app.route('/run-script')
def run_script():
   result = os.system("python people_counter.py --prototxt mobilenet_ssd/MobileNetSSD_deploy.prototxt  --model mobilenet_ssd/MobileNetSSD_deploy.caffemodel --input videos/street11.mp4   --output output/output_01.avi") #change the file name here << put it inside ROOT dir
   return render_template("home.html")

@app.route('/Passto')
def Passto():
   result = os.system("python out.py ") #change the file name here << put it inside ROOT dir
   return render_template("disp.html")


@app.route('/end')
def end():
    result = os.system("python end.py ")
    return render_template("thank.html")

if __name__ == "__main__":
    app.run(debug = True)