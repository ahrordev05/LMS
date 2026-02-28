from django.contrib import admin
from .models import Ranking


@admin.register(Ranking)
class RankingAdmin(admin.ModelAdmin):
    list_display = ("student", "rank_type", "score", "rank", "semester", "calculated_at")
    list_filter = ("rank_type", "semester")
    search_fields = ("student__email", "student__first_name", "student__last_name")
