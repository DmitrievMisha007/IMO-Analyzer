import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine

DB_URL = "postgresql://bk_502827_2026:bk_502827@postgrepro.dc-edu.ru:5432/dbstud"

sns.set_theme(style="whitegrid")
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 12

try:
    engine = create_engine(DB_URL)
    # Запрос 1
    query1 = """
    SELECT 
        p.last_name || ' ' || p.first_name AS participant_name,
        COUNT(*) AS total_medals
    FROM participations part
    JOIN participants p ON part.participant_id = p.participant_id
    JOIN olympiads o ON part.olympiad_id = o.olympiad_id
    JOIN awards a ON part.award_id = a.award_id
    WHERE a.award_name IN ('Gold Medal', 'Silver Medal', 'Bronze Medal')
      AND o.year BETWEEN 2020 AND 2024
    GROUP BY p.participant_id, p.last_name, p.first_name
    ORDER BY total_medals DESC
    LIMIT 10;
    """
    df1 = pd.read_sql_query(query1, engine)

    plt.figure(figsize=(10, 6))
    ax = sns.barplot(data=df1, x='total_medals', y='participant_name', color='steelblue')
    ax.set_title('ТОП-10 учеников по призовым местам (2020–2024)', fontsize=14, pad=20)
    ax.set_xlabel('Количество медалей', fontsize=12)
    ax.set_ylabel('Ученик', fontsize=12)
    for i, v in enumerate(df1['total_medals']):
        ax.text(v + 0.1, i, str(v), va='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig('query1_top10_students.png', bbox_inches='tight')
    plt.show()

    # Запрос 2
    query2 = """
    SELECT 
        t.last_name || ' ' || t.first_name AS teacher_name,
        COUNT(*) AS total_medals
    FROM participations part
    JOIN teachers t ON part.teacher_id = t.teacher_id
    JOIN olympiads o ON part.olympiad_id = o.olympiad_id
    JOIN awards a ON part.award_id = a.award_id
    WHERE a.award_name IN ('Gold Medal', 'Silver Medal', 'Bronze Medal')
      AND o.year BETWEEN 2020 AND 2024
    GROUP BY t.teacher_id, t.last_name, t.first_name
    ORDER BY total_medals DESC
    LIMIT 10;
    """
    df2 = pd.read_sql_query(query2, engine)

    plt.figure(figsize=(10, 6))
    ax = sns.barplot(data=df2, x='total_medals', y='teacher_name', color='darkgreen')
    ax.set_title('ТОП-10 преподавателей по призовым местам учеников (2020–2024)', fontsize=14, pad=20)
    ax.set_xlabel('Количество медалей', fontsize=12)
    ax.set_ylabel('Преподаватель', fontsize=12)
    for i, v in enumerate(df2['total_medals']):
        ax.text(v + 0.1, i, str(v), va='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig('query2_top10_teachers.png', bbox_inches='tight')
    plt.show()

    # Запрос 3
    query3 = """
    SELECT 
        a.award_name,
        COUNT(*) AS count
    FROM participations part
    JOIN awards a ON part.award_id = a.award_id
    GROUP BY a.award_name
    ORDER BY count DESC;
    """
    df3 = pd.read_sql_query(query3, engine)

    def make_autopct(values):
        def autopct(pct):
            total = sum(values)
            absolute = int(round(pct * total / 100.0))
            return f'{pct:.1f}%\n({absolute})'

        return autopct

    plt.figure(figsize=(8, 8))
    colors = ['gold', 'silver', '#cd7f32', 'lightblue', 'gray']
    plt.pie(df3['count'], labels=df3['award_name'], autopct=make_autopct(df3['count']), startangle=140,
            colors=colors[:len(df3)], wedgeprops={'edgecolor': 'white', 'linewidth': 1})
    plt.title('Распределение всех наград на IMO (2020–2024)', fontsize=14, pad=20)
    plt.tight_layout()
    plt.savefig('query3_awards_distribution.png', bbox_inches='tight')
    plt.show()

    # Запрос 4
    # ------------------------------------------------------------
    # ЗАПРОС 4: Средний балл участников по годам (линейный график)
    # ------------------------------------------------------------
    query4 = """
    SELECT 
        o.year,
        ROUND(AVG(part.score)::numeric, 2) AS avg_score,
        COUNT(*) AS participants_count
    FROM participations part
    JOIN olympiads o ON part.olympiad_id = o.olympiad_id
    WHERE o.year BETWEEN 2020 AND 2024
    GROUP BY o.year
    ORDER BY o.year;
    """
    df4 = pd.read_sql_query(query4, engine)

    plt.figure(figsize=(8, 5))
    ax = sns.lineplot(data=df4, x='year', y='avg_score', marker='o', linewidth=2.5, color='royalblue')
    ax.set_title('Средний балл участников IMO по годам', fontsize=14, pad=20)
    ax.set_xlabel('Год', fontsize=12)
    ax.set_ylabel('Средний балл', fontsize=12)
    ax.set_xticks(df4['year'])
    plt.grid(True, alpha=0.3)

    for x, y in zip(df4['year'], df4['avg_score']):
        ax.annotate(f'{y}', xy=(x, y), xytext=(10, 12), textcoords='offset points', ha='left', fontsize=10)
    plt.tight_layout()
    plt.savefig('query4_avg_score_trend.png', bbox_inches='tight')
    plt.show()

    # Запрос 5
    query5 = """
    SELECT 
        p.participant_country,
        COUNT(*) AS gold_medals
    FROM participations part
    JOIN participants p ON part.participant_id = p.participant_id
    JOIN olympiads o ON part.olympiad_id = o.olympiad_id
    JOIN awards a ON part.award_id = a.award_id
    WHERE a.award_name = 'Gold Medal'
      AND o.year BETWEEN 2020 AND 2024
    GROUP BY p.participant_country
    ORDER BY gold_medals DESC
    LIMIT 5;
    """
    df5 = pd.read_sql_query(query5, engine)

    plt.figure(figsize=(10, 6))
    ax = sns.barplot(data=df5, x='gold_medals', y='participant_country', color='gold')
    ax.set_title('Топ-5 стран по золотым медалям (2020–2024)', fontsize=14, pad=20)
    ax.set_xlabel('Золотых медалей', fontsize=12)
    ax.set_ylabel('Страна', fontsize=12)
    for i, v in enumerate(df5['gold_medals']):
        ax.text(v + 0.1, i, str(v), va='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig('query5_top5_gold_countries.png', bbox_inches='tight')
    plt.show()
except:
    print("Ошибка подключения")