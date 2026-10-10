import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

src = 'scratch/test_slide10_flow_v2.pptx'
prs = Presentation(src)
slide = prs.slides[9]

# Check shape text for Box 3 in the flow
# Let's inspect shapes on slide
for i, s in enumerate(slide.shapes):
    if s.has_text_frame and 'LSTM + ARIMA' in s.text_frame.text:
        print(f"Shape [{i}] {s.name}:")
        for p in s.text_frame.paragraphs:
            print("  ", p.text)
