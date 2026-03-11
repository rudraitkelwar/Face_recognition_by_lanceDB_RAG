import os
folder_path = (r'C:\Users\RUDRA\Desktop\study material\SEM 7\PROJECT\ph')

test = os.listdir(folder_path)

for images in test:
    if images.endswith(".jpg"):
        os.remove(os.path.join(folder_path, images))