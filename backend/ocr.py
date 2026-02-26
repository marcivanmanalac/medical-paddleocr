import cv2
from paddleocr import PaddleOCR
import numpy as np

# We initialize PaddleOCR in english.
# use_angle_cls=True helps with rotated text
# enable_mkldnn=False prevents DoubleAttribute errors on some CPU versions
ocr = PaddleOCR(use_angle_cls=True, lang='en', enable_mkldnn=False)

def extract_text_from_image(image_path: str) -> str:
    """
    Extracts text from an image using PaddleOCR.
    """
    try:
        # PaddleOCR can take the image path directly
        result = ocr.ocr(image_path)
        
        extracted_text = []
        if isinstance(result, list) and len(result) > 0:
            res_dict = result[0]
            if isinstance(res_dict, dict) and 'rec_texts' in res_dict:
                for text in res_dict['rec_texts']:
                    extracted_text.append(text)
            else:
                 # Fallback for older paddleocr versions or different return formats
                 for line in result[0]:
                     if isinstance(line, list) and len(line) > 1 and isinstance(line[1], tuple):
                         text = line[1][0]
                         extracted_text.append(text)
                
        return "\n".join(extracted_text)
    except Exception as e:
        print(f"Error extracting text from {image_path}: {e}")
        return ""
