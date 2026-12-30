#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني أقسام «عن دوائي / الخصوصية / الشروط / الأسئلة الشائعة» من مصدر واحد.

المصدر:   src/legal_content.html   (كل قسم بين <!--#id--> و <!--/#id-->)
القوالب:  src/pages/<id>.html      (فيه <!--CONTENT--> مكان المحتوى)
المخرج:   index.html (الأقسام بين <!--LEGAL_START--> و <!--LEGAL_END-->)
          + about.html / privacy.html / terms.html / faq.html

التشغيل:  python3 build_pages.py     (من جوه مجلد v3-ruqaa)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src', 'legal_content.html')
PAGES = os.path.join(HERE, 'src', 'pages')
INDEX = os.path.join(HERE, 'index.html')
ORDER = ['about', 'privacy', 'terms', 'faq']
START, END = '<!--LEGAL_START-->', '<!--LEGAL_END-->'


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def load_sections():
    raw = read(SRC)
    out = {}
    for sid in ORDER:
        m = re.search(r'<!--#%s-->\n(.*?)\n<!--/#%s-->' % (sid, sid), raw, re.S)
        if not m:
            sys.exit('missing section "%s" in %s' % (sid, SRC))
        out[sid] = m.group(1)
    return out


def for_page(inner):
    """نفس المحتوى في صفحة منفصلة: العنوان h1 بدل h2، وlead بقت page-lead."""
    t = re.sub(r'^<h2>', '<h1>', inner)
    t = t.replace('</h2>', '</h1>', 1)
    return t.replace('class="lead"', 'class="page-lead"', 1)


def build_index(secs):
    idx = read(INDEX)
    a = idx.index(START) + len(START)
    b = idx.index(END)
    body = '\n'.join(
        '<section id="%s" class="legal">\n%s\n</section>' % (sid, secs[sid])
        for sid in ORDER
    )
    write(INDEX, idx[:a] + '\n' + body + '\n' + idx[b:])


def build_pages(secs):
    for sid in ORDER:
        tpl = read(os.path.join(PAGES, sid + '.html'))
        if '<!--CONTENT-->' not in tpl:
            sys.exit('template src/pages/%s.html has no <!--CONTENT-->' % sid)
        write(os.path.join(HERE, sid + '.html'),
              tpl.replace('<!--CONTENT-->', '\n' + for_page(secs[sid]) + '\n'))


def main():
    secs = load_sections()
    build_index(secs)
    build_pages(secs)
    print('ok: %d sections -> index.html + %s' % (len(ORDER), ', '.join(s + '.html' for s in ORDER)))


if __name__ == '__main__':
    main()
