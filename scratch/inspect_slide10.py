from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[9] # Slide 10

print(f"Total shapes on Slide 10: {len(slide.shapes)}")
for i, shape in enumerate(slide.shapes):
    text = ""
    if shape.has_text_frame:
        text = " | ".join([p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip()])
    print(f"[{i}] id={shape.shape_id}, name='{shape.name}', type={shape.shape_type}, left={shape.left}, top={shape.top}, width={shape.width}, height={shape.height}, text='{text[:120]}'")
