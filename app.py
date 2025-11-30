import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
import io
import os
from dotenv import load_dotenv
from datetime import datetime

# Загрузка переменных окружения
load_dotenv()

# Конфигурация страницы
st.set_page_config(
    page_title="Генератор инфографики",
    page_icon="🎨",
    layout="wide"
)

# Заголовок
st.title("🎨 Генератор инфографики через Gemini")
st.markdown("Создавайте профессиональную инфографику с помощью AI")

# Sidebar с настройками
with st.sidebar:
    st.header("⚙️ Настройки")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        value=os.getenv("GEMINI_API_KEY", ""),
        help="Получите ключ на https://makersuite.google.com/app/apikey"
    )

    st.divider()

    st.subheader("📋 Быстрые шаблоны")
    st.markdown("Нажмите для быстрого старта:")

    if st.button("📊 Статистика продаж", use_container_width=True):
        st.session_state.template_topic = "Статистика продаж за квартал"
        st.session_state.template_data = "Показать рост продаж по месяцам, топ-3 продукта, общий доход"

    if st.button("📈 Сравнение продуктов", use_container_width=True):
        st.session_state.template_topic = "Сравнение продуктов"
        st.session_state.template_data = "Сравнить 3 продукта по цене, качеству и популярности"

    if st.button("🎯 Пошаговый процесс", use_container_width=True):
        st.session_state.template_topic = "Этапы запуска продукта"
        st.session_state.template_data = "5 этапов: идея, разработка, тестирование, запуск, развитие"

    if st.button("💡 Советы и факты", use_container_width=True):
        st.session_state.template_topic = "Полезные советы"
        st.session_state.template_data = "10 советов для повышения продуктивности"

# Инициализация session state для шаблонов
if 'template_topic' not in st.session_state:
    st.session_state.template_topic = ""
if 'template_data' not in st.session_state:
    st.session_state.template_data = ""
if 'history' not in st.session_state:
    st.session_state.history = []

# Основная форма
col1, col2 = st.columns([2, 1])

with col1:
    topic = st.text_input(
        "📌 Тема инфографики",
        value=st.session_state.template_topic,
        placeholder="Например: Тренды e-commerce 2024"
    )

    data = st.text_area(
        "📝 Описание данных и контента",
        value=st.session_state.template_data,
        placeholder="Опишите подробно, что должно быть на инфографике:\n- Какие данные показать\n- Какие цифры/статистика\n- Какие разделы включить",
        height=200
    )

with col2:
    style = st.selectbox(
        "🎨 Стиль дизайна",
        ["Современный", "Минималистичный", "Яркий и красочный", "Профессиональный", "Плоский дизайн"]
    )

    format_type = st.selectbox(
        "📐 Формат изображения",
        ["Квадрат 1:1 (Instagram пост)", "Вертикальный 9:16 (Stories)", "Горизонтальный 16:9 (Презентации)", "А4 портрет"]
    )

    language = st.selectbox(
        "🌐 Язык",
        ["Русский", "English", "Смешанный (русский + английский)"]
    )

    complexity = st.select_slider(
        "🔧 Детализация",
        options=["Простая", "Средняя", "Детальная"],
        value="Средняя"
    )

# Дополнительные настройки
with st.expander("⚙️ Дополнительные настройки"):
    col_a, col_b = st.columns(2)

    with col_a:
        color_scheme = st.selectbox(
            "Цветовая схема",
            ["Авто", "Синяя", "Зеленая", "Красная", "Фиолетовая", "Оранжевая", "Черно-белая"]
        )
        include_icons = st.checkbox("Добавить иконки", value=True)

    with col_b:
        include_charts = st.checkbox("Добавить графики/диаграммы", value=True)
        add_background = st.checkbox("Добавить фон", value=True)

# Генерация
st.divider()

if st.button("🚀 Создать инфографику", type="primary", use_container_width=True):
    if not api_key:
        st.error("❌ Введите Gemini API Key в боковой панели")
        st.info("💡 Получите бесплатный API ключ на https://makersuite.google.com/app/apikey")
    elif not topic or not data:
        st.warning("⚠️ Заполните тему и описание данных")
    else:
        try:
            with st.spinner("🎨 Генерирую инфографику... Это может занять 10-30 секунд"):
                # Настройка Gemini клиента
                client = genai.Client(api_key=api_key)

                # Формирование детального промпта
                format_map = {
                    "Квадрат 1:1 (Instagram пост)": "square 1:1 aspect ratio, 1080x1080px",
                    "Вертикальный 9:16 (Stories)": "vertical 9:16 aspect ratio, 1080x1920px",
                    "Горизонтальный 16:9 (Презентации)": "horizontal 16:9 aspect ratio, 1920x1080px",
                    "А4 портрет": "A4 portrait format, 2480x3508px"
                }

                style_map = {
                    "Современный": "modern, clean, trendy design with gradients",
                    "Минималистичный": "minimalist, clean, simple, whitespace, elegant",
                    "Яркий и красочный": "vibrant, colorful, eye-catching, bold colors",
                    "Профессиональный": "professional, corporate, business style",
                    "Плоский дизайн": "flat design, simple shapes, no shadows"
                }

                language_map = {
                    "Русский": "All text in Russian language",
                    "English": "All text in English language",
                    "Смешанный (русский + английский)": "Mix of Russian and English text"
                }

                complexity_map = {
                    "Простая": "simple layout with 2-3 main elements",
                    "Средняя": "moderate complexity with 4-6 sections",
                    "Детальная": "detailed with multiple data points and sections"
                }

                prompt = f"""
Create a professional infographic with the following specifications:

TOPIC: {topic}
CONTENT: {data}

DESIGN REQUIREMENTS:
- Style: {style_map[style]}
- Format: {format_map[format_type]}
- Language: {language_map[language]}
- Complexity: {complexity_map[complexity]}
- Color scheme: {color_scheme}
- Include icons: {"yes" if include_icons else "no"}
- Include charts/diagrams: {"yes" if include_charts else "no"}
- Background: {"yes, add decorative background" if add_background else "clean white background"}

DESIGN PRINCIPLES:
- Clear visual hierarchy with prominent title
- Easy to read fonts and proper spacing
- Organized layout with clear sections
- Professional and visually appealing
- Data should be easy to understand at a glance
- Use appropriate icons and visual elements
- Balance between text and visuals
- High quality, print-ready result

Make it engaging, informative, and visually stunning!
"""

                # Определяем aspect ratio
                aspect_ratio_map = {
                    "Квадрат 1:1 (Instagram пост)": "1:1",
                    "Вертикальный 9:16 (Stories)": "9:16",
                    "Горизонтальный 16:9 (Презентации)": "16:9",
                    "А4 портрет": "3:4"
                }

                # Генерация изображения через Gemini 3 Pro
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        image_config=types.ImageConfig(
                            aspect_ratio=aspect_ratio_map[format_type]
                        )
                    )
                )

                # Извлекаем изображение из ответа
                image_parts = [part for part in response.parts if hasattr(part, 'inline_data') and part.inline_data]

                if image_parts:
                    try:
                        # Получаем данные изображения из inline_data
                        import base64
                        image_part = image_parts[0]

                        # Отладка: проверяем что у нас есть
                        st.info(f"Mime type: {image_part.inline_data.mime_type if hasattr(image_part.inline_data, 'mime_type') else 'unknown'}")
                        st.info(f"Data length: {len(image_part.inline_data.data) if image_part.inline_data.data else 0}")

                        # Проверяем, нужно ли декодировать base64
                        raw_data = image_part.inline_data.data

                        # Если данные уже в bytes, используем напрямую
                        if isinstance(raw_data, bytes):
                            image_data = raw_data
                        # Если строка, декодируем из base64
                        elif isinstance(raw_data, str):
                            image_data = base64.b64decode(raw_data)
                        else:
                            st.error(f"Неизвестный тип данных: {type(raw_data)}")
                            raise ValueError(f"Unknown data type: {type(raw_data)}")

                        # Создаем PIL Image из данных
                        pil_image = Image.open(io.BytesIO(image_data))

                        st.success("✅ Инфографика готова!")

                        # Отображаем изображение
                        st.image(pil_image, use_column_width=True)

                        # Сохраняем для скачивания
                        st.download_button(
                            label="📥 Скачать инфографику PNG",
                            data=image_data,
                            file_name=f"infographic_{topic[:20].replace(' ', '_')}.png",
                            mime="image/png",
                            use_container_width=True
                        )

                        # Сохранение в историю
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        st.session_state.history.append({
                            "topic": topic,
                            "timestamp": timestamp,
                            "prompt": prompt
                        })

                    except Exception as img_err:
                        st.error(f"❌ Ошибка обработки изображения: {img_err}")
                        st.info("Попробуйте изменить промпт")
                        import traceback
                        st.code(traceback.format_exc())

                        # Показываем больше информации для отладки
                        with st.expander("🔍 Отладочная информация"):
                            st.write("Image part attributes:")
                            st.json({
                                "has_inline_data": hasattr(image_part, 'inline_data'),
                                "inline_data_type": str(type(image_part.inline_data)) if hasattr(image_part, 'inline_data') else None,
                                "data_type": str(type(image_part.inline_data.data)) if hasattr(image_part, 'inline_data') and hasattr(image_part.inline_data, 'data') else None
                            })
                else:
                    st.warning("⚠️ Изображение не найдено в ответе")

                    # Показываем текстовый ответ если есть
                    if hasattr(response, 'text') and response.text:
                        st.info("Получен текстовый ответ:")
                        st.text(response.text[:500])

                    st.info("💡 Возможно, модель вернула текст вместо изображения. Попробуйте более конкретный промпт.")

                # Отображение промпта для проверки
                with st.expander("🔍 Посмотреть сгенерированный промпт"):
                    st.code(prompt, language="text")

        except Exception as e:
            st.error(f"❌ Ошибка: {str(e)}")
            st.info("💡 Проверьте правильность API ключа и доступ к Gemini API")

# История генераций
if st.session_state.history:
    st.divider()
    with st.expander("📜 История генераций"):
        for idx, item in enumerate(reversed(st.session_state.history), 1):
            st.markdown(f"**{idx}. {item['topic']}** - {item['timestamp']}")
            if st.button(f"Повторить #{idx}", key=f"repeat_{idx}"):
                st.session_state.template_topic = item['topic']
                st.rerun()

# Футер
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>Создано с помощью Streamlit и Gemini AI</p>
    <p>Для вопросов и предложений: создайте issue в репозитории</p>
</div>
""", unsafe_allow_html=True)

# Очистка session state для шаблонов после использования
if st.session_state.template_topic:
    # Сбрасываем после первого рендера с заполненными полями
    st.session_state.template_topic = ""
    st.session_state.template_data = ""
