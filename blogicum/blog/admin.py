from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group

from .models import Category, Comment, Location, Post, User

admin.site.unregister(User)
admin.site.unregister(Group)


class PaginationMixin:
    list_per_page = 20
    list_max_show_all = 200


class HidePublishedMixin:
    actions = ('hide_selected',)

    @admin.action(description='Скрыть выбранные записи')
    def hide_selected(self, request, queryset):
        field_names = {field.name for field in self.model._meta.fields}
        if 'is_published' not in field_names:
            self.message_user(
                request,
                (
                    'Для этой модели нет поля is_published — '
                    'массовое скрытие не выполнено.'
                ),
                level='warning',
            )
            return

        updated = queryset.update(is_published=False)
        self.message_user(request, f'Скрыто записей: {updated}.')


@admin.register(User)
class UserAdmin(PaginationMixin, BaseUserAdmin):
    list_display = (
        'id',
        'username',
        'email',
        'first_name',
        'last_name',
        'posts_count',
    )
    search_fields = ('username', 'email')
    list_filter = ('username', 'email')
    list_display_links = ('username', 'id')
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name')}),
    )

    @admin.display(description='Постов у пользователя')
    def posts_count(self, obj):
        return obj.posts.count()


@admin.register(Post)
class PostAdmin(HidePublishedMixin, PaginationMixin, admin.ModelAdmin):
    search_fields = ('text',)
    list_display = (
        'id',
        'title',
        'author',
        'text',
        'category',
        'pub_date',
        'location',
        'is_published',
        'created_at',
    )
    list_display_links = ('title',)
    list_editable = ('category', 'is_published', 'location')
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'


@admin.register(Category)
class CategoryAdmin(HidePublishedMixin, PaginationMixin, admin.ModelAdmin):
    search_fields = ('title',)
    list_display = (
        'pk',
        'title',
        'description',
        'slug',
        'is_published',
        'created_at',
    )
    list_editable = ('slug', 'is_published')
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'


@admin.register(Location)
class LocationAdmin(HidePublishedMixin, PaginationMixin, admin.ModelAdmin):
    search_fields = ('name',)
    list_display = ('pk', 'name', 'is_published', 'created_at')
    list_editable = ('is_published',)
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'


@admin.register(Comment)
class CommentAdmin(HidePublishedMixin, PaginationMixin, admin.ModelAdmin):
    list_display = ('id', 'author', 'post', 'created_at', 'text')
    search_fields = ('text', 'author__username', 'post__title')
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'
