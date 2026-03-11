import os
import lancedb
import re
import pickle
import requests
import zipfile
from pathlib import Path
import glob
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

import os
import cv2
import torch
from facenet_pytorch import InceptionResnetV1, MTCNN
from tqdm import tqdm
from types import MethodType
import matplotlib.pyplot as plt


import pyarrow.compute as pc
import lance
from lancedb.embeddings import with_embeddings

BASE_DIR = "/home/user/project/Original_Images/Original_Images"  # this is the base path where all our nested images reside
ALL_IMAGES = list(glob.glob(BASE_DIR + "/**/*.jpg", recursive=True))

#print(ALL_IMAGES)
df = pd.DataFrame({"img_path": ALL_IMAGES})
df["person_name"] = df["img_path"].apply(lambda x: x.split("/")[2].replace("_", " "))

# Keep Entries who has Person Name atleast twice
df = df.groupby("person_name").filter(lambda x: len(x) > 1).reset_index(drop=True)

train, test = train_test_split(df, test_size=0.18, random_state=13, stratify=df["person_name"])
train  # train is just a name for the REFERENCE images which we'll use to save in the db


### helper function
def encode_one_image(img_path):
    res = None
    img = cv2.imread(img_path)
    with torch.no_grad():
        cropped = mtcnn(img)
        if cropped is not None:
            res = resnet(torch.Tensor(cropped))[0, :].detach().cpu().numpy()
        else:
            res = (
                np.ones(512) * 9999999
            )  # for No Embeddings, put a very high high or low value so there's no match
    return res


def detect_box(self, img, save_path=None):
    # Detect faces
    batch_boxes, batch_probs, batch_points = self.detect(img, landmarks=True)
    # Select faces
    if not self.keep_all:
        batch_boxes, batch_probs, batch_points = self.select_boxes(
            batch_boxes, batch_probs, batch_points, img, method=self.selection_method
        )
    # Extract faces
    faces = self.extract(img, batch_boxes, save_path)
    return batch_boxes, faces


### load model
resnet = InceptionResnetV1(pretrained="vggface2").eval()
mtcnn = MTCNN(
    image_size=224, keep_all=True, thresholds=[0.4, 0.5, 0.5], min_face_size=60
)
mtcnn.detect_box = MethodType(detect_box, mtcnn)

def embed_func(batch):
    """
    Function to embed the whole data
    """
    return [encode_one_image(image_path) for image_path in batch]


db = lancedb.connect("/home/user/test/lancedb/data/sample-lancedb")  # Connect Local DB
if "face_embed" in db.table_names():
    table = db.open_table("face_embed")  # Open Table
else:
    # Use the train data images to save embed in the DB
    data = with_embeddings(
        embed_func, train, column="img_path", show_progress=True, batch_size=32
    )
    table = db.create_table("face_embed", data=data)  # create Table


    # SEARCH
query_img_path = (
    test["img_path"].sample(1).values[0]
)  # Get 1 Random sample image from the Test

query_vector = embed_func([query_img_path])[0]

search_results = table.search(query_vector).limit(3)


f, ax = plt.subplots(1, 2, figsize=(15, 7))

ax[0].imshow(plt.imread(query_img_path))

top_result = search_results.to_list()[0]
dist = top_result["_distance"]
res_img_path = top_result["img_path"]

ax[1].imshow(plt.imread(res_img_path))
ax[1].title.set_text(f"Best Match: {res_img_path} || DISTANCE: {round(dist, 2)}")

plt.show()

print(f"\nTop 3 Results for Query: {query_img_path}\n")
search_results.to_pandas()
