from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[11]

for card_idx, (t_idx, s_idx, b_idx) in enumerate([
    (11, 12, 13), # Card 1
    (15, 16, 17), # Card 2
    (19, 20, 21), # Card 3
    (23, 24, 25), # Card 4
    (27, 28, 29), # Card 5
    (31, 32, 33), # Card 6
]):
    t_shape = slide.shapes[t_idx]
    s_shape = slide.shapes[s_idx]
    b_shape = slide.shapes[b_idx]
    
    print(f"\n================ Card {card_idx+1}: {t_shape.text_frame.text} ================")
    print("Title XML:", t_shape._element.xml[:600])
    print("Subtitle text:", s_shape.text_frame.text)
    print("Subtitle XML:", s_shape._element.xml[:600])
    print("Bullets count:", len(b_shape.text_frame.paragraphs))
    for p in b_shape.text_frame.paragraphs:
        print("  Bullet:", repr(p.text))
    print("Bullets XML:", b_shape._element.xml[:800])
