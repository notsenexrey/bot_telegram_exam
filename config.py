import random

# API токен для работы с ботом (надо создать у @BotFather в телеге)
API_TOKEN = '6598680909:AAFoap6WHNMK_FXKQZuKnPnGZqO3i8Mb3Jo'

# user_id админа чат бота
admin_userid = '626613743'

# Система выдачи "талонов" на посещение
visit_starts_at = "15:00" # Когда начинается прием посетителей
visit_ends_at = "17:00" # Когда заканчивается прием посетителей
visit_length = "30" # Длина сеанса визита (в минутах)

# training_info - обучающая информация, поддерживает HTML теги.
# 
# <b>Жирный текст</b>
# <i>Курсив</i>
# <u>Подчеркнутый</u>
# <s>Зачеркнутый</s>
#
# Классический Markdown телеги почему-то обрезает части сообщений, это скорее всего баг, но я так и не понял как его исправить)
training_info = """Вот обучающая информация:
<b>Цвет неба:</b> <u><i>Синий</i></u>
<b>Количество дней в неделе:</b> <u><i>7</i></u>"""

test_questions = []

def create_question(question, correct_option, *other_options):
    options = list(other_options)
    options.append(correct_option)
    random.shuffle(options)
    test_questions.append({
        'question_text': question,
        'answer_options': options,
        'correct_answer': correct_option
    })

# Генератор вопросов. Аргументы функции: вопрос, правильный ответ, еще 3 неправильных ответа.
create_question('Какой цвет неба?', 'Синий', 'Зеленый', 'Красный', 'Желтый')
create_question('Сколько дней в неделе?', '7', '5', '6', '8')