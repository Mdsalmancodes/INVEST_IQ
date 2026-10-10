from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
print(f"Total slides: {len(prs.slides)}")

for idx, slide in enumerate(prs.slides):
    title_text = ""
    for s in slide.shapes:
        if s.has_text_frame:
            for p in s.text_frame.paragraphs:
                if p.text.strip():
                    title_text = p.text.strip()
                    break
            if title_text:
                break
    print(f"Slide {idx+1}: {title_text}")

slide15 = prs.slides[14]
print("\n--- SLIDE 15 SHAPES ---")
for idx, shape in enumerate(slide15.shapes):
    text_content = []
    if shape.has_text_frame:
        for p in shape.text_frame.paragraphs:
            if p.text.strip():
                text_content.append(p.text.strip())
    text_summary = " | ".join(text_content) if text_content else "(no text)"
    shape_type = shape.shape_type
    print(f"Shape {idx}: name='{shape.name}', type={shape_type}, left={shape.left}, top={shape.top}, width={shape.width}, height={shape.height}")
    if text_content:
        print(f"   Text: {text_summary}")
