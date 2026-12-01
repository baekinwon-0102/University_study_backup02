import cv2

img_BGR = cv2.imread('billiards_original.png')

if img_BGR is None:
    raise ValueError('Cannot read the image')

img_HSV = cv2.cvtColor(img_BGR, cv2.COLOR_BGR2HSV)

lower_yellow = (15,170,150)
upper_yellow = (30,255,255)

img_mask = cv2.inRange(img_HSV, lower_yellow, upper_yellow)
img_result = cv2.bitwise_and(img_BGR, img_BGR, mask=img_mask)

cv2.imshow('original',img_BGR)
cv2.imshow('img', img_result)
cv2.waitKey(0)
cv2.imwrite('billiards_hsv.png',img_result)
cv2.destroyAllWindows()