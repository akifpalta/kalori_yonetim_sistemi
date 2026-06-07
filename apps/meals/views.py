from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from apps.meals.forms import MealForm
from apps.meals.models import Meal
from apps.streaks.services import touch_streak


class MealListView(LoginRequiredMixin, ListView):
    model = Meal
    template_name = "meals/list.html"
    context_object_name = "meals"

    def get_queryset(self):
        qs = Meal.objects.filter(user=self.request.user)
        meal_type = self.request.GET.get("meal_type")
        if meal_type:
            qs = qs.filter(meal_type=meal_type)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = MealForm()
        context["meal_types"] = Meal.MEAL_TYPES
        return context


class MealCreateView(LoginRequiredMixin, CreateView):
    form_class = MealForm
    template_name = "meals/form.html"
    success_url = reverse_lazy("meals")

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.date = timezone.localdate(timezone.now())
        response = super().form_valid(form)
        touch_streak(self.request.user, "meal", form.instance.date)
        if self.request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"success": True, "message": "Öğün başarıyla eklendi."})
        messages.success(self.request, "Öğün başarıyla eklendi.")
        return response

    def form_invalid(self, form):
        if self.request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"success": False, "errors": form.errors}, status=400)
        return super().form_invalid(form)


class MealUpdateView(LoginRequiredMixin, UpdateView):
    form_class = MealForm
    template_name = "meals/form.html"
    success_url = reverse_lazy("meals")

    def get_queryset(self):
        return Meal.objects.filter(user=self.request.user)


class MealDeleteView(LoginRequiredMixin, DeleteView):
    template_name = "meals/confirm_delete.html"
    success_url = reverse_lazy("meals")

    def get_queryset(self):
        return Meal.objects.filter(user=self.request.user)
