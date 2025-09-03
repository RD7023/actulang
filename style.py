def create_html_file(article_title, article_text, file_name):
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{article_title}</title>
            <style>
                :root {{
                    --primary-color: #d35400; /* Softer orange */
                    --secondary-color: #2c2c2c; /* Softer yellow */
                    --background-color: #2c2c2c;; /* Very dark grey, almost black */
                    --text-color: #e8e8e8; /* Soft white */
                    --secondary-text-color: #bbbbbb; /* Lighter grey for less important text */
                    --border-radius: 8px;
                    --box-shadow: 0 4px 8px rgba(0, 0, 0, 0.5);
                    --font-family: 'Comic Sans MS', 'Chalkboard SE', 'Comic Neue', sans-serif; /* Keeps the comic font */
                    --max-content-width: 40rem;
                    --content-padding: 2rem;
                }}
                body, html {{
                    height: 100%;
                    margin: 0;
                    padding: 0;
                    font-family: var(--font-family);
                    background: var(--background-color);
                    color: var(--text-color);
                }}
                body {{
                    display: flex;
                    justify-content: center;
                    align-items: flex-start;
                    padding-top: 3rem; /* More space on top */
                    min-height: 100vh;
                    box-sizing: border-box;
                }}
                .wrapper {{
                    width: calc(100% - 40px); /* Account for padding */
                    max-width: var(--max-content-width);
                    margin: 0 auto;
                    background: #1e1e1e; /* A shade lighter than the body for contrast */
                    border-radius: var(--border-radius);
                    overflow:
                hidden;
                box-shadow: var(--box-shadow);
                }}
                .header {{
                background-color: var(--primary-color);
                color: white;
                padding: var(--content-padding);
                text-align: center;
                border-top-left-radius: var(--border-radius);
                border-top-right-radius: var(--border-radius);
                }}
                .content-box {{
                padding: var(--content-padding);
                }}
                .sidebar {{
                background-color: var(--secondary-color);
                color: #1e1e1e;
                padding: var(--content-padding);
                font-style: italic;
                font-size: 0.9rem;
                }}
                .footer {{
                text-align: center;
                font-size: 0.8rem;
                color: var(--secondary-text-color);
                padding: var(--content-padding);
                background: var(--primary-color);
                border-bottom-left-radius: var(--border-radius);
                border-bottom-right-radius: var(--border-radius);
                }}
                h1 {{
                font-size: 2rem; /* Slightly reduced size for better fit /
                font-family: var(--font-family);
                margin-bottom: 0.5rem;
                }}
                p {{
                font-size: 1rem; / Standard size for comfortable reading /
                line-height: 1.7; / Slightly increased line height /
                margin-bottom: 0.25rem; / Added bottom margin for paragraph separation /
                background: #333333;
                text-align: justify;
                text-align-last: justify; /* This will justify the last line as well */
                }}
                a {{
                color: var(--secondary-color);
                text-decoration: none;
                }}
                a:hover {{
                text-decoration: underline;
                }}
                @media (max-width: 768px) {{
                .wrapper {{
                width: auto;
                margin: 1rem;
                box-shadow: none;
                border-radius: 0;
                }}
                .header, .content-box, .sidebar, .footer {{
                padding: 1rem;
                }}
                h1 {{
                font-size: 1.5rem; / Smaller font size on smaller screens */
                }}
                }}
                </style>
                </head>
                <body>
                <div class="wrapper">
                <div class="header">
                    <h1>{article_title}</h1>
                </div>
                <div class="content-box">
                    {article_text.replace('\n', '<br>')}
                </div>
            </div>
        </body>
    </html>
    """

    with open(file_name, 'w', encoding='utf-8') as file:
        file.write(html_content)

    return file_name