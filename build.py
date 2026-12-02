"""Arma la app final en un solo archivo que funciona sin internet:
1) mete el catálogo de turnos y los festivos en app.src.html → horarios.html
2) mete dentro las librerías de PDF y Excel → index.html (el que se publica)
Uso: npm install  &&  python3 build.py"""
import json, re, os
os.makedirs("dist", exist_ok=True)
s = open('src/app.src.html', encoding='utf-8').read()
turnos = open('src/turnos.json', encoding='utf-8').read().replace('<', '\\u003c')
fest = open('src/fest2.json', encoding='utf-8').read()
s = s.replace('/*__TURNOS__*/[]', turnos, 1).replace('/*__FESTIVOS__*/[]', fest, 1)
open('dist/horarios_cdn.html', 'w', encoding='utf-8').write(s)   # versión que carga las librerías desde internet (CDN)

libs = {'jspdf/2.5.1/jspdf.umd.min.js': 'jspdf/dist/jspdf.umd.min.js',
        'jspdf-autotable/3.8.2/jspdf.plugin.autotable.min.js': 'jspdf-autotable/dist/jspdf.plugin.autotable.min.js',
        'exceljs/4.4.0/exceljs.min.js': 'exceljs/dist/exceljs.min.js',
        'xlsx/0.18.5/xlsx.full.min.js': 'xlsx/dist/xlsx.full.min.js'}
for cdn, loc in libs.items():
    tag = f'<script src="https://cdnjs.cloudflare.com/ajax/libs/{cdn}"></script>'
    assert s.count(tag) == 1, cdn
    js = re.sub(r'</(script)', r'<\\/\1', open('node_modules/' + loc, encoding='utf-8').read(), flags=re.I)
    # La librería de Excel trae el carácter U+FFFD dentro de textos: se escribe como \uFFFD (mismo valor en JS)
    # para que el archivo sea UTF-8 limpio y se pueda publicar.
    js = js.replace('\ufffd', '\\uFFFD')
    s = s.replace(tag, f'<script>/* {cdn} (incluida para funcionar sin internet) */\n{js}\n</script>')
s = s.replace('<!-- Librerías para generar PDF y Excel (versiones fijas) -->',
              '<!-- Librerías para generar PDF y Excel (versiones fijas, incluidas dentro del archivo para que funcione sin internet) -->')
assert not re.search(r'<(script|link)[^>]+(src|href)="https?://', s)
open('index.html', 'w', encoding='utf-8').write(s)
print('listo', round(len(s.encode()) / 1e6, 2), 'MB')
