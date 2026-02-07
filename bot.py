import logging
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes
)

BOT_TOKEN = "8480743969:AAFZkWDKsYI-3CFSgx-KTBAgKSVbwdni0JI"
logging.basicConfig(level=logging.INFO)

user_data = {}

FOOD_DATABASE = {
    "похудение": {
        "завтрак": [
            {"name": "Овсянка на воде с ягодами", "calories": 250, "allergens": []},
            {"name": "Омлет с овощами", "calories": 300, "allergens": ["яйца"]},
            {"name": "Творог с фруктами", "calories": 200, "allergens": ["лактоза"]},
            {"name": "Гречневая каша", "calories": 280, "allergens": []},
            {"name": "Яичница с помидорами", "calories": 250, "allergens": ["яйца"]}
        ],
        "обед": [
            {"name": "Куриная грудка с гречкой", "calories": 400, "allergens": []},
            {"name": "Овощной суп с курицей", "calories": 350, "allergens": []},
            {"name": "Рыба на пару с овощами", "calories": 300, "allergens": ["морепродукты"]},
            {"name": "Индейка с овощами", "calories": 320, "allergens": []},
            {"name": "Чечевичный суп", "calories": 280, "allergens": []}
        ],
        "ужин": [
            {"name": "Салат с тунцом", "calories": 280, "allergens": ["морепродукты"]},
            {"name": "Овощи на гриле с тофу", "calories": 220, "allergens": []},
            {"name": "Томатный суп-пюре", "calories": 180, "allergens": []},
            {"name": "Куриный салат", "calories": 250, "allergens": []},
            {"name": "Овощное рагу", "calories": 200, "allergens": []}
        ],
        "перекус": [
            {"name": "Яблоко", "calories": 100, "allergens": []},
            {"name": "Греческий йогурт", "calories": 150, "allergens": ["лактоза"]},
            {"name": "Горсть миндаля", "calories": 200, "allergens": ["орехи"]},
            {"name": "Банан", "calories": 120, "allergens": []},
            {"name": "Морковные палочки", "calories": 80, "allergens": []}
        ]
    },
    "набор массы": {
        "завтрак": [
            {"name": "Сырники с фруктами", "calories": 450, "allergens": ["лактоза", "яйца"]},
            {"name": "Омлет с сыром и ветчиной", "calories": 500, "allergens": ["яйца", "лактоза"]},
            {"name": "Творог с бананом и орехами", "calories": 400, "allergens": ["лактоза", "орехи"]},
            {"name": "Тосты с авокадо и яйцом", "calories": 420, "allergens": ["яйца", "глютен"]},
            {"name": "Овсянка с орехами и медом", "calories": 380, "allergens": ["орехи", "мед"]}
        ],
        "обед": [
            {"name": "Паста с курицей в томатном соусе", "calories": 550, "allergens": ["глютен"]},
            {"name": "Говядина с рисом и овощами", "calories": 600, "allergens": []},
            {"name": "Куриные котлеты с картофелем", "calories": 500, "allergens": []},
            {"name": "Рис с креветками", "calories": 480, "allergens": ["морепродукты"]},
            {"name": "Бобовое рагу", "calories": 450, "allergens": []}
        ],
        "ужин": [
            {"name": "Творожная запеканка", "calories": 350, "allergens": ["лактоза", "яйца"]},
            {"name": "Рыбная запеканка с овощами", "calories": 300, "allergens": ["морепродукты"]},
            {"name": "Курица тушеная с овощами", "calories": 320, "allergens": []},
            {"name": "Говядина с гречкой", "calories": 380, "allergens": []},
            {"name": "Стейк из лосося", "calories": 350, "allergens": ["морепродукты"]}
        ],
        "перекус": [
            {"name": "Протеиновый коктейль", "calories": 350, "allergens": ["лактоза"]},
            {"name": "Ореховая смесь", "calories": 300, "allergens": ["орехи"]},
            {"name": "Бутерброд с авокадо и яйцом", "calories": 250, "allergens": ["яйца", "глютен"]},
            {"name": "Сырные палочки", "calories": 200, "allergens": ["лактоза"]},
            {"name": "Йогурт с медом", "calories": 180, "allergens": ["лактоза", "мед"]}
        ]
    }
}

ALLERGIES_LIST = ["лактоза", "глютен", "орехи", "морепродукты", "яйца", "мед"]


def filter_foods_by_allergies(foods_list, user_allergies):
    safe_foods = []

    for food in foods_list:
        food_allergens = food.get("allergens", [])
        has_allergen = False

        for allergen in food_allergens:
            if allergen in user_allergies:
                has_allergen = True
                break

        if not has_allergen:
            safe_foods.append(food)

    return safe_foods


def generate_daily_menu(diet_type, user_allergies):
    menu = {}
    total_calories = 0

    for meal_type, foods in FOOD_DATABASE[diet_type].items():
        safe_foods = filter_foods_by_allergies(foods, user_allergies)

        if safe_foods:
            selected_food = random.choice(safe_foods)
            menu[meal_type] = selected_food
            total_calories += selected_food["calories"]
        else:
            selected_food = random.choice(foods)
            menu[meal_type] = selected_food
            total_calories += selected_food["calories"]

    return menu, total_calories


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    if user_id not in user_data:
        user_data[user_id] = {
            "name": user.first_name,
            "allergies": [],
            "diet_type": None,
            "menu": None
        }

    keyboard = []
    for allergy in ALLERGIES_LIST:
        if allergy in user_data[user_id]["allergies"]:
            keyboard.append([InlineKeyboardButton(f"✅ {allergy} (выбрано)", callback_data=f"toggle_{allergy}")])
        else:
            keyboard.append([InlineKeyboardButton(f"{allergy}", callback_data=f"toggle_{allergy}")])

    keyboard.append([InlineKeyboardButton("🚫 Нет аллергий", callback_data="no_allergies")])
    keyboard.append([InlineKeyboardButton("✅ Завершить выбор", callback_data="finish_allergies")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"Привет, {user.first_name}!\n\n"
        "*Бот для составления диет с учетом аллергий*\n\n"
        "*Сначала укажите ваши аллергии:*\n"
        "Нажмите на аллергию, чтобы выбрать/убрать\n\n"
        "• Лактоза - молочные продукты\n"
        "• Глютен - хлеб, макароны\n"
        "• Орехи - все виды орехов\n"
        "• Морепродукты - рыба, креветки\n"
        "• Яйца - яичные продукты\n"
        "• Мед - продукты с медом",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_data:
        await update.message.reply_text("Напишите /start чтобы начать")
        return

    user_allergies = user_data[user_id]["allergies"]

    allergies_info = ""
    if user_allergies:
        allergies_info = f"\n*Ваши аллергии:* {', '.join(user_allergies)}\n"

    keyboard = [
        [InlineKeyboardButton("Сгенерировать диету для похудения", callback_data="generate_weight_loss")],
        [InlineKeyboardButton("Сгенерировать диету для набора массы", callback_data="generate_weight_gain")],
        [InlineKeyboardButton("Показать базу блюд", callback_data="show_food_database")],
        [InlineKeyboardButton("Изменить аллергии", callback_data="change_allergies")],
        [InlineKeyboardButton("Мое текущее меню", callback_data="my_current_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"*Главное меню*{allergies_info}\n\n"
        "Выберите опцию:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def handle_allergy_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    if user_id not in user_data:
        user_data[user_id] = {"allergies": [], "name": query.from_user.first_name}

    if data == "no_allergies":
        user_data[user_id]["allergies"] = []
        await query.edit_message_text(
            "✅ Выбрано: нет аллергий\n\n"
            "Я буду рекомендовать все блюда из базы.\n\n"
            "Переходим к выбору диеты...",
            parse_mode='Markdown'
        )
        await show_diet_selection_after_allergies(query)
        return

    elif data == "finish_allergies":
        allergies_list = user_data[user_id]["allergies"]

        if allergies_list:
            allergies_text = "\n".join([f"• {a}" for a in allergies_list])
            message = f"✅ *Аллергии сохранены:*\n\n{allergies_text}\n\nЯ буду избегать этих продуктов."
        else:
            message = "✅ *Информация сохранена*\n\nУ вас нет аллергий."

        await query.edit_message_text(
            f"{message}\n\nПереходим к выбору диеты...",
            parse_mode='Markdown'
        )
        await show_diet_selection_after_allergies(query)
        return

    elif data.startswith("toggle_"):
        allergy = data.replace("toggle_", "")

        if allergy in user_data[user_id]["allergies"]:
            user_data[user_id]["allergies"].remove(allergy)
        else:
            user_data[user_id]["allergies"].append(allergy)

        keyboard = []
        for a in ALLERGIES_LIST:
            if a in user_data[user_id]["allergies"]:
                keyboard.append([InlineKeyboardButton(f"✅ {a} (выбрано)", callback_data=f"toggle_{a}")])
            else:
                keyboard.append([InlineKeyboardButton(f"{a}", callback_data=f"toggle_{a}")])

        keyboard.append([InlineKeyboardButton("🚫 Нет аллергий", callback_data="no_allergies")])
        keyboard.append([InlineKeyboardButton("✅ Завершить выбор", callback_data="finish_allergies")])

        reply_markup = InlineKeyboardMarkup(keyboard)

        current_allergies = user_data[user_id]["allergies"]
        if current_allergies:
            status = f"✅ Выбрано аллергий: {len(current_allergies)}\n{', '.join(current_allergies)}"
        else:
            status = "⚠️ Аллергии не выбраны"

        await query.edit_message_text(
            f"*Выбор аллергий*\n\n{status}\n\n"
            "Нажмите на аллергию чтобы выбрать/убрать:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )


async def show_diet_selection_after_allergies(query):
    keyboard = [
        [InlineKeyboardButton("Диета для похудения", callback_data="generate_weight_loss")],
        [InlineKeyboardButton("Диета для набора массы", callback_data="generate_weight_gain")],
        [InlineKeyboardButton("Изменить аллергии", callback_data="change_allergies")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.message.reply_text(
        "*Выберите тип диеты:*\n\n"
        "*Похудение* - низкокалорийная диета\n"
        "*Набор массы* - высокобелковая диета\n\n"
        "Я сгенерирую меню с учетом ваших аллергий!",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def generate_weight_loss_diet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in user_data:
        await query.edit_message_text("Сначала напишите /start")
        return

    user_allergies = user_data[user_id]["allergies"]

    menu, total_calories = generate_daily_menu("похудение", user_allergies)

    user_data[user_id]["menu"] = menu
    user_data[user_id]["diet_type"] = "похудение"

    message = "*ДИЕТА ДЛЯ ПОХУДЕНИЯ*\n\n"
    message += "*Ваше персональное меню на день:*\n\n"

    meal_times = {"завтрак": "8:00", "обед": "13:00", "ужин": "19:00", "перекус": "11:00/16:00"}

    for meal_type, food in menu.items():
        meal_time = meal_times.get(meal_type, "")
        allergens_info = ""

        if food["allergens"]:
            dangerous_allergens = [a for a in food["allergens"] if a in user_allergies]
            if dangerous_allergens:
                allergens_info = f"\n   ⚠️ *ВНИМАНИЕ:* содержит {', '.join(dangerous_allergens)}!"
            else:
                allergens_info = f"\n   (содержит: {', '.join(food['allergens'])})"

        message += f"*{meal_type.upper()} ({meal_time}):*\n"
        message += f"• {food['name']} - {food['calories']} ккал{allergens_info}\n\n"

    message += f"*Всего калорий за день:* {total_calories} ккал\n\n"

    if user_allergies:
        message += f"✅ *Учтены ваши аллергии:* {', '.join(user_allergies)}\n\n"

    all_foods_count = sum(len(foods) for foods in FOOD_DATABASE["похудение"].values())
    safe_foods_count = sum(
        len(filter_foods_by_allergies(foods, user_allergies))
        for foods in FOOD_DATABASE["похудение"].values()
    )

    message += f"*Статистика подбора:*\n"
    message += f"• Всего блюд в базе: {all_foods_count}\n"
    message += f"• Безопасных для вас: {safe_foods_count}\n"

    if user_allergies:
        message += f"• Исключено из-за аллергий: {all_foods_count - safe_foods_count}\n"

    message += "\n*Рекомендации:*\n"
    message += "• Пейте 2 литра воды в день\n"
    message += "• 30 минут физической активности\n"
    message += "• Спите 7-8 часов\n\n"

    message += "*Чтобы сгенерировать новое меню, нажмите кнопку еще раз*"

    keyboard = [
        [InlineKeyboardButton("Сгенерировать новое меню", callback_data="generate_weight_loss")],
        [InlineKeyboardButton("Попробовать набор массы", callback_data="generate_weight_gain")],
        [InlineKeyboardButton("База блюд", callback_data="show_food_database")],
        [InlineKeyboardButton("Главное меню", callback_data="back_to_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        message,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def generate_weight_gain_diet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in user_data:
        await query.edit_message_text("Сначала напишите /start")
        return

    user_allergies = user_data[user_id]["allergies"]

    menu, total_calories = generate_daily_menu("набор массы", user_allergies)

    user_data[user_id]["menu"] = menu
    user_data[user_id]["diet_type"] = "набор массы"

    message = "*ДИЕТА ДЛЯ НАБОРА МАССЫ*\n\n"
    message += "*Ваше персональное меню на день:*\n\n"

    meal_times = {"завтрак": "8:00", "обед": "13:00", "ужин": "19:00", "перекус": "11:00/16:00"}

    for meal_type, food in menu.items():
        meal_time = meal_times.get(meal_type, "")
        allergens_info = ""

        if food["allergens"]:
            dangerous_allergens = [a for a in food["allergens"] if a in user_allergies]
            if dangerous_allergens:
                allergens_info = f"\n   ⚠️ *ВНИМАНИЕ:* содержит {', '.join(dangerous_allergens)}!"
            else:
                allergens_info = f"\n   (содержит: {', '.join(food['allergens'])})"

        message += f"*{meal_type.upper()} ({meal_time}):*\n"
        message += f"• {food['name']} - {food['calories']} ккал{allergens_info}\n\n"

    message += f"*Всего калорий за день:* {total_calories} ккал\n\n"

    if user_allergies:
        message += f"✅ *Учтены ваши аллергии:* {', '.join(user_allergies)}\n\n"

    all_foods_count = sum(len(foods) for foods in FOOD_DATABASE["набор массы"].values())
    safe_foods_count = sum(
        len(filter_foods_by_allergies(foods, user_allergies))
        for foods in FOOD_DATABASE["набор массы"].values()
    )

    message += f"*Статистика подбора:*\n"
    message += f"• Всего блюд в базе: {all_foods_count}\n"
    message += f"• Безопасных для вас: {safe_foods_count}\n"

    if user_allergies:
        message += f"• Исключено из-за аллергий: {all_foods_count - safe_foods_count}\n"

    message += "\n*Рекомендации:*\n"
    message += "• Ешьте каждые 3-4 часа\n"
    message += "• 2 грамма белка на кг веса\n"
    message += "• Силовые тренировки 3-4 раза в неделю\n\n"

    message += "*Чтобы сгенерировать новое меню, нажмите кнопку еще раз*"

    keyboard = [
        [InlineKeyboardButton("Сгенерировать новое меню", callback_data="generate_weight_gain")],
        [InlineKeyboardButton("Попробовать похудение", callback_data="generate_weight_loss")],
        [InlineKeyboardButton("База блюд", callback_data="show_food_database")],
        [InlineKeyboardButton("Главное меню", callback_data="back_to_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        message,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def show_food_database(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    user_allergies = user_data.get(user_id, {}).get("allergies", [])

    keyboard = [
        [InlineKeyboardButton("Блюда для похудения", callback_data="show_foods_weight_loss")],
        [InlineKeyboardButton("Блюда для набора массы", callback_data="show_foods_weight_gain")],
        [InlineKeyboardButton("Главное меню", callback_data="back_to_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    allergies_info = ""
    if user_allergies:
        allergies_info = f"\n⚠️ *Ваши аллергии:* {', '.join(user_allergies)}\n"

    await query.edit_message_text(
        f"🍎 *База блюд*{allergies_info}\n\n"
        "Выберите категорию:\n\n"
        "• *Для похудения* - 20 низкокалорийных блюд\n"
        "• *Для набора массы* - 20 высокобелковых блюд\n\n"
        "Блюда фильтруются по вашим аллергиям!",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def show_foods_weight_loss(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    user_allergies = user_data.get(user_id, {}).get("allergies", [])

    message = "*БЛЮДА ДЛЯ ПОХУДЕНИЯ*\n\n"

    total_count = 0
    safe_count = 0

    for meal_type, foods in FOOD_DATABASE["похудение"].items():
        message += f"*{meal_type.upper()}:*\n"

        safe_foods = filter_foods_by_allergies(foods, user_allergies)
        total_count += len(foods)
        safe_count += len(safe_foods)

        if safe_foods:
            for food in safe_foods:
                allergens_info = ""
                if food["allergens"]:
                    allergens_info = f" (⚠️ содержит: {', '.join(food['allergens'])})"
                message += f"• {food['name']} - {food['calories']} ккал{allergens_info}\n"
        else:
            message += "• ❌ Нет безопасных блюд (из-за аллергий)\n"

        message += "\n"

    message += f"*Статистика:*\n"
    message += f"• Всего блюд: {total_count}\n"
    message += f"• Безопасных для вас: {safe_count}\n"

    if user_allergies:
        message += f"• Скрыто из-за аллергий: {total_count - safe_count}\n"

    keyboard = [
        [InlineKeyboardButton("Блюда для набора массы", callback_data="show_foods_weight_gain")],
        [InlineKeyboardButton("Назад к выбору", callback_data="show_food_database")],
        [InlineKeyboardButton("Главное меню", callback_data="back_to_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        message,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def show_foods_weight_gain(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    user_allergies = user_data.get(user_id, {}).get("allergies", [])

    message = "*БЛЮДА ДЛЯ НАБОРА МАССЫ*\n\n"

    total_count = 0
    safe_count = 0

    for meal_type, foods in FOOD_DATABASE["набор массы"].items():
        message += f"*{meal_type.upper()}:*\n"

        safe_foods = filter_foods_by_allergies(foods, user_allergies)
        total_count += len(foods)
        safe_count += len(safe_foods)

        if safe_foods:
            for food in safe_foods:
                allergens_info = ""
                if food["allergens"]:
                    allergens_info = f" (⚠️ содержит: {', '.join(food['allergens'])})"
                message += f"• {food['name']} - {food['calories']} ккал{allergens_info}\n"
        else:
            message += "• ❌ Нет безопасных блюд (из-за аллергий)\n"

        message += "\n"

    message += f"*Статистика:*\n"
    message += f"• Всего блюд: {total_count}\n"
    message += f"• Безопасных для вас: {safe_count}\n"

    if user_allergies:
        message += f"• Скрыто из-за аллергий: {total_count - safe_count}\n"

    keyboard = [
        [InlineKeyboardButton("Блюда для похудения", callback_data="show_foods_weight_loss")],
        [InlineKeyboardButton("Назад к выбору", callback_data="show_food_database")],
        [InlineKeyboardButton("Главное меню", callback_data="back_to_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        message,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def change_allergies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in user_data:
        user_data[user_id] = {"allergies": []}

    keyboard = []
    for allergy in ALLERGIES_LIST:
        if allergy in user_data[user_id]["allergies"]:
            keyboard.append([InlineKeyboardButton(f"✅ {allergy} (выбрано)", callback_data=f"change_{allergy}")])
        else:
            keyboard.append([InlineKeyboardButton(f"{allergy}", callback_data=f"change_{allergy}")])

    keyboard.append([InlineKeyboardButton("🚫 Убрать все аллергии", callback_data="remove_all_allergies")])
    keyboard.append([InlineKeyboardButton("✅ Сохранить", callback_data="save_allergy_changes")])
    keyboard.append([InlineKeyboardButton("Главное меню", callback_data="back_to_menu")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    current_allergies = user_data[user_id]["allergies"]
    if current_allergies:
        current_text = f"Текущие аллергии: {', '.join(current_allergies)}"
    else:
        current_text = "Текущие аллергии: нет"

    await query.edit_message_text(
        f"*Изменение аллергий*\n\n{current_text}\n\n"
        "Нажмите на аллергию чтобы изменить:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def handle_allergy_change(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    if data == "remove_all_allergies":
        user_data[user_id]["allergies"] = []

    elif data.startswith("change_"):
        allergy = data.replace("change_", "")

        if allergy in user_data[user_id]["allergies"]:
            user_data[user_id]["allergies"].remove(allergy)
        else:
            user_data[user_id]["allergies"].append(allergy)

    await change_allergies(update, context)


async def save_allergy_changes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    allergies_list = user_data[user_id]["allergies"]

    if allergies_list:
        message = f"*Изменения сохранены!*\n\nНовые аллергии:\n" + "\n".join([f"• {a}" for a in allergies_list])
    else:
        message = "*Изменения сохранены!*\n\nУ вас нет аллергий."

    await query.edit_message_text(
        f"{message}\n\nМожете сгенерировать новое меню с учетом изменений.",
        parse_mode='Markdown'
    )

    await show_diet_selection_after_allergies(query)


async def my_current_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in user_data or "menu" not in user_data[user_id] or not user_data[user_id]["menu"]:
        await query.edit_message_text(
            "*У вас нет сохраненного меню*\n\n"
            "Сначала сгенерируйте диету!",
            parse_mode='Markdown'
        )
        return

    menu = user_data[user_id]["menu"]
    diet_type = user_data[user_id].get("diet_type", "неизвестно")

    if diet_type == "похудение":
        title = "*ВАША ТЕКУЩАЯ ДИЕТА (ПОХУДЕНИЕ)*"
        button = "generate_weight_loss"
    else:
        title = "*ВАША ТЕКУЩАЯ ДИЕТА (НАБОР МАССЫ)*"
        button = "generate_weight_gain"

    message = f"{title}\n\n"
    message += "*Ваше меню на день:*\n\n"

    total_calories = 0
    for meal_type, food in menu.items():
        message += f"*{meal_type.upper()}:*\n"
        message += f"• {food['name']} - {food['calories']} ккал\n\n"
        total_calories += food["calories"]

    message += f"*Всего калорий:* {total_calories} ккал\n\n"

    keyboard = [
        [InlineKeyboardButton("Сгенерировать новое", callback_data=button)],
        [InlineKeyboardButton("Главное меню", callback_data="back_to_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        message,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in user_data:
        await query.edit_message_text("Напишите /start чтобы начать")
        return

    user_allergies = user_data[user_id]["allergies"]

    allergies_info = ""
    if user_allergies:
        allergies_info = f"\n*Ваши аллергии:* {', '.join(user_allergies)}\n"

    keyboard = [
        [InlineKeyboardButton("Сгенерировать диету для похудения", callback_data="generate_weight_loss")],
        [InlineKeyboardButton("Сгенерировать диету для набора массы", callback_data="generate_weight_gain")],
        [InlineKeyboardButton("Показать базу блюд", callback_data="show_food_database")],
        [InlineKeyboardButton("Изменить аллергии", callback_data="change_allergies")],
        [InlineKeyboardButton("Мое текущее меню", callback_data="my_current_menu")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        f" *Главное меню*{allergies_info}\n\n"
        "Выберите опцию:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "*БОТ ДЛЯ ДИЕТ С УЧЕТОМ АЛЛЕРГИЙ*\n\n"

        "✅ *Функционал:*\n"
        "• Опрос об аллергиях при старте\n"
        "• Генерация персонального меню\n"
        "• Учет аллергий при подборе блюд\n"
        "• Две диеты (похудение/набор массы)\n"
        "• База из 40+ блюд\n"
        "• Статистика фильтрации\n\n"

        "*Основные команды:*\n"
        "`/start` - начать работу\n"
        "`/menu` - главное меню\n"
        "`/help` - эта справка\n\n"

        "*Как это работает:*\n"
        "1. Вы указываете аллергии\n"
        "2. Бот фильтрует блюда\n"
        "3. Генерируется персональное меню\n"
        "4. Показывается статистика\n\n"

        "*Отлично подходит для презентации!*"
    )

    await update.message.reply_text(help_text, parse_mode='Markdown')


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()

    if "привет" in text or "start" in text:
        await start(update, context)
    elif "меню" in text or "menu" in text:
        await menu_command(update, context)
    elif "помощь" in text or "help" in text:
        await help_command(update, context)
    else:
        await update.message.reply_text(
            "Я понимаю команды и кнопки!\n\n"
            "Основные команды:\n"
            "• /start - начать работу\n"
            "• /menu - главное меню\n"
            "• /help - справка\n\n"
            "Или используйте кнопки в меню!"
        )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data

    if data.startswith("toggle_"):
        await handle_allergy_selection(update, context)

    elif data.startswith("change_"):
        await handle_allergy_change(update, context)

    elif data == "no_allergies":
        await handle_allergy_selection(update, context)

    elif data == "finish_allergies":
        await handle_allergy_selection(update, context)

    elif data == "generate_weight_loss":
        await generate_weight_loss_diet(update, context)

    elif data == "generate_weight_gain":
        await generate_weight_gain_diet(update, context)

    elif data == "show_food_database":
        await show_food_database(update, context)

    elif data == "show_foods_weight_loss":
        await show_foods_weight_loss(update, context)

    elif data == "show_foods_weight_gain":
        await show_foods_weight_gain(update, context)

    elif data == "change_allergies":
        await change_allergies(update, context)

    elif data == "remove_all_allergies":
        await handle_allergy_change(update, context)

    elif data == "save_allergy_changes":
        await save_allergy_changes(update, context)

    elif data == "my_current_menu":
        await my_current_menu(update, context)

    elif data == "back_to_menu":
        await back_to_menu(update, context)

    else:
        await query.answer("Эта функция пока не реализована")


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_command))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(CallbackQueryHandler(button_handler))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling()


if __name__ == "__main__":
    main()