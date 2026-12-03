from django.apps import apps

# Бизнес-ережелер: модель өздігінен біле алмайтын нәрселер
NOTES = """
shop_order.status: 'new' | 'paid' | 'cancelled'
Сатылым = тек status = 'paid'. Бағалар теңгемен.
Тапсырыс сомасы = SUM(shop_orderitem.quantity * shop_orderitem.price).
shop_order.created_at — timestamp with time zone."""


# Django модельдерінен кесте мен баған атауларын жинаймыз
def schema_text(app="shop", skip=("querylog",), notes=True):  # notes=False: түсіндірмесіз (1-нұсқа)
    out = []
    for m in apps.get_app_config(app).get_models():
        if m._meta.model_name in skip:  # QueryLog модельге көрсетілмейді
            continue
        cols = ", ".join(f.column for f in m._meta.concrete_fields)
        out.append(f"{m._meta.db_table}({cols})")
    text = "\n".join(out)
    if notes:
        text += "\n" + NOTES
    return text
