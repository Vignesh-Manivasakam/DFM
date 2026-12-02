from django.contrib import admin

from teams.models import Drive, Membership, Team


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at", "updated_at")
    search_fields = ("name",)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("team", "user", "role", "created_at")
    list_filter = ("role",)
    search_fields = ("team__name", "user__email")


@admin.register(Drive)
class DriveAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "team", "owner")
    list_filter = ("kind",)
    search_fields = ("name", "team__name", "owner__email")
