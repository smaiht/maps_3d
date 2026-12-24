"""Карта высот 16 бит из w/relief.npy: hm.py relief.npy out.png  (высота = 40 + значение/800, строка 0 = север)"""
import sys, numpy as np, cv2, json
Z = np.load(sys.argv[1]).astype('f4'); v = np.clip(np.rint((Z-40)*800), 0, 65535).astype('u2'); print('высоты', Z.min(), Z.max(), 'обрезано', int(((Z < 40) | (Z > 121.9)).sum()))
cv2.imwrite(sys.argv[2], v[::-1], [cv2.IMWRITE_PNG_COMPRESSION, 7])
