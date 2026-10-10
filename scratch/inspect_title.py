import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]

for s in slide.shapes:
    if "Literature" in getattr(s, "text", ""):
        print("Found title shape:", s.name)
        print("XML:\n", s.text_frame._txBody.xml)
