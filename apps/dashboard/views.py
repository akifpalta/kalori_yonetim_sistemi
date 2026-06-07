from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import DeleteView, ListView, TemplateView, UpdateView

from apps.dashboard.services import dashboard_context
from apps.dashboard.forms import AdminUserManagementForm
from apps.meals.models import Meal
from apps.water.models import WaterIntake


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(dashboard_context(self.request.user))
        return context


class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class AdminDashboardView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    template_name = "admin_portal/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        busiest_users = User.objects.annotate(
            meal_count=Count("meals", distinct=True),
            water_count=Count("water_intakes", distinct=True),
        ).annotate(activity_score=Coalesce(Count("meals", distinct=True), 0) + Coalesce(Count("water_intakes", distinct=True), 0)).order_by("-activity_score", "username")[:8]
        context.update({
            "total_users": User.objects.count(),
            "total_meals": Meal.objects.count(),
            "total_water": WaterIntake.objects.count(),
            "total_calories": Meal.objects.aggregate(total=Sum("calories"))["total"] or 0,
            "users": User.objects.order_by("-date_joined")[:8],
            "active_users": busiest_users,
        })
        return context


class AdminUserListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = User
    template_name = "admin_portal/users.html"
    context_object_name = "users"
    paginate_by = 20

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        qs = User.objects.select_related("profile").order_by("-date_joined")
        if query:
            qs = qs.filter(
                username__icontains=query
            ) | User.objects.select_related("profile").filter(
                email__icontains=query
            ) | User.objects.select_related("profile").filter(
                first_name__icontains=query
            ) | User.objects.select_related("profile").filter(
                last_name__icontains=query
            ) | User.objects.select_related("profile").filter(
                profile__full_name__icontains=query
            )
        return qs.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "")
        return context


class AdminUserUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = User
    form_class = AdminUserManagementForm
    template_name = "admin_portal/user_form.html"
    success_url = reverse_lazy("admin_users")

    def form_valid(self, form):
        form.save()
        return redirect(self.success_url)


class AdminUserDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = User
    template_name = "admin_portal/user_confirm_delete.html"
    success_url = reverse_lazy("admin_users")


class AdminMealListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = Meal
    template_name = "admin_portal/meals.html"
    context_object_name = "meals"
    paginate_by = 30

    def get_queryset(self):
        return Meal.objects.select_related("user").order_by("-created_at")


class AdminWaterListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = WaterIntake
    template_name = "admin_portal/water.html"
    context_object_name = "records"
    paginate_by = 30

    def get_queryset(self):
        return WaterIntake.objects.select_related("user").order_by("-created_at")
