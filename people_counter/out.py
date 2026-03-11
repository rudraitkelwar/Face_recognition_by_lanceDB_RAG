import docx
import cv2
from PIL import Image
import numpy as np
from tensorflow.keras.preprocessing import image
import os
import mammoth
import docx

from IPython.display import Image, display

import docx
def prediction(img,a,b):
    from tensorflow.keras.models import load_model
    saved_model=load_model('vggclf.h5')
    output=saved_model.predict(img)
    if output[0][0]>output[0][1]:
        print('men')
        mydoc.add_heading('MEN', 3)
        a[0]+=1
    else:
        print('women')
        mydoc.add_heading('WOMEN', 3)
        a[1]+=1

    #for age detection

    saved_model1=load_model('age_vggclf.h5')
    output1=saved_model1.predict(img)
    max=np.argmax(output1)
    if max==0:
        print('1-30')    
        mydoc.add_heading('1-30', 3)
        b[0]+=1
    elif max==1:
        print('31-60')    
        mydoc.add_heading('31-60', 3)
        b[1]+=1
    elif max==2:
        print('60+')
        mydoc.add_heading('60+', 3)
        b[2]+=1



path1=(r"C:\Users\RUDRA\Desktop\study material\SEM 7\PROJECT\ph")
listing = os.listdir(path1) 
mydoc = docx.Document()
a=[0,0]
b=[0,0,0]
i=0

for file in listing:
    img=image.load_img("C:\\Users\\RUDRA\\Desktop\\study material\\SEM 7\\PROJECT\\ph\\" + file,target_size=(224,224))
    img=np.asarray(img)
    img=np.expand_dims(img,axis=0)
    print("image is ",file)
    test=Image("C:\\Users\\RUDRA\\Desktop\\study material\\SEM 7\\PROJECT\\ph\\" + file)
    #display(test)
    prediction(img,a,b)
    mydoc.add_picture("C:\\Users\\RUDRA\\Desktop\\study material\\SEM 7\\PROJECT\\ph\\" + file,width=docx.shared.Inches
                     (3),height=docx.shared.Inches(3))
    if(i==len(listing)-1):
        mydoc.add_heading('MEN ARE -'+str(a[0]), 3)
        mydoc.add_heading('WOMEN ARE -'+str(a[1]), 3)
        mydoc.add_heading('PEOPLE WITH AGE 1-30 ARE -'+str(b[0]), 3)
        mydoc.add_heading('PEOPLE WITH AGE 31-60 ARE -'+str(b[1]), 3)
        mydoc.add_heading('PEOPLE WITH AGE 60+ ARE -'+str(b[2]), 3)

    mydoc.save("rudra.docx")
    i+=1

f = open("rudra.docx", "rb") 
b=open(r"C:\Users\RUDRA\Desktop\study material\SEM 7\PROJECT\MAIN_MODULE\angel\templates\disp.html",'wb')
result = mammoth.convert_to_html(f)
b.write(result.value.encode('utf8'))
f.close()
b.close()
