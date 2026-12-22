from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from pathlib import Path

OUT = Path('.')
font = Path('C:/Windows/Fonts/arial.ttf')
bold = Path('C:/Windows/Fonts/arialbd.ttf')
if font.exists(): pdfmetrics.registerFont(TTFont('Arial', str(font)))
if bold.exists(): pdfmetrics.registerFont(TTFont('Arial-Bold', str(bold)))
FONT = 'Arial' if font.exists() else 'Helvetica'
styles = getSampleStyleSheet(); title=ParagraphStyle('title', parent=styles['Title'], fontName=FONT, fontSize=18, alignment=TA_CENTER, textColor=colors.HexColor('#222222'), spaceAfter=16); body=ParagraphStyle('body', parent=styles['BodyText'], fontName=FONT, fontSize=10, leading=14, spaceAfter=7)
docs = {
'privacy_policy.pdf': ('Политика конфиденциальности GROZA IT', '''Дата публикации: 22.12.2026<br/><br/>GROZA IT уважает конфиденциальность пользователей и защищает предоставляемую информацию.<br/><br/><b>Какие данные обрабатываются:</b> имя пользователя в Telegram, Telegram ID, добровольно предоставленные контакты, сведения о заказах и платежах, сообщения в поддержку.<br/><br/><b>Цели:</b> обработка заказов и платежей, предоставление доступа к курсам, поддержка, уведомления и предотвращение мошенничества.<br/><br/>Данные передаются платёжным и техническим сервисам только в необходимом объёме. GROZA IT не продаёт персональные данные третьим лицам.<br/><br/>Пользователь может обратиться в поддержку для получения, исправления или удаления данных в случаях, предусмотренных законом. Политика может обновляться, актуальная версия размещается на официальных ресурсах GROZA IT.'''),
'public_offer.pdf': ('Публичная оферта GROZA IT', '''Дата публикации: 22.12.2026<br/><br/>Настоящий документ является предложением GROZA IT заключить договор на приобретение цифровых образовательных продуктов. Оплата заказа означает согласие с офертой.<br/><br/><b>Предмет:</b> курсы Python, HTML и CSS, практические задания, проекты и вспомогательные материалы.<br/><br/><b>Оплата и доступ:</b> стоимость указывается до оплаты. После подтверждения оплаты доступ предоставляется через Telegram-бот, канал или другие цифровые способы доставки.<br/><br/>GROZA IT обязуется предоставить оплаченные материалы и техническую поддержку. Покупатель обязуется не распространять материалы без разрешения.<br/><br/>GROZA IT не гарантирует конкретный доход или трудоустройство: результат зависит от самостоятельной работы. Оферта регулируется законодательством Республики Казахстан.'''),
'user_agreement.pdf': ('Пользовательское соглашение GROZA IT', '''Дата публикации: 22.12.2026<br/><br/>Использование сайта, Telegram-бота и материалов GROZA IT означает согласие с настоящими правилами.<br/><br/>Учебные материалы предназначены для личного образовательного использования: тексты, видео, код, задания и проекты.<br/><br/><b>Запрещено:</b> перепродавать материалы, публиковать их открыто, передавать доступ третьим лицам, копировать и распространять материалы без разрешения, использовать сервис для мошенничества или нарушения закона.<br/><br/>При нарушении правил GROZA IT может ограничить доступ. Приобретение курса не передаёт исключительные права на его содержимое. Соглашение может обновляться.'''),
'refund_policy.pdf': ('Политика возврата средств GROZA IT', '''Дата публикации: 22.12.2026<br/><br/>Покупатель может обратиться за возвратом, если оплата произведена, но доступ не предоставлен по вине магазина, материалы повреждены и проблема не устранена, произошло повторное списание или GROZA IT не может предоставить продукт.<br/><br/>Каждое обращение рассматривается индивидуально. Получение доступа само по себе не лишает покупателя законных прав. Отсутствие ожидаемого результата обучения не означает автоматического возврата.<br/><br/>Для обращения нужны подтверждение оплаты, продукт, дата покупки и причина. Заявки рассматриваются в течение 3 рабочих дней. Возврат выполняется по возможности тем же способом оплаты.<br/><br/>Политика не ограничивает права покупателей по законодательству Республики Казахстан.''')}
for filename, (heading, content) in docs.items():
    story=[Paragraph(heading,title)]
    for part in content.split('<br/><br/>'): story.extend([Paragraph(part,body), Spacer(1,4)])
    SimpleDocTemplate(str(OUT/filename), pagesize=A4, rightMargin=45,leftMargin=45,topMargin=45,bottomMargin=45).build(story)
print('PDF documents created')
