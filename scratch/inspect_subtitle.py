import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]

# Find TextBox 5 or subtitle shape
for s in slide.shapes:
    if "Comparative" in getattr(s, "text", ""):
        print("Found subtitle shape:", s.name)
        print("XML:\n", s.text_frame._txBody.xml)
