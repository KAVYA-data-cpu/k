import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # Widescreen 16:9 format (13.333 x 7.5 inches)
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Pale Green & Agronomy Orange Palette
    COLOR_PALE_GREEN_BG = RGBColor(241, 248, 233) # #f1f8e9 Light Pale Sage BG
    COLOR_PALE_BANNER = RGBColor(46, 125, 50)      # #2e7d32 Deep Forest Green Banner
    COLOR_PRIMARY_GREEN = RGBColor(27, 94, 32)    # #1b5e20 Dark Green Title
    COLOR_ORANGE_ACCENT = RGBColor(230, 81, 0)    # #e65100 Vibrant Agronomy Orange
    COLOR_ORANGE_LIGHT = RGBColor(255, 152, 0)    # #ff9800 Bright Orange
    COLOR_ORANGE_TINT = RGBColor(255, 243, 224)   # #fff3e0 Warm Soft Orange Tint
    COLOR_TEXT_DARK = RGBColor(33, 33, 33)        # #212121 Dark Charcoal
    COLOR_TEXT_LIGHT = RGBColor(255, 255, 255)    # #ffffff Pure White
    COLOR_CARD_BG = RGBColor(255, 255, 255)       # White Card
    COLOR_CARD_BORDER = RGBColor(200, 230, 201)   # Soft Pale Green Border

    blank_layout = prs.slide_layouts[6]

    def set_slide_bg(slide, bg_color=COLOR_PALE_GREEN_BG):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = bg_color
        bg.line.color.rgb = bg_color
        return bg

    def add_header(slide, title_text, category_text="B.TECH DATA SCIENCE MAJOR PROJECT"):
        header_box = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.15)
        )
        header_box.fill.solid()
        header_box.fill.fore_color.rgb = COLOR_PALE_BANNER
        header_box.line.color.rgb = COLOR_PALE_BANNER

        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.8)
        tf.margin_top = Inches(0.18)
        
        p0 = tf.paragraphs[0]
        p0.text = category_text.upper()
        p0.font.size = Pt(10)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_ORANGE_LIGHT
        
        p1 = tf.add_paragraph()
        p1.text = title_text
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_TEXT_LIGHT

    def add_footer(slide, current_slide, total_slides=10):
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(11.733), Inches(0.35))
        tf = footer_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"Smart Agriculture Assistant  |  B.Tech Data Science Project Viva  |  Slide {current_slide} of {total_slides}"
        p.font.size = Pt(10)
        p.font.color.rgb = RGBColor(120, 140, 120)

    def add_card(slide, left, top, width, height, bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER):
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1.5)
        return shape

    def draw_horizontal_workflow(slide, top_in, steps, total_width=11.733, left_margin=0.8):
        """Draws horizontal workflow step boxes with orange right arrows across pale green background"""
        n = len(steps)
        arrow_w = 0.35
        gap = 0.15
        available_w = total_width - (n - 1) * (arrow_w + gap * 2)
        box_w = available_w / n
        box_h = 1.25

        for i, (step_num, step_title, step_sub) in enumerate(steps):
            box_left = left_margin + i * (box_w + arrow_w + gap * 2)
            
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, Inches(box_left), Inches(top_in), Inches(box_w), Inches(box_h)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = COLOR_PRIMARY_GREEN if i % 2 == 0 else COLOR_PALE_BANNER
            box.line.color.rgb = COLOR_ORANGE_ACCENT
            box.line.width = Pt(1.5)

            tf = box.text_frame
            tf.word_wrap = True
            tf.margin_left = Inches(0.12)
            tf.margin_right = Inches(0.12)
            tf.margin_top = Inches(0.15)

            p0 = tf.paragraphs[0]
            p0.text = f"STEP {step_num}"
            p0.font.size = Pt(10)
            p0.font.bold = True
            p0.font.color.rgb = COLOR_ORANGE_LIGHT
            p0.alignment = PP_ALIGN.CENTER

            p1 = tf.add_paragraph()
            p1.text = step_title
            p1.font.size = Pt(12)
            p1.font.bold = True
            p1.font.color.rgb = COLOR_TEXT_LIGHT
            p1.alignment = PP_ALIGN.CENTER

            if step_sub:
                p2 = tf.add_paragraph()
                p2.text = step_sub
                p2.font.size = Pt(9.5)
                p2.font.color.rgb = COLOR_PALE_GREEN_BG
                p2.alignment = PP_ALIGN.CENTER

            if i < n - 1:
                arrow_left = box_left + box_w + gap
                arrow_top = top_in + (box_h / 2) - 0.18
                arrow = slide.shapes.add_shape(
                    MSO_SHAPE.RIGHT_ARROW, Inches(arrow_left), Inches(arrow_top), Inches(arrow_w), Inches(0.36)
                )
                arrow.fill.solid()
                arrow.fill.fore_color.rgb = COLOR_ORANGE_ACCENT
                arrow.line.fill.background()

    # ==========================================
    # SLIDE 1: Title & Project Problem Statement (Pale Green + Orange Theme)
    # ==========================================
    slide1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide1, COLOR_PALE_GREEN_BG)

    # Accent decorative box
    dec = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.18), Inches(5.0))
    dec.fill.solid()
    dec.fill.fore_color.rgb = COLOR_ORANGE_ACCENT
    dec.line.fill.background()

    tf1 = slide1.shapes.add_textbox(Inches(1.2), Inches(1.3), Inches(11.2), Inches(5.2)).text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "SMART AGRICULTURE ASSISTANT"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf1.add_paragraph()
    p.text = "B.Tech Data Science Major Project Presentation"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = COLOR_ORANGE_ACCENT
    p.space_before = Pt(8)

    p = tf1.add_paragraph()
    p.text = "Problem Statement & Need:"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_PALE_BANNER
    p.space_before = Pt(22)

    points1 = [
        "• Traditional farming decisions rely heavily on manual experience and unverified local advice.",
        "• Farmers need reliable information about crops, fertilizers, soil health, plant diseases, and market prices.",
        "• Existing digital tools are fragmented across isolated software, creating friction for non-technical users.",
        "• Smart Agriculture Assistant combines these core advisory functions into a single digital platform."
    ]
    for pt in points1:
        p = tf1.add_paragraph()
        p.text = pt
        p.font.size = Pt(13.5)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_before = Pt(7)

    add_footer(slide1, 1)

    # ==========================================
    # SLIDE 2: Simplified System Architecture (Horizontal Workflow)
    # ==========================================
    slide2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide2, COLOR_PALE_GREEN_BG)
    add_header(slide2, "2. System Architecture & End-to-End Workflow")

    arch_steps = [
        ("1", "Farmer / User", "Web Browser"),
        ("2", "Frontend UI", "HTML / CSS / JS"),
        ("3", "FastAPI Backend", "Python REST API"),
        ("4", "AI / ML Engines", "Random Forest / CNN"),
        ("5", "Database & APIs", "PostgreSQL / Mandi API"),
        ("6", "User Output", "Formatted Screen")
    ]
    draw_horizontal_workflow(slide2, 1.45, arch_steps)

    c1 = add_card(slide2, 0.8, 3.1, 5.7, 3.6)
    tf1 = c1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = Inches(0.3)
    tf1.margin_top = Inches(0.25)

    p = tf1.paragraphs[0]
    p.text = "🖥️ Client & Backend Layer"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf1.add_paragraph()
    p.text = "• Frontend UI: Responsive web application built with HTML5, CSS3, JavaScript, and Web Speech API for voice."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf1.add_paragraph()
    p.text = "• FastAPI Backend: Asynchronous Python REST framework validating payloads via Pydantic before routing to ML modules."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    c2 = add_card(slide2, 6.8, 3.1, 5.7, 3.6)
    tf2 = c2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.3)
    tf2.margin_top = Inches(0.25)

    p = tf2.paragraphs[0]
    p.text = "⚙️ Service & Storage Layer"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf2.add_paragraph()
    p.text = "• AI/ML Services: Random Forest crop classifier, PyTorch CNN leaf vision, EasyOCR report reader, Chatbot & Voice engines."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf2.add_paragraph()
    p.text = "• Data & External APIs: PostgreSQL cloud DB for prediction logs + official Data.gov.in REST API for mandi rates."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    add_footer(slide2, 2)

    # ==========================================
    # SLIDE 3: Key Objectives & System Capabilities (Non-Repetitive)
    # ==========================================
    slide3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide3, COLOR_PALE_GREEN_BG)
    add_header(slide3, "3. Project Objectives & System Scope")

    objectives = [
        ("🎯 Precision Agronomic Advisory", "Provide data-backed crop choices and fertilizer guidance to assist farmers in making informed agricultural decisions."),
        ("📑 Automated Soil Report Extraction", "Eliminate manual data entry errors by scanning physical soil card documents using OCR technology."),
        ("🛡️ Early Plant Disease Detection", "Identify leaf disease symptoms early through vision classification to help farmers apply timely remedies."),
        ("📈 Commodity Market Transparency", "Connect farmers with official government market data to check mandi prices and regional commodity trends."),
        ("🎙️ Multimodal Voice Accessibility", "Enable hands-free speech input and text-to-speech voiceover for field accessibility and ease of use."),
        ("💬 Continuous Conversational AI", "Provide an interactive agronomy chatbot with session memory to answer farming queries continuously.")
    ]

    for idx, (o_title, o_desc) in enumerate(objectives):
        col = idx % 3
        row = idx // 3
        left = 0.8 + col * 3.9
        top = 1.4 + row * 2.7
        card = add_card(slide3, left, top, 3.7, 2.45)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.22)
        tf.margin_top = Inches(0.22)

        p = tf.paragraphs[0]
        p.text = o_title
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = COLOR_PRIMARY_GREEN

        p = tf.add_paragraph()
        p.text = o_desc
        p.font.size = Pt(12.5)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_before = Pt(10)

    add_footer(slide3, 3)

    # ==========================================
    # SLIDE 4: AI Chatbot Module (Horizontal Flow)
    # ==========================================
    slide4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide4, COLOR_PALE_GREEN_BG)
    add_header(slide4, "4. AI Chatbot Module Architecture")

    chat_steps = [
        ("1", "User Question", "Input Payload"),
        ("2", "FastAPI `/chatbot/ask`", "Route Handler"),
        ("3", "Session History", "Track session_id"),
        ("4", "LLM / Offline Engine", "Response Generation"),
        ("5", "Markdown Formatter", "Clean HTML Output")
    ]
    draw_horizontal_workflow(slide4, 1.45, chat_steps)

    c1 = add_card(slide4, 0.8, 3.1, 5.7, 3.6)
    tf1 = c1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = Inches(0.3)
    tf1.margin_top = Inches(0.25)

    p = tf1.paragraphs[0]
    p.text = "🤖 Response Generation Modes"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf1.add_paragraph()
    p.text = "• LLM Response Mode: Integrates external LLM (Groq Llama-3 API) when internet connectivity and API key are available."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf1.add_paragraph()
    p.text = "• Offline Fallback Engine: Uses structured rule-based agronomy knowledge base to answer queries locally if LLM API is offline."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    c2 = add_card(slide4, 6.8, 3.1, 5.7, 3.6)
    tf2 = c2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.3)
    tf2.margin_top = Inches(0.25)

    p = tf2.paragraphs[0]
    p.text = "📜 Session Memory & UI Output"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf2.add_paragraph()
    p.text = "• Session History: Tracks multi-turn messages using a unique `session_id` stored in session memory."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf2.add_paragraph()
    p.text = "• Output Formatting: Custom `formatMarkdown()` renders headers (`###`), bold text (`**`), and bullet points into clean HTML."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    add_footer(slide4, 4)

    # ==========================================
    # SLIDE 5: Voice Assistant Module (Horizontal STT & TTS Flows)
    # ==========================================
    slide5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide5, COLOR_PALE_GREEN_BG)
    add_header(slide5, "5. Voice Assistant Module")

    stt_steps = [
        ("1", "User Speaks", "Microphone Input"),
        ("2", "Web Speech API", "Browser Recognition"),
        ("3", "FastAPI `/voice/transcribe`", "Backend Fallback"),
        ("4", "Text Result", "Input Field Pre-fill")
    ]
    draw_horizontal_workflow(slide5, 1.45, stt_steps)

    tts_steps = [
        ("1", "Chatbot Response", "Raw Markdown Text"),
        ("2", "Markdown Stripping", "Clean Plain Sentences"),
        ("3", "gTTS / Synthesis", "MP3 File / Web Speech"),
        ("4", "Audio Playback", "Voiceover Audio")
    ]
    draw_horizontal_workflow(slide5, 4.25, tts_steps)

    add_footer(slide5, 5)

    # ==========================================
    # SLIDE 6: Crop & Fertilizer Recommendation
    # ==========================================
    slide6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide6, COLOR_PALE_GREEN_BG)
    add_header(slide6, "6. Crop & Fertilizer Recommendation Engine")

    crop_steps = [
        ("1", "7 Soil & Weather Inputs", "N, P, K, pH, Temp, Humidity, Rain"),
        ("2", "Pydantic Validation", "Type & Range Check"),
        ("3", "Random Forest Model", "Majority Vote Classifier"),
        ("4", "Crop & Fertilizer Output", "Response to User")
    ]
    draw_horizontal_workflow(slide6, 1.45, crop_steps)

    c1 = add_card(slide6, 0.8, 3.1, 5.7, 3.6)
    tf1 = c1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = Inches(0.3)
    tf1.margin_top = Inches(0.25)

    p = tf1.paragraphs[0]
    p.text = "🌲 Random Forest Model Concept"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf1.add_paragraph()
    p.text = "“Random Forest combines the predictions of many decision trees to make a final crop prediction.”"
    p.font.size = Pt(13)
    p.font.italic = True
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf1.add_paragraph()
    p.text = "• Ensemble Averaging: Evaluates multiple decision trees on data subsets to prevent single-tree overfitting."
    p.font.size = Pt(12)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    c2 = add_card(slide6, 6.8, 3.1, 5.7, 3.6)
    tf2 = c2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.3)
    tf2.margin_top = Inches(0.25)

    p = tf2.paragraphs[0]
    p.text = "🧪 Fertilizer Planning Module"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf2.add_paragraph()
    p.text = "• Nutrient Deficit Evaluation: Compares soil N-P-K levels against target crop nutrition requirements."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf2.add_paragraph()
    p.text = "• Application Guidance: Suggests Urea (Nitrogen), DAP (Phosphorus), and MOP (Potassium) fertilizer application planning."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    add_footer(slide6, 6)

    # ==========================================
    # SLIDE 7: Plant Disease Diagnostics (Horizontal Flow)
    # ==========================================
    slide7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide7, COLOR_PALE_GREEN_BG)
    add_header(slide7, "7. Plant Disease Diagnostics Module")

    disease_steps = [
        ("1", "Leaf Photo Upload", "Browser File Input"),
        ("2", "Image Preprocessing", "Resize & Normalize Tensors"),
        ("3", "CNN Vision Model", "Feature Extraction"),
        ("4", "Disease Classification", "Predict Disease Category"),
        ("5", "Remedial Guidance", "Chemical & Organic Tips")
    ]
    draw_horizontal_workflow(slide7, 1.45, disease_steps)

    c1 = add_card(slide7, 0.8, 3.1, 5.7, 3.6)
    tf1 = c1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = Inches(0.3)
    tf1.margin_top = Inches(0.25)

    p = tf1.paragraphs[0]
    p.text = "👁️ Computer Vision Processing"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf1.add_paragraph()
    p.text = "• Preprocessing: Incoming leaf images are resized to uniform dimensions (224x224) and pixel intensities are normalized."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf1.add_paragraph()
    p.text = "• Feature Learning: Convolutional layers extract visual patterns like spot edges, leaf rust textures, and color discoloration."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    c2 = add_card(slide7, 6.8, 3.1, 5.7, 3.6)
    tf2 = c2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.3)
    tf2.margin_top = Inches(0.25)

    p = tf2.paragraphs[0]
    p.text = "💊 Actionable Treatment Advice"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf2.add_paragraph()
    p.text = "• Chemical Solutions: Recommends targeted fungicide sprays (e.g. Copper Oxychloride, Mancozeb) with safety guidelines."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf2.add_paragraph()
    p.text = "• Organic Alternatives: Provides bio-friendly options such as Neem oil sprays and soil drenching using Trichoderma."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    add_footer(slide7, 7)

    # ==========================================
    # SLIDE 8: Market Intelligence Module
    # ==========================================
    slide8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide8, COLOR_PALE_GREEN_BG)
    add_header(slide8, "8. Market Intelligence Module")

    mkt_steps = [
        ("1", "Data.gov.in API", "Government Open Data"),
        ("2", "FastAPI Backend", "JSON Data Parsing"),
        ("3", "Background Cache", "4-Hour Local Dataset"),
        ("4", "Mandi Comparison UI", "Price & Trend Tables")
    ]
    draw_horizontal_workflow(slide8, 1.45, mkt_steps)

    c1 = add_card(slide8, 0.8, 3.1, 5.7, 3.6)
    tf1 = c1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = Inches(0.3)
    tf1.margin_top = Inches(0.25)

    p = tf1.paragraphs[0]
    p.text = "🌐 Government API Integration"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf1.add_paragraph()
    p.text = "• Data Source: Connects to official Data.gov.in Open Data APIs to fetch commodity market rates across states."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf1.add_paragraph()
    p.text = "• Local Fallback Cache: Caches market data in `market_data.json` so the app displays price data even if external API is slow."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    c2 = add_card(slide8, 6.8, 3.1, 5.7, 3.6)
    tf2 = c2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.3)
    tf2.margin_top = Inches(0.25)

    p = tf2.paragraphs[0]
    p.text = "📈 Price Advisory & MSP Info"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    p = tf2.add_paragraph()
    p.text = "• Regional Comparison: Allows farmers to compare prices across nearby mandi markets to select better selling locations."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    p = tf2.add_paragraph()
    p.text = "• Minimum Support Price (MSP): Provides general information on government support prices and warehouse storage."
    p.font.size = Pt(12.5)
    p.font.color.rgb = COLOR_TEXT_DARK
    p.space_before = Pt(8)

    add_footer(slide8, 8)

    # ==========================================
    # SLIDE 9: Technology Stack
    # ==========================================
    slide9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide9, COLOR_PALE_GREEN_BG)
    add_header(slide9, "9. Consolidated Technology Stack")

    tech_groups = [
        ("Frontend", "HTML5, CSS3, JavaScript (Vanilla), Web Speech API"),
        ("Backend", "FastAPI, Uvicorn ASGI Server, Pydantic Data Validation"),
        ("Machine Learning", "Scikit-learn (Random Forest Classifier)"),
        ("Computer Vision", "PyTorch, torchvision, Pillow"),
        ("OCR Engine", "EasyOCR, PyMuPDF"),
        ("Database", "PostgreSQL Cloud Database"),
        ("Voice", "gTTS (Google Text-to-Speech), SpeechRecognition"),
        ("Deployment", "Git, GitHub, Docker, Render / Koyeb / Fly.io")
    ]

    for idx, (group, tech) in enumerate(tech_groups):
        top_pos = 1.35 + idx * 0.68
        card = add_card(slide9, 0.8, top_pos, 11.733, 0.62)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_top = Inches(0.08)

        p = tf.paragraphs[0]
        p.text = f"{group}: "
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = COLOR_PRIMARY_GREEN

        run = p.add_run()
        run.text = tech
        run.font.bold = False
        run.font.color.rgb = COLOR_TEXT_DARK

    add_footer(slide9, 9)

    # ==========================================
    # SLIDE 10: Expected Benefits & Future Scope
    # ==========================================
    slide10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide10, COLOR_PALE_GREEN_BG)
    add_header(slide10, "10. Expected Benefits & Future Scope")

    c1 = add_card(slide10, 0.8, 1.4, 5.7, 5.3)
    tf1 = c1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = Inches(0.3)
    tf1.margin_top = Inches(0.3)

    p = tf1.paragraphs[0]
    p.text = "🎯 Expected Benefits"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    b_items = [
        "Better crop selection based on soil and weather parameters.",
        "Better fertilizer planning to treat specific nutrient deficits.",
        "Faster soil-data entry via OCR report scanning.",
        "Early plant disease identification and treatment tips.",
        "Easier access to market mandi price information.",
        "Voice-based interaction for hands-free accessibility."
    ]
    for item in b_items:
        p = tf1.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(12.5)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_before = Pt(8)

    c2 = add_card(slide10, 6.8, 1.4, 5.7, 5.3)
    tf2 = c2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.3)
    tf2.margin_top = Inches(0.3)

    p = tf2.paragraphs[0]
    p.text = "🚀 Future Scope"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_PRIMARY_GREEN

    f_items = [
        "Support for more regional Indian languages (Hindi, Telugu, Tamil).",
        "Integration with IoT soil moisture and NPK hardware sensors.",
        "Offline Progressive Web App (PWA) support for low connectivity.",
        "Expanded dataset for additional crop and disease classes.",
        "Improved model accuracy through continuous data collection."
    ]
    for item in f_items:
        p = tf2.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(12.5)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_before = Pt(8)

    add_footer(slide10, 10)

    # Save presentation
    output_names = [
        "Smart_Agriculture_Assistant_Presentation_v3.pptx",
        "Smart_Agriculture_Assistant_Presentation_v2.pptx",
        "Smart_Agriculture_Assistant_Presentation.pptx"
    ]
    desktop_paths = [
        r"C:\Users\Admin\OneDrive\Desktop",
        r"C:\Users\Admin\Desktop"
    ]

    saved_locations = []
    for d_path in desktop_paths:
        if os.path.exists(d_path):
            for fname in output_names:
                file_path = os.path.join(d_path, fname)
                try:
                    prs.save(file_path)
                    saved_locations.append(file_path)
                except PermissionError:
                    continue

    workspace_path = os.path.abspath("Smart_Agriculture_Assistant_Presentation_v3.pptx")
    try:
        prs.save(workspace_path)
        saved_locations.append(workspace_path)
    except PermissionError:
        pass

    print("Pale Green & Agronomy Orange Presentation created successfully at:")
    for loc in set(saved_locations):
        print(f" - {loc}")

if __name__ == "__main__":
    create_deck()
