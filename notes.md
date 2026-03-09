# Notes -- PPT Generator (PDF to PowerPoint)
### Date: 27-02-2026

---

## What I did today (part 2)

Built a PPT generator. You give it a PDF, it generates a
proper PowerPoint presentation with professional dark-theme slides.

Uses `python-pptx` library for creating .pptx files.

---

## Key concepts

### PowerPoint file structure
- A .pptx file is actually a zip archive containing XML files
- `python-pptx` handles all the XML for us
- We work with: Presentation -> Slides -> Shapes -> TextFrames

### How the generator works

1. **Parse the lecture script**
   - Uses regex to find INTRODUCTION, KEY POINTS, CONCLUSION sections
   - Extracts topic name and keywords
   - Has a fallback: if no sections found, splits text into chunks

2. **Build slides**
   - Title slide: topic name + keywords as subtitle
   - Introduction slide: opening content
   - Key Point slides: one per bullet point (with big number indicator)
   - Conclusion slide: summary
   - Thank You slide: end card

3. **Styling (dark professional theme)**
   - Background: deep navy blue (#12203A)
   - Accent: bright blue (#4896DC) for section titles
   - Green accent (#64C896) for conclusion and bottom bars
   - Gold (#FFC83C) for "Thank You" text
   - All text is light colored on dark background

### python-pptx basics
- `Presentation()` -- create a new PPT
- `prs.slides.add_slide(layout)` -- add a slide
- `slide.shapes.add_textbox(left, top, width, height)` -- add text
- `slide.shapes.add_shape(type, l, t, w, h)` -- add rectangles/bars
- Use `Inches()` and `Pt()` for measurements
- Use `RGBColor(r, g, b)` for colors
- `prs.save(path)` -- save to file

---

## Backend detail

### ppt_generator.py has:

1. `parse_lecture_script(script)` function
   - Returns dict: topic, keywords, introduction, key_points, conclusion
   - Regex extracts sections from the structured lecture
   - Fallback splits plain text into intro + points + conclusion

2. `generate_ppt(script, output_path)` function
   - Entry point: script text -> .pptx file
   - Calls internal slide builders for each section
   - Returns the output file path

### generate_ppt.py (standalone script):
- Usage: `python generate_ppt.py sample.pdf "machine learning"`
- Runs the full pipeline: PDF -> extract -> chunk -> retrieve -> lecture -> PPT
- Outputs to `output/lecture.pptx`

---

## Test results

5/5 tests passed:
- Script parser correctly extracts topic, 3 key points, intro, conclusion
- Fallback parser handles unstructured text
- Generated 7 slides, file size 36KB
- Title slide content verified (has topic name)
- Thank You slide verified
- Empty input doesn't crash (makes 2 slides minimum)

---

## How to use

```
python generate_ppt.py sample.pdf "machine learning"
```

Output: `output/lecture.pptx` with 7 dark-themed professional slides.
