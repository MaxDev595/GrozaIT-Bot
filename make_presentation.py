from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

out = r"C:\Users\maksw\Desktop\GROZA IT презентация\Python_Course_Guide.pptx"
prs = Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]; dark=RGBColor(30,30,46); yellow=RGBColor(255,212,59); blue=RGBColor(75,142,232); white=RGBColor(245,245,245); dim=RGBColor(184,184,200)
def text(s,x,y,w,h,t,size=22,color=white,bold=False,align=PP_ALIGN.LEFT):
    box=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=box.text_frame; tf.word_wrap=True; p=tf.paragraphs[0]; p.alignment=align; r=p.add_run(); r.text=t; r.font.name='Calibri'; r.font.size=Pt(size); r.font.bold=bold; r.font.color.rgb=color; return box
def slide(title,subtitle,items,number):
    s=prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb=dark
    bar=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,prs.slide_width,Inches(.22)); bar.fill.solid(); bar.fill.fore_color.rgb=yellow; bar.line.fill.background()
    text(s,.7,.5,11,.7,title,34,white,True); text(s,.7,1.25,11,.45,subtitle,17,yellow)
    y=1.9
    for item in items:
        text(s,.9,y,11,0.65,'•  '+item,20,white); y+=.78
    text(s,12.1,7.05,.8,.25,f'{number} / 10',11,dim,False,PP_ALIGN.RIGHT)
    return s
s=prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb=dark
bar=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,prs.slide_width,Inches(.25)); bar.fill.solid(); bar.fill.fore_color.rgb=yellow; bar.line.fill.background()
text(s,1.1,2.2,8,1.3,'Гайд по прохождению\nкурса Python',44,white,True); text(s,1.1,4.4,8,.5,'Как учиться эффективно и дойти до конца',22,dim); text(s,1.1,5.5,7,.4,'Добро пожаловать на курс!',18,yellow,True); text(s,9.2,2.2,3.3,1.8,'🐍\nPython\nDeveloper',28,yellow,True,PP_ALIGN.CENTER); text(s,12.1,7.05,.8,.25,'1 / 10',11,dim,False,PP_ALIGN.RIGHT)
slide('Как устроен курс?','Структура обучения',['30 последовательных уроков — от основ до своих программ','Теория, примеры кода и практические задания','3 промежуточных проекта и итоговый Task Manager','Бонусный курс HTML и CSS для создания сайтов'],2)
slide('Как правильно проходить уроки?','Рекомендуемый порядок',['1. Изучи теорию','2. Разбери примеры и напиши код сам','3. Выполни практические задания','4. Не переходи дальше, пока не понял тему','Главное — понимание материала, а не скорость'],3)
slide('Правила эффективного обучения','Что помогает прогрессировать',['Не копируй код без понимания','Не заучивай всё подряд — понимай логику','Обязательно выполняй практику','Экспериментируй и меняй примеры','Фиксируй вопросы и ошибки'],4)
slide('Что делать, если не получается?','Ошибки — нормальная часть обучения',['Перечитай теорию','Ещё раз посмотри примеры','Попробуй самостоятельно найти ошибку','Спроси ИИ или поддержку','Разбирайся в причине, а не только копируй решение'],5)
slide('Если хочется бросить обучение','У каждого свой темп',['Не нужно проходить несколько уроков в день','Снизь нагрузку, если устал','20 минут практики лучше, чем ничего','После перерыва вернись к последнему уроку','Не начинай всё заново'],6)
slide('Как использовать ИИ?','ИИ — помощник, а не замена знаниям',['Попроси объяснить непонятную тему простыми словами','Покажи ошибку и попроси разобрать её','Попроси дополнительный пример','Плохо: «Напиши программу за меня»','Хорошо: «Объясни, почему мой код не работает»'],7)
slide('Что делать после курса?','30 уроков — это начало следующего этапа',['Повтори сложные темы и переделай проекты','Заверши Task Manager','Пройди бонусный HTML и CSS','Изучи Flask или FastAPI','Объединяй знания в собственные проекты'],8)
slide('Твой дальнейший путь','Развитие Python-разработчика',['Создавай собственные проекты','Собери портфолио и загрузи работы на GitHub','Изучи базы данных, Git, API и backend','Не пытайся изучить всё одновременно','Постепенно усложняй проекты'],9)
slide('Финал','Главные мысли курса',['Не бойся ошибок','Не сравнивай себя с другими','Сложные темы требуют времени и практики','Используй поддержку и ИИ с пользой','Самое главное — не останавливаться!'],10)
prs.save(out); print(out)
