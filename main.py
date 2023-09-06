import logging
from aiogram import Bot, Dispatcher, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from book_appointment import TimeSlotSystem
import config

bot = Bot(token=config.API_TOKEN)
storage = MemoryStorage() # Локальное хранилище для состояний диалогов с юзерами
dp = Dispatcher(bot, storage=storage)
logging.basicConfig(level=logging.INFO)

# Клавиатура с командами для главного меню бота
start_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
start_keyboard.add("Получить обучающую информацию", "Записаться на визит")
start_keyboard.add("Связь с администратором", "Задать вопрос")

# Тестовые вопросы
questions = config.test_questions

# Состояния диалогов (для прохождения теста и получения вопроса от юзера через бота)
class TestStates(StatesGroup):
    waiting_for_answer = State()
    waiting_for_question = State()
    waiting_for_choosing_visit_time = State()

# Главное меню бота
@dp.message_handler(commands=['start'])
async def on_start(message: types.Message):
    await bot.send_message(message.chat.id, "Привет! Я - бот для обучения персонала.\nДля начала, ты можешь нажать кнопку 'Получить обучающую информацию', чтобы подготовиться к тесту.\n\nТест состоит из 10 вопросов с 4 вариантами ответа в каждом. В каждом вопросе только один правильный ответ.\n\nЕсли у тебя возникли вопросы, воспользуйся командами 'Связь с администратором' или 'Задать вопрос'.", reply_markup=start_keyboard)

# Обработчик для получения обучающей информации
@dp.message_handler(lambda message: message.text == "Получить обучающую информацию")
async def get_training_info(message: types.Message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add("Пройти тестирование") 
    await bot.send_message(message.chat.id, config.training_info, reply_markup=keyboard, parse_mode=types.ParseMode.HTML)

# Функция для поиска следующего вопроса и отправки его пользователю
async def send_question(chat_id, question_index, was_previous_correct=None):
    question = questions[question_index]
    question_text = question['question_text']
    answer_options = question['answer_options']

    # Клавиатура с вариантами ответов
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for option in answer_options:
        keyboard.add(option)

    # Отправляем вопрос и клавиатуру
    await bot.send_message(chat_id, f"{'' if was_previous_correct is None else ('Правильный ответ! ' if (was_previous_correct == True) else 'Неправильный ответ! ')}{question_text}", reply_markup=keyboard)

# Рекурсивный процесс прохождения тестирования
@dp.message_handler(state=TestStates.waiting_for_answer)
async def process_answer(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        question_index = data['question_index']
        correct_answers = data['correct_answers']

        correct_answer = questions[question_index]['correct_answer']
        is_answer_correct = message.text == correct_answer
        if is_answer_correct:
            correct_answers += 1

        question_index += 1
        data['question_index'] = question_index
        data['correct_answers'] = correct_answers

        if question_index < len(questions):
            await send_question(message.chat.id, question_index, is_answer_correct)
        else:
            await message.answer(
                f"Тестирование завершено. Вы правильно ответили на {correct_answers} из {len(questions)} вопросов.",
                reply_markup=start_keyboard,
            )
            await state.finish()

# Обработчик для начала прохождения тестирования
@dp.message_handler(lambda message: message.text == "Пройти тестирование")
async def start_test(message: types.Message, state: FSMContext):
    await message.answer("Начнем тестирование! Ответьте на первый вопрос.")
    await state.update_data(question_index=0)
    await state.update_data(correct_answers=0)
    await TestStates.waiting_for_answer.set()
    await send_question(message.chat.id, 0)

visit_book = TimeSlotSystem(config.visit_starts_at, config.visit_ends_at, config.visit_length)

@dp.message_handler(state=TestStates.waiting_for_choosing_visit_time)
async def choosing_visit_time(message: types.Message, state: FSMContext):
    slot_id = visit_book.find_slot_id_by_time_range(message.text)
    if slot_id is None:
        await message.reply("Выберите корректное время посещения из представленных вариантов.")
    else:
        if visit_book.book_time_slot(slot_id, message.from_user.id) is None:
            await message.reply(f"Произошла ошибка при записи на время {message.text}. Обратитесь к администратору бота!", reply_markup=start_keyboard)
        else:
            await message.reply(f"Вы успешно записались на {visit_book.get_time_range_by_slot_id(slot_id)}.", reply_markup=start_keyboard)
        await state.finish()
        
# Обработчик для записи на визит
@dp.message_handler(lambda message: message.text == "Записаться на визит")
async def book_appointment(message: types.Message):
    if visit_book.is_user_already_signed(message.from_user.id):
        slot_id = visit_book.get_slot_by_userid(message.from_user.id)
        await message.reply(f"Вы уже записаны на {visit_book.get_time_range_by_slot_id(slot_id)}.", reply_markup=start_keyboard)
        return
    await TestStates.waiting_for_choosing_visit_time.set()
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    free_time_slots = visit_book.get_free_time_slots()
    if len(free_time_slots) == 0:
        await message.reply("К сожалению, в блишайшее время записаться на посещение не удастся. Попробуйте на следующий день.")
    for slot_id in free_time_slots:
        keyboard.add(visit_book.get_time_range_by_slot_id(slot_id))
    await message.reply("Выберите время посещения.", reply_markup=keyboard)
    
user_questions = {}

# Обработчик для связи с администратором
@dp.message_handler(lambda message: message.text == "Связь с администратором")
async def contact_admin(message: types.Message):
    await message.reply('@senexrey')
    await message.answer_contact('+79991234567', 'Admin', 'Bot', False, True)

# Обработчик для отправки вопроса администратору бота
@dp.message_handler(lambda message: message.text == "Задать вопрос")
async def ask_admin(message: types.Message):
    await TestStates.waiting_for_question.set()
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add("Отмена") 
    await message.reply("Ваше следующее сообщение будет передано администратору бота.", reply_markup=keyboard)

# Обработчик вопроса
@dp.message_handler(state=TestStates.waiting_for_question)
async def process_asking_admin(message: types.Message, state: FSMContext):
    if message.text == "Отмена":
        await message.reply("Действие отменено, вопрос не был отправлен администратору бота!", reply_markup=start_keyboard)
    else:
        # Получаем chat_id и имя пользователя
        user_chat_id = message.chat.id
        user_username = message.from_user.username
        
        # Определяем администратора (здесь по username)
        admin_username = config.admin_userid
        
        if admin_username:            
            # Отправляем вопрос администратору
            msg = await bot.send_message(admin_username, f"<b>Пользователь @{user_username} задал вопрос:</b>\n{message.html_text}", parse_mode=types.ParseMode.HTML)

            # Сохраняем информацию о вопросе пользователя
            user_questions[msg.message_id] = {
                'chat_id': user_chat_id,
                'message_id': message.message_id
            }

            await message.reply("Ваш вопрос был передан администратору бота!", reply_markup=start_keyboard)
        else:
            await message.reply("Администратор бота не найден. Вопрос не может быть отправлен.", reply_markup=start_keyboard)

    await state.finish()

# Обработчик для ответа администратора
@dp.message_handler(lambda message: message.reply_to_message is not None and message.reply_to_message.message_id in user_questions.keys())
async def process_admin_response(message: types.Message):
    # Отправляем ответ пользователю
    replied_to_message = message.reply_to_message.message_id
    answer_data = user_questions[replied_to_message]
    chat_id = answer_data['chat_id']
    await bot.send_message(chat_id, f"<b>Ответ от администратора</b>:\n{ message.html_text }", parse_mode=types.ParseMode.HTML)

if __name__ == '__main__':
    from aiogram import executor
    executor.start_polling(dp, on_startup=None)