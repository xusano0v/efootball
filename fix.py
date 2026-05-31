import os
import re

files = ['handlers/admin.py', 'handlers/sotish.py', 'handlers/obmen.py', 'handlers/sotib_olish.py']

for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace Markdown bold with HTML bold
    content = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', content)
    
    # Replace parse_mode="Markdown" with parse_mode="HTML"
    content = content.replace('parse_mode="Markdown"', 'parse_mode="HTML"')
    
    # Fix the user mention in sotish/obmen/sotib_olish.py
    # From: [{message.from_user.full_name}](tg://user?id={message.from_user.id})
    # To: <a href="tg://user?id={message.from_user.id}">{message.from_user.full_name}</a>
    content = content.replace('[{message.from_user.full_name}](tg://user?id={message.from_user.id})', 
                              '<a href="tg://user?id={message.from_user.id}">{message.from_user.full_name}</a>')
                              
    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)
print("Files updated successfully")
