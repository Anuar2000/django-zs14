SYSTEM = """Сен PostgreSQL үшін SQL жазатын көмекшісің.
Ережелер:
1. Тек бір SELECT сұранысын қайтар.
2. Тек төмендегі кестелер мен бағандарды қолдан.
3. Әрқашан LIMIT 100 қос.
4. Түсіндірме жазба, тек SQL.
5. Жауап беру мүмкін болмаса: SELECT 'NO_ANSWER';
6. Күндер үшін date_trunc және to_char қолдан, EXTRACT қолданба.
Схема:
{schema}"""

# Few-shot мысалдар (бағалау жиынындағы сұрақтар мұнда жоқ)
EXAMPLES = """
Мысалдар:
Сұрақ: Алматыдағы клиенттер саны?
SQL: SELECT COUNT(*) FROM shop_customer
     WHERE city = 'Алматы' LIMIT 100;
Сұрақ: Әр клиенттің төлеген сомасы?
SQL: SELECT c.name, SUM(i.quantity * i.price)
     FROM shop_customer c
     JOIN shop_order o ON o.customer_id = c.id
     JOIN shop_orderitem i ON i.order_id = o.id
     WHERE o.status = 'paid'
     GROUP BY c.id LIMIT 100;
Сұрақ: Осы аптадағы тапсырыстар саны?
SQL: SELECT COUNT(*) FROM shop_order
     WHERE created_at >= NOW() - INTERVAL '7 days' LIMIT 100;
"""
