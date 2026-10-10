import os
import pptx
import win32com.client
from PIL import Image
import numpy as np

def verify_all_slides():
    ppt_orig = os.path.abspath('INVEST_IQ_Internal_1_Presentation.pptx')
    ppt_upd = os.path.abspath('test_updated_slide5.pptx')
    
    powerpoint = win32com.client.Dispatch('PowerPoint.Application')
    pres_orig = powerpoint.Presentations.Open(ppt_orig, WithWindow=False)
    pres_upd = powerpoint.Presentations.Open(ppt_upd, WithWindow=False)
    
    assert len(pres_orig.Slides) == 17
    assert len(pres_upd.Slides) == 17
    print("Slide count: 17 in both presentations.")
    
    for i in range(1, 18):
        if i == 5:
            print(f"Slide {i}: Modified Slide (verified separately)")
            continue
        p1 = os.path.abspath(f'scratch/check_orig_{i}.png')
        p2 = os.path.abspath(f'scratch/check_upd_{i}.png')
        pres_orig.Slides(i).Export(p1, 'PNG', 960, 540)
        pres_upd.Slides(i).Export(p2, 'PNG', 960, 540)
        
        im1 = np.array(Image.open(p1))
        im2 = np.array(Image.open(p2))
        diff = np.max(np.abs(im1.astype(int) - im2.astype(int)))
        assert diff == 0, f"Slide {i} differs by max {diff}!"
        print(f"Slide {i}: Pixel diff = 0 (EXACT MATCH)")
        os.remove(p1)
        os.remove(p2)
        
    pres_orig.Close()
    pres_upd.Close()
    powerpoint.Quit()
    print("\n[CONFIRMED] ALL 16 OTHER SLIDES (INCLUDING SLIDE 4) ARE 100% UNTOUCHED AND PIXEL-IDENTICAL!")

if __name__ == "__main__":
    verify_all_slides()
