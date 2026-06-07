from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from apps.meals.models import Meal
from apps.reports.services import summarize


class ReportsView(LoginRequiredMixin, TemplateView):
    template_name = "reports/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        period = self.request.GET.get("period", "weekly")
        data = summarize(self.request.user, period)
        context.update({"period": period, "report": data, "meal_types": Meal.MEAL_TYPES})
        return context
