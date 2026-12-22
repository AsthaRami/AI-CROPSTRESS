import re

def markdown_to_html(md_text):
    # Escape HTML special chars in raw text except inside mermaid/math
    # Simple converter for academic paper layout
    
    # Process headers
    lines = md_text.split('\n')
    html_lines = []
    in_code = False
    code_lang = ''
    code_buf = []

    for line in lines:
        if line.startswith('```'):
            if not in_code:
                in_code = True
                code_lang = line.strip('`').strip()
                code_buf = []
            else:
                in_code = False
                code_content = '\n'.join(code_buf)
                if code_lang == 'mermaid':
                    html_lines.append(f'<div class="mermaid">\n{code_content}\n</div>')
                else:
                    html_lines.append(f'<pre><code>{code_content}</code></pre>')
            continue
        
        if in_code:
            code_buf.append(line)
            continue
        
        # Headers
        if line.startswith('# '):
            html_lines.append(f'<h1 class="paper-title">{line[2:]}</h1>')
        elif line.startswith('## '):
            html_lines.append(f'<h2 class="sec-heading">{line[3:]}</h2>')
        elif line.startswith('### '):
            html_lines.append(f'<h3 class="subsec-heading">{line[4:]}</h3>')
        elif line.startswith('---'):
            html_lines.append('<hr/>')
        elif line.startswith('|') and '|' in line[1:]:
            # Table line
            html_lines.append(line)
        else:
            # Inline formatting
            l = line
            l = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', l)
            l = re.sub(r'\*(.*?)\*', r'<em>\1</em>', l)
            if l.strip():
                html_lines.append(f'<p>{l}</p>')
            else:
                html_lines.append('')

    # Post-process tables
    final_output = []
    in_table = False
    table_buf = []

    for item in html_lines:
        if item.startswith('|'):
            if not in_table:
                in_table = True
                table_buf = []
            table_buf.append(item)
        else:
            if in_table:
                in_table = False
                final_output.append(render_table(table_buf))
                table_buf = []
            final_output.append(item)

    if in_table:
        final_output.append(render_table(table_buf))

    return '\n'.join(final_output)

def render_table(table_lines):
    if len(table_lines) < 2:
        return '\n'.join(table_lines)
    
    headers = [cell.strip() for cell in table_lines[0].strip('|').split('|')]
    # Skip line 1 (separator line |---|---|)
    rows = []
    for l in table_lines[2:]:
        cells = [cell.strip() for cell in l.strip('|').split('|')]
        rows.append(cells)
    
    html = ['<div class="table-container"><table><thead><tr>']
    for h in headers:
        # replace bold formatting inside headers
        h_clean = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', h)
        html.append(f'<th>{h_clean}</th>')
    html.append('</tr></thead><tbody>')
    
    for row in rows:
        html.append('<tr>')
        for cell in row:
            c_clean = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', cell)
            c_clean = re.sub(r'\*(.*?)\*', r'<em>\1</em>', c_clean)
            html.append(f'<td>{c_clean}</td>')
        html.append('</tr>')
    
    html.append('</tbody></table></div>')
    return ''.join(html)

def generate_paper_html():
    with open(r'd:\crop-stress-detection\Literature_Review_Paper_Crop_Stress_Detection.md', 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    body_html = markdown_to_html(md_content)
    
    full_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Literature Review Paper - KPGU Vadodara - Astha Rami</title>
    <!-- MathJax for Formulas -->
    <script src="https://polyfill.io/v3/polyfill.min.js?features=es6"></script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <!-- Mermaid for Diagrams -->
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script>
        mermaid.initialize({{ startOnLoad: true, theme: 'neutral' }});
    </script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Crimson+Pro:ital,wght@0,400;0,600;0,700;1,400&family=Inter:wght@400;500;600;700&display=swap');
        
        body {{
            font-family: 'Crimson Pro', 'Times New Roman', Georgia, serif;
            font-size: 15pt;
            line-height: 1.6;
            color: #1a1a1a;
            background-color: #f4f6f9;
            margin: 0;
            padding: 0;
        }}

        .print-btn-bar {{
            position: fixed;
            top: 15px;
            right: 20px;
            z-index: 1000;
            background: #ffffff;
            padding: 10px 18px;
            border-radius: 30px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
            display: flex;
            align-items: center;
            gap: 12px;
            font-family: 'Inter', sans-serif;
        }}

        .print-btn {{
            background: #2563eb;
            color: #ffffff;
            border: none;
            padding: 8px 18px;
            font-size: 14px;
            font-weight: 600;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.2s ease;
        }}

        .print-btn:hover {{
            background: #1d4ed8;
            transform: translateY(-1px);
        }}

        .paper-container {{
            max-width: 900px;
            margin: 40px auto;
            background: #ffffff;
            padding: 60px 70px;
            border-radius: 8px;
            box-shadow: 0 5px 25px rgba(0,0,0,0.06);
        }}

        .paper-title {{
            font-family: 'Inter', sans-serif;
            font-size: 22pt;
            font-weight: 700;
            text-align: center;
            color: #0f172a;
            margin-bottom: 25px;
            line-height: 1.3;
        }}

        .sec-heading {{
            font-family: 'Inter', sans-serif;
            font-size: 16pt;
            font-weight: 700;
            color: #1e3a8a;
            border-bottom: 2px solid #e2e8f0;
            padding-bottom: 6px;
            margin-top: 35px;
            margin-bottom: 15px;
        }}

        .subsec-heading {{
            font-family: 'Inter', sans-serif;
            font-size: 13pt;
            font-weight: 600;
            color: #0f766e;
            margin-top: 25px;
            margin-bottom: 10px;
        }}

        p {{
            margin-bottom: 14px;
            text-align: justify;
            text-justify: inter-word;
        }}

        ul, ol {{
            margin-bottom: 16px;
            padding-left: 25px;
        }}

        li {{
            margin-bottom: 6px;
        }}

        hr {{
            border: 0;
            height: 1px;
            background: #cbd5e1;
            margin: 30px 0;
        }}

        /* Table Styling */
        .table-container {{
            width: 100%;
            overflow-x: auto;
            margin: 25px 0;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            font-family: 'Inter', sans-serif;
            font-size: 10.5pt;
        }}

        th {{
            background-color: #1e293b;
            color: #ffffff;
            text-align: left;
            padding: 10px 12px;
            font-weight: 600;
        }}

        td {{
            padding: 9px 12px;
            border-bottom: 1px solid #e2e8f0;
            vertical-align: top;
        }}

        tr:nth-child(even) {{
            background-color: #f8fafc;
        }}

        /* Code & ASCII Pre block */
        pre {{
            background: #0f172a;
            color: #f8fafc;
            padding: 16px;
            border-radius: 6px;
            font-family: 'Courier New', Courier, monospace;
            font-size: 9.5pt;
            overflow-x: auto;
            line-height: 1.4;
        }}

        .mermaid {{
            display: flex;
            justify-content: center;
            margin: 30px 0;
            background: #f8fafc;
            padding: 20px;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
        }}

        @media print {{
            .print-btn-bar {{
                display: none !important;
            }}
            body {{
                background-color: #ffffff;
            }}
            .paper-container {{
                max-width: 100%;
                margin: 0;
                padding: 0;
                box-shadow: none;
            }}
            .sec-heading {{
                page-break-after: avoid;
            }}
            .table-container, pre, .mermaid {{
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>

    <div class="print-btn-bar">
        <span><strong>KPGU Literature Paper</strong></span>
        <button class="print-btn" onclick="window.print()">📥 Download as PDF (Print)</button>
    </div>

    <div class="paper-container">
        {body_html}
    </div>

</body>
</html>
'''

    with open(r'd:\crop-stress-detection\Literature_Review_Paper_KPGU.html', 'w', encoding='utf-8') as f:
        f.write(full_html)

    print("HTML paper successfully generated!")

if __name__ == '__main__':
    generate_paper_html()
