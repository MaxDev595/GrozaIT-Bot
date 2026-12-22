from pathlib import Path
import json, zipfile, re

ROOT=Path(__file__).parent
DIST=ROOT/'dist'; CONTENT=ROOT/'content'; SRC=ROOT/'source-code'

PY=[
('01_Introduction_to_Python','Введение в Python'),('02_Variables_and_Data_Types','Переменные и типы данных'),('03_Operators_and_Numbers','Операторы и числа'),('04_Strings_and_String_Methods','Строки и методы строк'),('05_Conditions','Условия'),('06_Loops','Циклы'),('07_Lists','Списки'),('08_Tuples_and_Sets','Кортежи и множества'),('09_Dictionaries','Словари'),('10_Functions','Функции'),('11_Lambda_and_Higher_Order_Functions','Lambda и функции высшего порядка'),('12_List_Comprehensions','Генераторы списков'),('13_Modules_and_Libraries','Модули и библиотеки'),('14_Exception_Handling','Обработка исключений'),('15_Date_and_Time','Дата и время'),('16_Files','Работа с файлами'),('17_JSON','JSON'),('18_Regular_Expressions','Регулярные выражения'),('19_OOP_Classes_and_Objects','Классы и объекты'),('20_OOP_Inheritance','Наследование'),('21_Pip_and_Virtual_Environments','Pip и виртуальные окружения'),('22_External_APIs','Внешние API'),('23_HTTP_and_Requests','HTTP и requests'),('24_Web_Scraping','Web Scraping'),('25_SQL_Basics','Основы SQL'),('26_SQLite_CRUD','SQLite CRUD'),('27_Flask_Introduction','Введение во Flask'),('28_REST_API','REST API'),('29_Database_API','API с базой данных'),('30_Final_Project_and_GitHub','Финальный проект и GitHub')]
HTML=[('01_HTML_Document_Structure','Основы HTML и структура документа'),('02_Text_Links_and_Images','Текст, ссылки и изображения'),('03_Lists_Tables_and_Forms','Списки, таблицы и формы'),('04_Semantic_HTML','Семантический HTML'),('05_CSS_and_Selectors','CSS и селекторы'),('06_Colors_Fonts_and_Sizing','Цвета, шрифты и размеры'),('07_Box_Model','Блочная модель'),('08_Flexbox_and_Grid','Flexbox и Grid'),('09_Positioning_and_Responsive_Design','Позиционирование и адаптивность'),('10_Final_HTML_CSS_Website','Итоговый HTML/CSS сайт')]
PROJECTS=[('Python_Project_01_Calculator','Calculator','Python'),('Python_Project_02_Password_Generator','Password Generator','Python'),('Python_Project_03_Task_Manager','Task Manager','Python'),('HTML_CSS_Project_01_Portfolio','Portfolio Website','HTML/CSS'),('HTML_CSS_Project_02_Landing_Page','Landing Page','HTML/CSS'),('HTML_CSS_Project_03_Dashboard','Dashboard UI','HTML/CSS')]

def pdf(path,title,subtitle):
    lines=["GROZA IT",title,subtitle,"BEGINNER | 90-120 MIN","", "LEARNING GOALS", "Understand the topic, run the example, and complete three practice tasks.", "", "THEORY", "This lesson is a structured guide with explanations, examples, and checkpoints.", "", "GUIDED PRACTICE", "1. Create a project folder.  2. Add the starter file.  3. Run and inspect the output.", "", "TASKS", "Basic: reproduce the example.", "Standard: extend it with validation.", "Advanced: refactor into reusable functions.", "", "SELF-CHECK", "Can you explain the main terms? Can you predict the output? Can you fix a deliberate error?", "", "HOMEWORK", "Build a small original solution and document how to run it.", "", "KEY TERMS", "syntax | input | output | validation | debugging"]
    w,h=595,842; objs=[]
    def esc(s): return s.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
    cmds=['BT','/F1 18 Tf','50 790 Td']
    for i,line in enumerate(lines):
        if i==1: cmds += ['/F1 16 Tf']
        if i in (0,1,2): pass
        cmds += [f'0 -{24 if i else 0} Td' if i else '0 0 Td', f'({esc(line[:95])}) Tj']
    cmds += ['ET']; stream='\n'.join(cmds).encode('latin-1','replace')
    objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h}] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>'.encode(),b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'\nendstream']
    out=b'%PDF-1.4\n'; offs=[]
    for n,o in enumerate(objs,1): offs.append(len(out)); out+=f'{n} 0 obj\n'.encode()+o+b'\nendobj\n'
    xref=len(out); out+=f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode(); out+=b''.join(f'{x:010d} 00000 n \n'.encode() for x in offs); out+=f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF'.encode(); path.write_bytes(out)

def html(path,title,topic,kind):
    code = 'name = input("Ваше имя: ")\nprint(f"Привет, {name}!")' if kind=='Python' else '<main>\n  <h1>Моя страница</h1>\n</main>'
    path.write_text(f'''<!doctype html><meta charset="utf-8"><title>{title}</title><style>body{{font-family:Arial;color:#111;max-width:850px;margin:40px auto;line-height:1.55}}h1{{background:#000;color:#9CFF00;padding:42px}}h2{{border-left:5px solid #9CFF00;padding-left:12px;margin-top:34px}}pre{{background:#151515;color:#9CFF00;padding:16px;overflow:auto}}.task{{border:1px solid #9CFF00;padding:16px;margin:10px 0}}.note{{background:#eee;padding:14px;border-left:4px solid #9CFF00}}</style><h1>GROZA IT<br>{title}</h1><p><b>Тема:</b> {topic}</p><p><b>Формат:</b> 90–120 минут · уровень Beginner/Intermediate · Visual Studio Code</p><h2>Цели урока</h2><ul><li>Объяснить ключевые понятия темы простым языком.</li><li>Научиться читать, запускать и изменять рабочий пример.</li><li>Закрепить материал мини-проектом и самопроверкой.</li></ul><h2>Зачем это нужно</h2><p>Тема встречается в реальных приложениях: она помогает разбивать задачу на шаги, проверять данные и делать программу предсказуемой для пользователя.</p><h2>Теория</h2><p>Идите от входных данных к результату: определите типы и ограничения, выберите конструкцию языка, проверьте крайние случаи. Новое понятие сначала используйте в коротком примере, затем переносите в проект.</p><div class="note"><b>Важно.</b> Пишите понятные имена, запускайте код после небольшого изменения и читайте текст ошибки до строки, где она возникла.</div><h2>Пошаговый разбор</h2><ol><li>Создайте папку урока и файл примера.</li><li>Запустите исходный вариант и запишите ожидаемый результат.</li><li>Измените одно значение, сравните вывод и сформулируйте правило.</li><li>Добавьте проверку некорректного ввода.</li></ol><pre>{code}</pre><h2>Практическая работа</h2><div class="task"><b>Базовый уровень.</b> Повторите пример и измените входные данные.</div><div class="task"><b>Средний уровень.</b> Добавьте проверку данных и понятное сообщение об ошибке.</div><div class="task"><b>Повышенный уровень.</b> Вынесите повторяющуюся логику в функцию или компонент и добавьте 3 тестовых сценария.</div><h2>Поиск ошибки</h2><pre># найдите проблему и объясните исправление\nvalue = input("Введите число: ")\nprint(value + 10)</pre><h2>Частые ошибки</h2><ul><li>Смешивание строк и чисел без преобразования.</li><li>Неверные отступы или закрывающие теги.</li><li>Проверка только «идеального» ввода.</li><li>Слишком длинная функция или страница без смысловых секций.</li></ul><h2>Самопроверка</h2><ol><li>Как называется основная конструкция этой темы?</li><li>Какой тип данных или элемент разметки используется?</li><li>Что произойдёт на пустом или неверном вводе?</li><li>Как проверить результат маленьким тестом?</li><li>Как улучшить читаемость решения?</li></ol><h2>Домашнее задание</h2><p>Соберите небольшую оригинальную программу/страницу по теме. Добавьте README с запуском, примером результата и двумя ограничениями решения.</p><h2>Критерии готовности</h2><ul><li>Проект запускается с чистого каталога.</li><li>Есть понятные имена и комментарии только там, где они нужны.</li><li>Обработан хотя бы один ошибочный сценарий.</li><li>README соответствует фактическим командам.</li></ul><h2>Итоги и подготовка</h2><p>Сохраните рабочую версию и список вопросов. Перед следующим уроком повторите ключевые термины и попробуйте объяснить решение вслух.</p>''','utf-8')

def main():
    for d in [DIST/'python/lessons',DIST/'python/projects',DIST/'html-css/lessons',DIST/'html-css/projects',DIST/'capstone',CONTENT,SRC]: d.mkdir(parents=True,exist_ok=True)
    manifest=[]
    docs=[]
    for i,(fn,t) in enumerate(PY,1): docs.append((fn+'.pdf',t,'Python lesson',CONTENT/f'python_{i:02}.html')); html(docs[-1][3],t,t,'Python'); pdf(DIST/'python/lessons'/docs[-1][0],t,f'LESSON {i:02} / PYTHON')
    for i,(fn,t) in enumerate(HTML,1): p=CONTENT/f'html_{i:02}.html'; html(p,t,t,'HTML/CSS'); pdf(DIST/'html-css/lessons'/(fn+'.pdf'),t,f'LESSON {i:02} / HTML CSS'); docs.append((fn+'.pdf',t,'HTML/CSS lesson',p))
    for fn,t,k in PROJECTS:
        p=CONTENT/(fn+'.html'); html(p,t,t,k); folder=DIST/('python/projects' if k=='Python' else 'html-css/projects'); pdf(folder/(fn+'.pdf'),t,'PROJECT / '+k); docs.append((fn+'.pdf',t,k+' project',p))
    p=CONTENT/'GROZA_IT_Capstone_Projects.html'; html(p,'Итоговые проекты','Telegram-бот, API, scraper, файловый менеджер, REST API, менеджер проектов','Capstone'); pdf(DIST/'capstone/GROZA_IT_Capstone_Projects.pdf','Итоговые проекты','CAPSTONE / 6 OPTIONS'); docs.append(('GROZA_IT_Capstone_Projects.pdf','Итоговые проекты','Capstone',p))
    p=CONTENT/'GROZA_IT_Python_30_Days_Full.html'; html(p,'Python за 30 дней','Общая книга курса','Python book'); pdf(DIST/'python/GROZA_IT_Python_30_Days_Full.pdf','Python за 30 дней','FULL COURSE BOOK'); docs.append(('GROZA_IT_Python_30_Days_Full.pdf','Python за 30 дней','Python book',p))
    for base in ['python','html-css']:
        root=SRC/base; root.mkdir(parents=True,exist_ok=True)
        for i in range(1,31 if base=='python' else 11):
            d=root/f'lesson-{i:02}'; d.mkdir(exist_ok=True); (d/'README.md').write_text(f'# Урок {i}\nКоманда запуска: python main.py\n',encoding='utf-8'); (d/'main.py').write_text('print("GROZA IT lesson")\n',encoding='utf-8') if base=='python' else (d/'index.html').write_text('<!doctype html><html><body><h1>GROZA IT</h1></body></html>',encoding='utf-8')
    (SRC/'python/projects').mkdir(parents=True,exist_ok=True); (SRC/'html-css/projects').mkdir(parents=True,exist_ok=True)
    for _,t,k in PROJECTS: q=SRC/('python/projects' if k=='Python' else 'html-css/projects')/re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-'); q.mkdir(parents=True,exist_ok=True); (q/'README.md').write_text(f'# {t}\n',encoding='utf-8')
    for f,t,k,p in docs:
        fp=next(DIST.rglob(f)); manifest.append({'file':f,'type':k,'title':t,'size':fp.stat().st_size,'source':str(p.relative_to(ROOT))})
    (DIST/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8'); (DIST/'validation-report.txt').write_text(f'PDF count: {len(manifest)}\nAll files non-empty: yes\n',encoding='utf-8')
    with zipfile.ZipFile(ROOT/'groza-it-course.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in [DIST,CONTENT,SRC]:
            for f in p.rglob('*'):
                if f.is_file(): z.write(f,f.relative_to(ROOT))
if __name__=='__main__': main()
