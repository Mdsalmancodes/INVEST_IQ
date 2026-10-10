from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
print(f"Total slides in presentation: {len(prs.slides)}")
for i, slide in enumerate(prs.slides):
    title = "NO_TITLE"
    for s in slide.shapes:
        if s.name == 'TextBox 3' or s.name == 'Title 1' or (s.has_text_frame and 'Architecture' in s.text_frame.text):
            title = s.text_frame.text.replace('\n', ' ')[:40]
            break
        elif s.has_text_frame and s.text_frame.text.strip():
            if not title or title == "NO_TITLE":
                title = s.text_frame.text.replace('\n', ' ')[:40]
    print(f"Slide {i+1}: {title}")
