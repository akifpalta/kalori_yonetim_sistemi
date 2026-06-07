from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, ListView

from apps.accounts.models import DailyGoal
from apps.badges.services import award_badge
from apps.streaks.services import touch_streak
from apps.water.forms import WaterIntakeForm
from apps.water.models import WaterIntake


class WaterView(LoginRequiredMixin, ListView):
    model = WaterIntake
    template_name = "water/list.html"
    context_object_name = "records"

    def get_queryset(self):
        return WaterIntake.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        goal, _ = DailyGoal.objects.get_or_create(user=self.request.user)
        total = WaterIntake.objects.filter(user=self.request.user, date=today).aggregate(total=Sum("amount_ml"))["total"] or 0
        context.update({
            "form": WaterIntakeForm(),
            "goal": goal,
            "today_total": total,
            "remaining": max((goal.water_goal_ml or 0) - total, 0),
            "percent": min(round((total / goal.water_goal_ml) * 100), 100) if goal.water_goal_ml else 0,
        })
        return context


class WaterCreateView(LoginRequiredMixin, CreateView):
    form_class = WaterIntakeForm
    template_name = "water/list.html"
    success_url = reverse_lazy("water")

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.date = timezone.localdate(timezone.now())
        response = super().form_valid(form)
        goal, _ = DailyGoal.objects.get_or_create(user=self.request.user)
        total = WaterIntake.objects.filter(user=self.request.user, date=form.instance.date).aggregate(total=Sum("amount_ml"))["total"] or 0
        badge = False
        if goal.water_goal_ml and total >= goal.water_goal_ml:
            touch_streak(self.request.user, "water_goal", form.instance.date)
            _, badge = award_badge(self.request.user, "water_champion")
        if self.request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"success": True, "message": "Su başarıyla eklendi.", "badge": badge})
        messages.success(self.request, "Su başarıyla eklendi.")
        return response
