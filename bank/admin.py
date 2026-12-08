from django.contrib import admin

from .models import Bookmark, Category, Choice, Question, QuestionAttempt, QuestionGroup, WrittenCollection, WrittenResource


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0
    fields = ("position", "text")


@admin.register(QuestionGroup)
class QuestionGroupAdmin(admin.ModelAdmin):
    list_display = ("title_bn", "title", "group_type", "sort_order")
    list_filter = ("group_type",)
    search_fields = ("title", "title_bn", "slug")
    filter_horizontal = ("questions",)


class WrittenResourceInline(admin.TabularInline):
    model = WrittenResource
    extra = 0
    fields = ("title_bn", "title", "slug", "is_available", "sort_order")


@admin.register(WrittenCollection)
class WrittenCollectionAdmin(admin.ModelAdmin):
    list_display = ("name_bn", "name", "sort_order")
    search_fields = ("name", "name_bn", "slug")
    inlines = (WrittenResourceInline,)


@admin.register(WrittenResource)
class WrittenResourceAdmin(admin.ModelAdmin):
    list_display = ("display_title", "collection", "is_available", "sort_order")
    list_filter = ("collection", "is_available")
    search_fields = ("title", "title_bn", "source_page")
    list_select_related = ("collection",)

    @admin.display(description="শিরোনাম")
    def display_title(self, obj):
        return obj.title_bn or obj.title


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name_bn", "name", "sort_order")
    search_fields = ("name", "name_bn")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("short_prompt", "category", "source_label", "correct_index", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("prompt", "source_label", "external_key")
    list_select_related = ("category",)
    inlines = (ChoiceInline,)

    @admin.display(description="প্রশ্ন")
    def short_prompt(self, obj):
        return obj.prompt[:100]


@admin.register(QuestionAttempt)
class QuestionAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "question", "selected_index", "is_correct", "attempted_at")
    list_filter = ("is_correct", "attempted_at")
    search_fields = ("user__username", "question__prompt")
    list_select_related = ("user", "question")
    readonly_fields = ("user", "question", "selected_index", "is_correct", "attempted_at")

    def has_add_permission(self, request):
        return False


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ("user", "question", "created_at")
    search_fields = ("user__username", "question__prompt")
    list_select_related = ("user", "question")
    readonly_fields = ("user", "question", "created_at")
