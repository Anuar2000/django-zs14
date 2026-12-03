from django.shortcuts import render

from .cache import cached_answer
from .forms import AskForm
from .guard import run_readonly
from .models import QueryLog


def report(request):
    form = AskForm(request.POST or None)
    ctx = {"form": form}
    # GET кезінде форма бос, LLM шақырылмайды
    if form.is_valid():
        q = form.cleaned_data["question"]
        # 1. Сұрақ → SQL → тексеру → орындау
        try:
            sql, ctx["from_cache"] = cached_answer(q)
            ctx["sql"] = sql
            cols, rows = run_readonly(sql)
            ctx.update(cols=cols, rows=rows, done=True)
        except Exception as e:
            ctx["error"] = str(e)
        # 2. Логқа жазамыз
        QueryLog.objects.create(question=q, sql=ctx.get("sql", ""),
                                error=ctx.get("error", ""))
    return render(request, "shop/report.html", ctx)
